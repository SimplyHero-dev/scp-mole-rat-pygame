import math

import pygame as pg

from scp.sprites import Layer, Sprite

NOTE_COLOUR = (210, 200, 160)
NOTE_OUTLINE = (40, 35, 25)


class Note(Sprite):
    _layer = Layer.items

    def __init__(self, title, body, **kwargs):
        super().__init__(**kwargs)
        self.title = title
        self.body = body
        self.read = False

    @classmethod
    def create(cls, title, body, position, groups):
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

    def distance_to(self, point):
        dx = max(self.rect.left - point[0], 0, point[0] - self.rect.right)
        dy = max(self.rect.top - point[1], 0, point[1] - self.rect.bottom)
        return math.hypot(dx, dy)

    def interact(self, player):
        self.read = True
        return ("NOTE", self.title, self.body)
