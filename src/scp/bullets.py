"""The bullets the player fires."""

import math

import pygame as pg

from scp.sprites import Sprite

STEP = 8


class Bullet(Sprite):
    """A bullet that flies in a straight line until it hits something."""

    def __init__(self, solid_rects, bounds, enemies, speed: int = 100, **kwargs):
        """Initialize the bullet.

        Args:
            solid_rects: Rects that stop the bullet.
            bounds: Rect of the play area.
            enemies: Group of enemies the bullet can hit.
            speed: Movement speed in pixels per frame.
            **kwargs: Passed to 'Sprite.__init__' (for example 'groups',
                'image', 'position' and 'orientation').
        """
        super().__init__(**kwargs)
        self.solid_rects = solid_rects
        self.bounds = bounds
        self.enemies = enemies
        rad = math.radians(self.orientation)
        self.velocity = pg.Vector2(math.cos(rad), -math.sin(rad)) * speed
        self.pos = pg.Vector2(self.rect.center)

    def update(self) -> None:
        """Move forward in small steps until the distance for this frame is covered.

        The bullet is removed if it hits an enemy or a wall, or leaves the play area.
        """
        steps = max(1, math.ceil(self.velocity.length() / STEP))
        for i in range(steps + 1):
            self.rect.center = self.pos + self.velocity * (i / steps)
            for enemy in self.enemies:
                if self.rect.colliderect(enemy.hitbox):
                    enemy.hit()
                    self.kill()
                    return
            hit_wall = self.rect.collidelist(self.solid_rects) != -1
            if hit_wall or not self.bounds.colliderect(self.rect):
                self.kill()
                return
        self.pos += self.velocity
