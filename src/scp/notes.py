"""Notes that the player can read."""

import math

import pygame as pg

from scp.sprites import Layer, Sprite

NOTE_COLOUR = (210, 200, 160)
NOTE_OUTLINE = (40, 35, 25)


class Note(Sprite):
    """A note lying on the map.

    Attributes:
        title: The title of the note.
        body: The text of the note, as a list of lines.
        read: Whether the player has read the note.
    """

    _layer = Layer.items

    def __init__(self, title: str, body, **kwargs) -> None:
        """Initialize the note.

        Args:
            title: The title of the note.
            body: The text of the note, as a list of lines.
            **kwargs: Passed to 'Sprite.__init__'.
        """
        super().__init__(**kwargs)
        self.title = title
        self.body = body
        self.read = False

    @classmethod
    def create(cls, title: str, body, position, groups):
        """Create a note with placeholder graphics.

        Args:
            title: The title of the note.
            body: The text of the note, as a list of lines.
            position: (x, y) position of the center of the note.
            groups: Sprite groups to add the note to.

        Returns:
            The new 'Note'.
        """
        surface = pg.Surface((28, 36))
        surface.fill(NOTE_COLOUR)
        pg.draw.rect(surface, NOTE_OUTLINE, surface.get_rect(), 2)
        pg.draw.line(surface, NOTE_OUTLINE, (4, 6), (24, 6), 1)

        return cls.create_from_surface(
            groups=groups,
            surface=surface,
            position=position,
            title=title,
            body=body,
        )

    def distance_to(self, point) -> float:
        """Get the distance from a point to the note.

        Args:
            point: (x, y) position.

        Returns:
            The distance in pixels, or 0 if the point is on the note.
        """
        dx = max(self.rect.left - point[0], 0, point[0] - self.rect.right)
        dy = max(self.rect.top - point[1], 0, point[1] - self.rect.bottom)
        return math.hypot(dx, dy)

    def interact(self, player):
        """Mark the note as read.

        Args:
            player: The 'Player' reading it.

        Returns:
            A tuple '("NOTE", title, body)'. It tells the game loop to show the note.
        """
        self.read = True
        return ("NOTE", self.title, self.body)
