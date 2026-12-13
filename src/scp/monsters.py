"""The two enemies: one that chases while the flashlight is on, and an invisible one."""

import math

import pygame as pg

from scp.asset_loader import (
    FLASH_MONSTER_ATTACK,
    FLASH_MONSTER_HIT,
    FLASH_MONSTER_IDLE,
    FLASH_MONSTER_WALKING,
)
from scp.sprites import AnimationState, Layer, Sprite

SPEED = 8  # pixels per frame while the flashlight is on
HEALTH = 6
DAMAGE_DARK = 1  # 6 shots to kill with the flashlight off
DAMAGE_LIT = 3  # 2 shots to kill with the flashlight on
ATTACK_DAMAGE = 1
ATTACK_COOLDOWN = 60  # frames between attacks
HIT_FRAMES = 6  # how long the monster flashes red when shot
REVEAL_FRAMES = 90  # how long a flashed lurker stays visible (1.5 s)
NOISE_RANGE = 400  # pixels at which a lurker can be heard
SIZE = 56
ANIMATION_DELAY = 8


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
        """Initialize the monster.

        Args:
            target: The 'Player' the monster hunts.
            solid_rects: Rects the monster cannot walk through.
            **kwargs: Passed to 'Sprite.__init__'.
        """
        super().__init__(**kwargs)
        self.target = target
        self.solid_rects = solid_rects
        self.health = HEALTH
        self.hitbox = pg.Rect(0, 0, 96, 96)
        self.hitbox.center = self.rect.center
        self.pos = pg.Vector2(self.rect.center)
        self.normal_surface = FLASH_MONSTER_IDLE[0]
        self.animations = {
            AnimationState.idle: FLASH_MONSTER_IDLE,
            AnimationState.walking: FLASH_MONSTER_WALKING,
            AnimationState.hit: FLASH_MONSTER_HIT,
            AnimationState.attack: FLASH_MONSTER_ATTACK,
        }
        self.set_animation(
            AnimationState.idle,
            FLASH_MONSTER_IDLE,
            loop=True,
        )
        self.hit_timer = 0
        self.cooldown = 0

    @classmethod
    def create(cls, position, groups, target, solid_rects):
        """Create a monster.

        Args:
            position: (x, y) position of the center of the monster.
            groups: Sprite groups to add the monster to.
            target: The 'Player' the monster hunts.
            solid_rects: Rects the monster cannot walk through.

        Returns:
            The new 'FlashMonster'.
        """
        return cls.create_from_surface(
            groups=groups,
            surface=FLASH_MONSTER_IDLE[0],
            position=position,
            target=target,
            solid_rects=solid_rects,
        )

    def update(self) -> None:
        """Chase and attack the player, and pick the animation. Call once per frame.

        The monster cannot do anything until its hit animation is over.
        """
        if self.animation_state == AnimationState.hit:
            self.animate()  # stunned until the hit animation is over
            if self.animation_state != AnimationState.stopped:
                return

        if self.target.flash_on:
            self._chase()
        self._attack()

        if self.animation_state == AnimationState.attack:
            self.animate()  # let the attack finish before switching
            finished = self.animation_state == AnimationState.stopped
            if finished:
                self.target.health = max(0, self.target.health - ATTACK_DAMAGE)
        else:
            if self.target.flash_on:
                self._set_state(AnimationState.walking)
            else:
                self._set_state(AnimationState.idle)
            self.animate()

    def set_animation(
        self, state, source, source_flipped=None, loop: bool = False
    ) -> None:
        """Switch animation, playing the attack faster than the others."""
        self.animation_speed = 3 if state == AnimationState.attack else 6
        super().set_animation(state, source, source_flipped, loop)

    def hit(self) -> None:
        """Take one bullet. It does more damage while the flashlight is on."""
        self.health -= DAMAGE_LIT if self.target.flash_on else DAMAGE_DARK
        if self.health <= 0:
            self.kill()
            return
        self.hit_timer = HIT_FRAMES
        self.set_animation(
            AnimationState.hit,
            self.animations[AnimationState.hit],
            loop=False,
        )

    def _set_state(self, state):
        """Switch to a looping animation, unless it is already playing.

        Args:
            state: The 'AnimationState' to switch to.
        """
        if state != self.animation_state:
            self.set_animation(
                state,
                self.animations[state],
                loop=True,
            )

    def _show(self, surface):
        """Show a surface as the monster's image, keeping its rotation.

        Args:
            surface: The surface to show, before it is rotated.
        """
        self.surface = surface
        self._last_angle = None  # forces 'rotate' to redraw
        self.rotate(self.orientation)

    def _chase(self) -> None:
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

    def _move_axis(self, dx: float, dy: float) -> None:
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

    def _attack(self) -> None:
        """Start an attack when the monster touches the player and the flashlight is on.

        It can only attack once per cooldown. The damage is dealt when the attack
        animation ends.
        """
        if self.cooldown > 0:
            self.cooldown -= 1
        elif (
            self.hitbox.colliderect(self.target.hitbox.inflate(8, 8))
            and self.target.flash_on
        ):
            self.set_animation(
                AnimationState.attack,
                self.animations[AnimationState.attack],
                loop=False,
            )
            self.cooldown = ATTACK_COOLDOWN


def draw_lurker():
    """Draw the Lurker's mask surrounded by living darkness."""
    surface = pg.Surface((SIZE * 2, SIZE * 2), pg.SRCALPHA)
    cx = SIZE
    cy = SIZE

    # Darkness surrounding the mask
    tentacles = [
        [
            (cx - 15, cy - 20),
            (cx - 30, cy - 35),
            (cx - 42, cy - 28),
            (cx - 48, cy - 42),
        ],
        [
            (cx + 15, cy - 20),
            (cx + 30, cy - 35),
            (cx + 42, cy - 28),
            (cx + 48, cy - 42),
        ],
        [(cx - 22, cy - 5), (cx - 38, cy - 5), (cx - 45, cy + 8), (cx - 52, cy + 4)],
        [(cx + 22, cy - 5), (cx + 38, cy - 5), (cx + 45, cy + 8), (cx + 52, cy + 4)],
        [
            (cx - 15, cy + 20),
            (cx - 30, cy + 35),
            (cx - 40, cy + 30),
            (cx - 45, cy + 45),
        ],
        [
            (cx + 15, cy + 20),
            (cx + 30, cy + 35),
            (cx + 40, cy + 30),
            (cx + 45, cy + 45),
        ],
    ]

    for points in tentacles:
        pg.draw.lines(surface, (8, 5, 12, 240), False, points, 8)
        pg.draw.circle(surface, (8, 5, 12, 240), points[0], 5)

        # Pointed ends
        pg.draw.line(
            surface,
            (8, 5, 12, 240),
            points[-2],
            points[-1],
            3,
        )

    # Dark outline around the mask
    pg.draw.ellipse(
        surface,
        (15, 10, 15),
        (cx - 30, cy - 32, 60, 64),
    )

    # Pale elongated face
    pg.draw.ellipse(
        surface,
        (200, 195, 185),
        (cx - 26, cy - 29, 52, 58),
    )

    # Eye sockets
    eye_y = cy - 9

    for eye_x in (cx - 12, cx + 12):
        pg.draw.ellipse(
            surface,
            (5, 3, 5),
            (eye_x - 8, eye_y - 7, 16, 14),
        )

        # Red eyes
        pg.draw.circle(
            surface,
            (220, 30, 30),
            (eye_x, eye_y),
            4,
        )

    # Large black mouth
    pg.draw.ellipse(
        surface,
        (5, 3, 5),
        (cx - 12, cy + 7, 24, 19),
    )

    return surface


class LurkingMonster(Sprite):
    """An invisible monster that never moves.

    It shows itself for a short time when the flashlight hits it. The game
    loop handles the jumpscare when the player touches it.

    Attributes:
        target: The 'Player' whose flashlight can reveal the monster.
        hitbox: Rect the player must not touch.
        reveal_timer: Frames left before the monster is invisible again.
        debug_visible: Always draw the monster, for playtesting.
    """

    _layer = Layer.enemies

    def __init__(self, target, **kwargs):
        """Initialize the monster.

        Args:
            target: The 'Player' whose flashlight can reveal the monster.
            **kwargs: Passed to 'Sprite.__init__'.
        """
        super().__init__(**kwargs)
        self.target = target
        self.hitbox = pg.Rect(0, 0, 48, 48)
        self.hitbox.center = self.rect.center
        self.visible_image = self.image
        self.hidden_image = pg.Surface(self.rect.size, pg.SRCALPHA)
        self.reveal_timer = 0
        self.debug_visible = False
        self.image = self.hidden_image

    @classmethod
    def create(cls, position, groups, target):
        """Create a monster.

        Args:
            position: (x, y) position of the center of the monster.
            groups: Sprite groups to add the monster to.
            target: The 'Player' whose flashlight can reveal the monster.

        Returns:
            The new 'LurkingMonster'.
        """
        return cls.create_from_surface(
            groups=groups,
            surface=draw_lurker(),
            position=position,
            target=target,
        )

    def update(self) -> None:
        """Show the monster for a short time when the flashlight hits it. Call once per frame."""
        if self.target.lights(self.rect.center):
            self.reveal_timer = REVEAL_FRAMES
        elif self.reveal_timer > 0:
            self.reveal_timer -= 1
        visible = self.reveal_timer > 0 or self.debug_visible
        self.image = self.visible_image if visible else self.hidden_image

    def loudness(self, point) -> float:
        """How loud the monster is at 'point', from 0 (silent) to 1 (next to it)."""
        distance = pg.Vector2(point).distance_to(self.rect.center)
        return max(0.0, 1 - distance / NOISE_RANGE)
