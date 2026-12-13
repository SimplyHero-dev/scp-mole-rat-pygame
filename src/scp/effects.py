"""Full-screen effects: the jumpscare, the death screen and the fade to black."""

import random

import pygame as pg


def draw_jumpscare(screen, timer: int) -> None:
    """Placeholder jumpscare: a shaking face that fills the screen.

    Args:
        screen: The surface to draw on.
        timer: Frames left of the jumpscare, used to make the face shake.
    """
    shake = 20 if timer % 4 < 2 else -20
    x = screen.get_width() // 2 + shake
    y = screen.get_height() // 2
    screen.fill((60, 0, 0))
    pg.draw.ellipse(screen, (200, 195, 185), (x - 300, y - 420, 600, 840))
    for eye_x in (x - 130, x + 130):
        pg.draw.circle(screen, (0, 0, 0), (eye_x, y - 120), 80)
        pg.draw.circle(screen, (220, 30, 30), (eye_x, y - 120), 14)
    pg.draw.ellipse(screen, (0, 0, 0), (x - 120, y + 80, 240, 280))


def play_death_screen(screen, present, fps: int) -> None:
    """Show heartbeat shake, static and screen tears, then fade to black.

    The game waits here until the effect is over.

    Args:
        screen: The surface to draw on. Its current contents are the
            starting point of the effect.
        present: Function that puts the screen on the display.
        fps: Frames per second to run the effect at.
    """
    clock = pg.time.Clock()
    width, height = screen.get_size()
    snapshot = screen.copy()

    # Static: a few frames of random grey specks, made once and reused.
    noise = []
    for _ in range(4):
        grain = pg.Surface((width // 4, height // 4), pg.SRCALPHA)
        for _ in range(2500):
            pos = (random.randrange(width // 4), random.randrange(height // 4))
            grain.set_at(pos, (200, 200, 200, random.randint(20, 90)))
        noise.append(pg.transform.scale(grain, (width, height)))

    black = pg.Surface((width, height))

    for frame in range(100):
        pg.event.pump()

        # Heartbeat: two quick thumps every 50 frames.
        beat = frame % 50
        thump = max(0, 1 - abs(beat - 4) / 4, 0.7 * (1 - abs(beat - 15) / 4))

        shake = max(0, 20 - frame) + int(6 * thump)
        offset = (random.randint(-shake, shake), random.randint(-shake, shake))

        screen.fill((0, 0, 0))
        screen.blit(snapshot, offset)
        screen.blit(noise[frame // 3 % 4], (0, 0))

        if frame > 35 and random.random() < 0.12:  # screen tear
            y = random.randrange(height - 12)
            strip = screen.subsurface((0, y, width, 12)).copy()
            screen.blit(strip, (random.randint(-60, 60), y))

        black.set_alpha(max(0, min(255, (frame - 70) * 9)))
        screen.blit(black, (0, 0))
        present()
        clock.tick(fps)
    pg.event.clear(pg.KEYDOWN)  # so earlier key presses don't hit the menu


def fade_to_black(screen, present, fps: int, frames: int = 30) -> None:
    """Fade the current screen to black.

    The game waits here until the fade is done.

    Args:
        screen: The surface to draw on. Its current contents are faded.
        present: Function that puts the screen on the display.
        fps: Frames per second to run the fade at.
        frames: How many frames the fade takes.
    """
    clock = pg.time.Clock()
    snapshot = screen.copy()
    black = pg.Surface(screen.get_size())

    for i in range(1, frames + 1):
        pg.event.pump()  # keeps the window responsive
        black.set_alpha(255 * i // frames)
        screen.blit(snapshot, (0, 0))
        screen.blit(black, (0, 0))
        present()
        clock.tick(fps)
