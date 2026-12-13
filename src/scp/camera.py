"""A scrolling camera that follows a position in the world."""

import pygame as pg


class Camera:
    """A view into the world that follows a target.

    Attributes:
        view: Size of the screen as a 'pg.Vector2'.
        world: Size of the world as a 'pg.Vector2'.
        offset: World position of the top-left corner of the screen.
    """

    def __init__(self, view_size, world_size):
        """Initialize the camera.

        Args:
            view_size: (width, height) of the screen.
            world_size: (width, height) of the world.
        """
        self.view = pg.Vector2(view_size)
        self.world = pg.Vector2(world_size)
        self.offset = pg.Vector2(0, 0)

    def follow(self, target):
        """Center the view on a position without going outside the world.

        Args:
            target: (x, y) world position to follow.
        """
        offset = pg.Vector2(target) - self.view / 2
        offset.x = max(0, min(offset.x, self.world.x - self.view.x))
        offset.y = max(0, min(offset.y, self.world.y - self.view.y))
        self.offset = offset

    def apply(self, rect):
        """Move a rect from world coordinates to screen coordinates.

        Args:
            rect: A 'pg.Rect' in world coordinates.

        Returns:
            A moved copy of the rect.
        """
        return rect.move(-round(self.offset.x), -round(self.offset.y))

    def to_screen(self, point):
        """Convert a world position to a screen position.

        Args:
            point: (x, y) in world coordinates.

        Returns:
            The position on the screen as a 'pg.Vector2'.
        """
        return pg.Vector2(point) - self.offset

    def to_world(self, point):
        """Convert a screen position to a world position.

        Args:
            point: (x, y) in screen coordinates, for example the mouse position.

        Returns:
            The position in the world as a 'pg.Vector2'.
        """
        return pg.Vector2(point) + self.offset
