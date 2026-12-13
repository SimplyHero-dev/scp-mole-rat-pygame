"""The game window and how the game surface is scaled to fit it."""

import pygame as pg


class Display:
    """The game window.

    The game draws on a surface with a fixed size, which 'present' scales to fit
    the window.

    Attributes:
        size: (width, height) of the game surface.
        fullscreen: Whether the window is fullscreen.
        game_surface: The fixed-size surface everything is drawn on.
        window: The window surface.
    """

    def __init__(self, size, fullscreen: bool = False) -> None:
        """Initialize the display and open the window.

        Args:
            size: (width, height) of the game surface.
            fullscreen: Open the window in fullscreen.
        """
        self.size = size
        self.fullscreen = fullscreen

        self.game_surface = pg.Surface(size)
        self.window = None

        self._create_window()

    def _create_window(self) -> None:
        """Open the window, fullscreen or as a resizable 1280x720 window."""
        if self.fullscreen:
            self.window = pg.display.set_mode((0, 0), pg.FULLSCREEN)
        else:
            self.window = pg.display.set_mode((1280, 720), pg.RESIZABLE)

    def toggle_fullscreen(self) -> None:
        """Switch between fullscreen and a window."""
        self.fullscreen = not self.fullscreen
        self._create_window()

    def present(self) -> None:
        """Draw the game surface in the window, scaled to fit.

        The game surface keeps its shape when it is scaled. It is placed in the
        middle of the window, and any empty space is filled with black bars.
        """

        # black out the entire window/screen.
        self.window.fill((0, 0, 0))

        window_width, window_height = self.window.get_size()
        game_width, game_height = self.size

        scale = min(
            window_width / game_width,
            window_height / game_height,
        )

        scaled_size = (
            round(game_width * scale),
            round(game_height * scale),
        )

        scaled = pg.transform.scale(self.game_surface, scaled_size)

        x = (window_width - scaled_size[0]) // 2
        y = (window_height - scaled_size[1]) // 2

        self.window.blit(scaled, (x, y))
        pg.display.flip()
