import math
import pygame as pg
from scp.sprites import Layer, Sprite

SPEED = 6 # pixels per frame while the flashlight is on
HEALTH = 6
DAMAGE_DARK = 1     # 6 shots to kill with the flashlight off
DAMAGE_LIT = 3      # 2 shots to kill with the flashlight on
ATTACK_DAMAGE = 1
ATTACK_COOLDOWN = 60    # frames between attacks
HIT_FRAMES = 6          # how long the monster flashes red when shot
SIZE = 56

BODY_COLOUR = (150, 140, 130)
HIT_COLOUR = (200, 50, 40)
EYE_COLOUR = (20, 10, 10)

def draw_monster(body_colour):
    """Draw a placeholder monster facing right."""
    surface = pg.Surface((SIZE, SIZE), pg.SRCALPHA)
    center = (SIZE // 2, SIZE // 2)
    pg.draw.circle(surface, body_colour, center, SIZE // 2)
    for y in (SIZE // 2 - 10, SIZE // 2 + 10):
        pg.draw.circle(surface, EYE_COLOUR, (SIZE - 12, y), 5)
    return surface

class FlashMonster(Sprite):
    """An enemy that only moves while the player's flashlight is on.

    Attributes:
        target: The 'Player' the monster hunts.
        solid_rects: Rects the monster cannot walk through.
        health: Remaining health points.
        hitbox: Fixed-size rect used for walls, bullets and attacks.
    """

    _layer = Layer.enemies

    def __init__(self, target, solid_rects, **kwargs):
        super().__init__(**kwargs)
        self.target = target
        self.solid_rects = solid_rects
        self.health = HEALTH
        self.hitbox = pg.Rect(0, 0, 48, 48)
        self.hitbox.center = self.rect.center
        self.pos = pg.Vector2(self.rect.center)
        self.normal_surface = self.surface
        self.hit_surface = draw_monster(HIT_COLOUR)
        self.hit_timer = 0
        self.cooldown = 0

    @classmethod
    def create(cls, position, groups, target, solid_rects):
        return cls.create_from_surface(
            groups=groups,
            surface=draw_monster(BODY_COLOUR),
            position=position,
            target=target,
            solid_rects=solid_rects,
        )

    def update(self):
        if self.target.flash_on:
            self._chase()
        self._attack()
        if self.hit_timer > 0:
            self.hit_timer -= 1
            if self.hit_timer == 0:
                self._show(self.normal_surface)

    def hit(self):
        """Take one bullet. It does more damage while the flashlight is on."""
        self.health -= DAMAGE_LIT if self.target.flash_on else DAMAGE_DARK
        if self.health <= 0:
            self.kill()
            return
        self.hit_timer = HIT_FRAMES
        self._show(self.hit_surface)

    def _show(self, surface):
        self.surface = surface
        self._last_angle = None     # forces 'rotate' to redraw
        self.rotate(self.orientation)

    def _chase(self):
        """Take a step toward the player and turn to face them."""
        offset = pg.Vector2(self.target.hitbox.center) - self.pos
        distance = offset.length()
        if distance < 1:
            return
        step = offset * (min(SPEED, distance) / distance)
        self._move_axis(step.x, 0)
        self._move_axis(0, step.y)
        self.orientation = round(math.degrees(math.atan2(-offset.y, offset.x)))
        self.rotate(self.orientation)

    def _move_axis(self, dx, dy):
        """Move along one axis, stopping at walls and closed doors."""
        self.pos.x += dx
        self.pos.y += dy
        self.hitbox.center = (round(self.pos.x), round(self.pos.y))
        for wall in self.solid_rects:
            if self.hitbox.colliderect(wall):
                if dx > 0:
                    self.hitbox.right = wall.left
                elif dx < 0:
                    self.hitbox.left = wall.right
                if dy > 0:
                    self.hitbox.bottom = wall.top
                elif dy < 0:
                    self.hitbox.top = wall.bottom
                if dx:
                    self.pos.x = self.hitbox.centerx
                if dy:
                    self.pos.y = self.hitbox.centery
        self.rect.center = self.hitbox.center

    def _attack(self):
        """Hurt the player on contact, at most once per cooldown."""
        if self.cooldown > 0:
            self.cooldown -= 1
        elif self.hitbox.colliderect(self.target.hitbox.inflate(8, 8)):
            self.target.health = max(0, self.target.health - ATTACK_DAMAGE)
            self.cooldown = ATTACK_COOLDOWN