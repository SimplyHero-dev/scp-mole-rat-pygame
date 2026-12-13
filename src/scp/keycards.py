"""Keycards that the player picks up to open locked doors."""

import enum
import math

import pygame as pg

from scp.sprites import Layer, Sprite


class CardId(enum.Enum):
    """Identifies each keycard."""

    guard = "guard"
    records = "records"


CARD_NAMES = {
    CardId.guard: "Guard keycard",
    CardId.records: "Records keycard",
}

CARD_COLOURS = {
    CardId.guard: (60, 120, 200),
    CardId.records: (200, 160, 50),
}


class Keycard(Sprite):
    """A keycard lying on the map.

    Attributes:
        card_id: The 'CardId' of this card.
    """

    _layer = Layer.items

    def __init__(self, card_id, **kwargs):
        """Initialize the keycard.

        Args:
            card_id: The 'CardId' of this card.
            **kwargs: Passed to 'Sprite.__init__'.
        """
        super().__init__(**kwargs)
        self.card_id = card_id

    @classmethod
    def create(cls, card_id, position, groups):
        """Create a keycard with placeholder graphics.

        Args:
            card_id: The 'CardId' of the card.
            position: (x, y) position of the center of the card.
            groups: Sprite groups to add the card to.

        Returns:
            The new 'Keycard'.
        """
        surface = pg.Surface((20, 14))
        surface.fill(CARD_COLOURS[card_id])
        pg.draw.rect(surface, (20, 20, 20), surface.get_rect(), 1)
        return cls.create_from_surface(
            groups=groups,
            surface=surface,
            position=position,
            card_id=card_id,
        )

    def distance_to(self, point) -> float:
        """Get the distance from a point to the card.

        Args:
            point: (x, y) position.

        Returns:
            The distance in pixels, or 0 if the point is on the card.
        """
        dx = max(self.rect.left - point[0], 0, point[0] - self.rect.right)
        dy = max(self.rect.top - point[1], 0, point[1] - self.rect.bottom)
        return math.hypot(dx, dy)

    def interact(self, player):
        """Pick up the card.

        Args:
            player: The 'Player' picking it up.

        Returns:
            A message to show the player.
        """
        player.add_card(self.card_id)
        self.kill()
        return f"Picked up: {CARD_NAMES[self.card_id]}"
