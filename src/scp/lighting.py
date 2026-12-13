"""The darkness over the screen, with light cut out of it."""

import math
from dataclasses import dataclass

import pygame as pg

from scp.player import FLASH_HALF_ANGLE, FLASH_RANGE

DARKNESS_ALPHA = 241
GLOW_RADIUS = 200
GLOW_STRENGTH = 200
FLASH_STRENGTH = 255
BLUR_SCALE = 4


def make_radial(radius: int, strength: int, power: float = 2.0):
    """Create a round light that fades out from the middle.

    Args:
        radius: Radius in pixels.
        strength: Alpha at the center (0-255). It is how much darkness the
            light removes.
        power: How fast the light fades out. A higher value keeps the light
            near the middle.

    Returns:
        A 'pg.Surface' whose alpha is the strength of the light.
    """
    surface = pg.Surface((radius * 2, radius * 2), pg.SRCALPHA)
    for r in range(radius, 0, -2):
        alpha = int(strength * (1 - r / radius) ** power)
        pg.draw.circle(surface, (255, 255, 255, alpha), (radius, radius), r)
    return surface


def make_cone(radius: int, half_angle: float, strength: int):
    """Create a flashlight beam that is soft at the edges and at the far end.

    Args:
        radius: Length of the beam in pixels.
        half_angle: Half the width of the beam, in degrees.
        strength: Alpha at the brightest point (0-255).

    Returns:
        A 'pg.Surface' whose alpha is the strength of the light.
    """
    small_r = radius // BLUR_SCALE
    small = pg.Surface((small_r * 2, small_r * 2), pg.SRCALPHA)
    center = pg.Vector2((small_r, small_r))

    steps = 16
    for i in range(steps):
        half = half_angle * (1 - i / steps)
        alpha = int(255 * ((i + 1) / steps) ** 1.5)
        points = [center]
        for j in range(11):
            a = math.radians(-half + 2 * half * j / 10)
            points.append(center + pg.Vector2(math.cos(a), math.sin(a)) * small_r)
        pg.draw.polygon(small, (255, 255, 255, alpha), points)

    cone = pg.transform.smoothscale(small, (radius * 2, radius * 2))
    # fade out toward the far end, and apply the overall strength
    cone.blit(
        make_radial(radius, 255, power=0.7), (0, 0), special_flags=pg.BLEND_RGBA_MULT
    )
    cone.fill((255, 255, 255, strength), special_flags=pg.BLEND_RGBA_MULT)
    return cone


class Darkness:
    """Covers the screen in darkness, with soft light cut out of it."""

    def __init__(self, size, lights=()):
        """Initialize the darkness.

        Args:
            size: (width, height) of the screen.
            lights: The 'LightSource' lamps to draw.
        """
        self.surface = pg.Surface(size, pg.SRCALPHA)
        self.glow = make_radial(GLOW_RADIUS, GLOW_STRENGTH)
        self.cone = make_cone(FLASH_RANGE, FLASH_HALF_ANGLE, FLASH_STRENGTH)
        self.lamps = []
        for light in lights:
            glow = make_radial(light.radius, light.strength, power=1.5)
            glow.fill((*light.colour, 255), special_flags=pg.BLEND_RGBA_MULT)
            reveal = make_radial(light.radius, light.reveal) if light.reveal else None
            self.lamps.append((light, glow, reveal))

    def render(self, screen, player, camera) -> None:
        """Draw the darkness over the 'screen'. Call after drawing the world."""
        self.surface.fill((0, 0, 0, DARKNESS_ALPHA))
        self._cut(self.glow, camera.to_screen(player.hitbox.center))

        for light, _, reveal in self.lamps:
            if reveal:
                self._cut(reveal, camera.to_screen(light.position))

        if player.flash_on:
            cone = pg.transform.rotate(self.cone, player.aim_angle)
            self._cut(cone, camera.to_screen(player.flash_origin))

        screen.blit(self.surface, (0, 0))
        self._draw_lamps(screen, camera)

    def _draw_lamps(self, screen, camera) -> None:
        """Draw the glows on top of the darkness, skipping off-screen ones."""
        view = screen.get_rect()
        now = pg.time.get_ticks()
        for i, (light, glow, _) in enumerate(self.lamps):
            pos = camera.to_screen(light.position)
            rect = glow.get_rect(center=(round(pos.x), round(pos.y)))
            if not view.colliderect(rect):
                continue
            level = 1.0
            if light.flicker:
                # two slow waves added together look irregular but not strobing
                wave = 0.5 + 0.5 * math.sin(now * 0.013 + i) * math.sin(now * 0.031)
                level = 1.0 - light.flicker * wave
            glow.set_alpha(int(255 * level))
            screen.blit(glow, rect)
            if light.sign:
                sign = pg.Rect((0, 0), light.sign)
                sign.center = rect.center
                pg.draw.rect(screen, light.colour, sign)

    def _cut(self, light, center) -> None:
        """Remove darkness where 'light' is bright, centered on 'center'."""
        rect = light.get_rect(center=(round(center.x), round(center.y)))
        self.surface.blit(light, rect, special_flags=pg.BLEND_RGBA_SUB)


@dataclass
class LightSource:
    """A lamp in the world.

    Attributes:
        position: (x, y) world position.
        radius: Radius of the glow in pixels.
        colour: RGB colour of the glow.
        strength: How strong the glow is at its center (0-255).
        reveal: How much darkness the lamp removes (0-255), or 0 to leave the
            area dark.
        flicker: How much the lamp flickers, from 0 to 1.
        sign: (width, height) of a lit sign drawn at the center, or None.
    """

    position: tuple
    radius: int = 90
    colour: tuple = (255, 255, 255)
    strength: int = 110
    reveal: int = 0
    flicker: float = 0.0
    sign: tuple = None
