"""Doors that can be opened and closed, and doors that need keycards."""

import math

import pygame as pg

from scp.sprites import Layer, Sprite

CLOSED_COLOUR = (86, 91, 102)
OPEN_COLOUR = (86, 91, 102)


class Door(Sprite):
    """A door that blocks movement while it is closed.

    Attributes:
        solid: Rect that blocks movement while the door is closed.
        solid_rects: Shared list of blocking rects. The door adds and removes
            its own rect.
        closed_image: Image shown while the door is closed.
        open_image: Image shown while the door is open.
        is_open: Whether the door is open.
    """

    _layer = Layer.items

    def __init__(self, area, solid_rects, open_image, **kwargs):
        """Initialize the door and make it block movement.

        Args:
            area: 'pg.Rect' that the door covers.
            solid_rects: Shared list of rects that block movement. The door adds
                its own rect to it.
            open_image: Surface shown while the door is open.
            **kwargs: Passed to 'Sprite.__init__' (for example 'groups' and 'image').
        """
        super().__init__(**kwargs)
        self.rect.topleft = area.topleft
        self.solid = pg.Rect(area)
        self.solid_rects = solid_rects
        self.closed_image = self.image
        self.open_image = open_image
        self.is_open = False
        solid_rects.append(self.solid)

    @classmethod
    def create(cls, area, groups, solid_rects):
        """Create a door with placeholder graphics.

        Args:
            area: 'pg.Rect' that the door covers.
            groups: Sprite groups to add the door to.
            solid_rects: Shared list of rects that block movement.

        Returns:
            The new 'Door'.
        """
        closed = pg.Surface(area.size)
        closed.fill(CLOSED_COLOUR)
        opened = pg.Surface(area.size, pg.SRCALPHA)
        pg.draw.rect(opened, OPEN_COLOUR, opened.get_rect(), 3)
        return cls.create_from_surface(
            groups=groups,
            surface=closed,
            position=area.center,
            area=area,
            solid_rects=solid_rects,
            open_image=opened,
        )

    def distance_to(self, point) -> float:
        """Get the distance from a point to the door.

        Args:
            point: (x, y) position.

        Returns:
            The distance in pixels, or 0 if the point is inside the door.
        """
        dx = max(self.solid.left - point[0], 0, point[0] - self.solid.right)
        dy = max(self.solid.top - point[1], 0, point[1] - self.solid.bottom)
        return math.hypot(dx, dy)

    def toggle(self, blocker=None) -> bool:
        """Open the door if it is closed, and close it if it is open.

        Args:
            blocker: Rect that stops the door from closing if they overlap, for
                example the player's hitbox.

        Returns:
            True if the door changed, False if the blocker stopped it closing.
        """
        if self.is_open:
            if blocker is not None and blocker.colliderect(self.solid):
                return False
            self.solid_rects.append(self.solid)
            self.image = self.closed_image
        else:
            self.solid_rects.remove(self.solid)
            self.image = self.open_image
        self.is_open = not self.is_open
        return True

    def interact(self, player):
        """Open or close the door for the player.

        Args:
            player: The 'Player' using the door.
        """
        self.toggle(player.hitbox)


LOCKED_COLOUR = (90, 30, 30)


class LockedDoor(Door):
    """A door that needs keycards before it can be opened.

    Attributes:
        required_cards: The 'CardId' values the player must have.
        unlocked_image: Closed-door image shown after unlocking.
        locked_message: Text shown when the player is missing cards.
        locked: Whether the door is still locked.
    """

    def __init__(
        self,
        required_cards,
        unlocked_image,
        locked_message: str = "It's locked.",
        **kwargs,
    ) -> None:
        """Initialize the locked door.

        Args:
            required_cards: The 'CardId' values the player must have.
            unlocked_image: Closed-door image shown after unlocking.
            locked_message: Text shown when the player is missing cards.
            **kwargs: Passed to 'Door.__init__'.
        """

        super().__init__(**kwargs)
        self.required_cards = frozenset(required_cards)
        self.unlocked_image = unlocked_image
        self.locked_message = locked_message
        self.locked = True

    @classmethod
    def create(
        cls,
        area,
        groups,
        solid_rects,
        required_cards,
        locked_message: str = "It's locked.",
    ):
        """Create a locked door with placeholder graphics.

        Args:
            area: 'pg.Rect' that the door covers.
            groups: Sprite groups to add the door to.
            solid_rects: Shared list of rects that block movement.
            required_cards: The 'CardId' values the player must have.
            locked_message: Text shown when the player is missing cards.

        Returns:
            The new 'LockedDoor'.
        """
        locked = pg.Surface(area.size)
        locked.fill(LOCKED_COLOUR)
        unlocked = pg.Surface(area.size)
        unlocked.fill(CLOSED_COLOUR)
        opened = pg.Surface(area.size, pg.SRCALPHA)
        pg.draw.rect(opened, OPEN_COLOUR, opened.get_rect(), 3)
        return cls.create_from_surface(
            groups=groups,
            surface=locked,
            position=area.center,
            area=area,
            solid_rects=solid_rects,
            open_image=opened,
            required_cards=required_cards,
            unlocked_image=unlocked,
            locked_message=locked_message,
        )

    def unlock(self) -> None:
        """Unlock the door. It works like a normal door after this."""
        self.locked = False
        self.closed_image = self.unlocked_image
        if not self.is_open:
            self.image = self.closed_image

    def interact(self, player):
        """Unlock and open the door if the player has all the cards.

        Args:
            player: The 'Player' using the door.

        Returns:
            A message to show the player, or None if there is none.
        """
        if not self.locked:
            return super().interact(player)

        missing = player.missing_cards(self.required_cards)
        if missing:
            have = len(self.required_cards) - len(missing)
            return f"{self.locked_message} ({have}/{len(self.required_cards)} keycards)"
        self.unlock()
        self.toggle(player.hitbox)
        return "Access granted."
