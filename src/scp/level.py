import random

import pygame as pg

from scp.lighting import LightSource

WORLD_RECT = pg.Rect(0, 0, 7056, 4560)

BACKGROUND_COLOUR = (35, 35, 35)
WALL_COLOUR = (75, 75, 75)
BED_END_COLOUR = (62, 40, 24)
BED_SHEET_COLOUR = (122, 120, 112)
BED_BLANKET_COLOUR = (58, 66, 80)
PILLOW_COLOUR = (170, 168, 158)
WALL_THICKNESS = 32
DOOR_THICKNESS = 32
ENTRANCE_SIZE = 384

MAIN_ENTRANCE = pg.Rect(
    WORLD_RECT.width - WALL_THICKNESS,
    WORLD_RECT.height // 2 - ENTRANCE_SIZE // 2,
    WALL_THICKNESS,
    ENTRANCE_SIZE,
)


FLASH_MONSTER_SPAWNS = [
    # Upper section
    (900, 300),  # north_hall
    (1450, 400),  # north_hall
    (300, 900),  # room_a
    (900, 900),  # room_b
    (1500, 950),  # room_c
    # Central area
    (2100, 1600),  # open corridor
    (1500, 1800),  # courtyard approach
    (1500, 2500),  # courtyard
    (2500, 2400),  # eastern courtyard approach
    (2800, 1800),  # central open area
    # Western section
    (800, 1900),  # west entrance
    (800, 2550),  # west corridor
    (800, 3200),  # west corridor
    (300, 2700),  # west_2
    # Lower section
    (1700, 3500),  # lower approach
    (2100, 4200),  # lower_west
    (3300, 4200),  # lower_mid
    (3800, 3500),  # lower_mid entrance
    # Eastern section
    (4700, 2900),  # east approach
    (5200, 3500),  # east_hall
    (5800, 4000),  # east_hall
    (6600, 4200),  # east_room
    # Additional central open area
    (2400, 1300),
    (3000, 1300),
    (3600, 1500),
    (3900, 2100),
    (3200, 2200),
    (2600, 2700),
    (3500, 2700),
    (3900, 2900),

    # Additional western and central corridors
    (1400, 1500),
    (800, 1500),
    (1400, 3200),

    # Additional lower open area
    (2500, 3300),
    (3300, 3400),

    # Additional eastern approach
    (4700, 2600),
    (5500, 2700),
]

# Spawn positions inside rooms (indices from FLASH_MONSTER_SPAWNS)
FLASH_MONSTER_ROOM_SPAWNS = {2, 3, 4, 13, 15, 16, 20, 21}


def get_flash_monster_spawns(count=10, rng=None, room_chance=0.20):
    """Select multiple unique monster spawn positions."""

    if rng is None:
        rng = random

    room_spawns = [
        pos
        for i, pos in enumerate(FLASH_MONSTER_SPAWNS)
        if i in FLASH_MONSTER_ROOM_SPAWNS
    ]

    open_spawns = [
        pos
        for i, pos in enumerate(FLASH_MONSTER_SPAWNS)
        if i not in FLASH_MONSTER_ROOM_SPAWNS
    ]

    room_count = round(count * room_chance)
    open_count = count - room_count

    room_count = min(room_count, len(room_spawns))
    open_count = min(open_count, len(open_spawns))

    selected = rng.sample(open_spawns, open_count)
    selected += rng.sample(room_spawns, room_count)

    rng.shuffle(selected)

    return selected


def get_lurker_spawns(count, taken, start, rng=None, min_distance=600):
    """Select spawn positions for the invisible monsters.

    Args:
        count: How many positions to pick.
        taken: Positions already used by other monsters.
        start: The player's start position.
        rng: A `random.Random`, or None for the shared one.
        min_distance: Closest a monster may be to the start, in pixels.
    """
    rng = rng or random
    free = [
        pos
        for pos in FLASH_MONSTER_SPAWNS
        if pos not in taken and pg.Vector2(pos).distance_to(start) >= min_distance
    ]
    return rng.sample(free, min(count, len(free)))


def weather(surface, area, rng, density=1.0, strength=14):
    """Make whatever is already drawn in `area` look worn and dirty.

    Args:
        surface: Surface to draw on.
        area: Rect to weather. Nothing outside it is touched.
        rng: A `random.Random`, so the result is repeatable.
        density: How many patches. 1.0 is about one per 150 pixels.
        strength: How visible the patches are (alpha, 0-255).
    """
    overlay = pg.Surface(area.size, pg.SRCALPHA)
    for _ in range(int(area.width * area.height * density / 150)):
        w = rng.randint(3, 12)
        h = rng.randint(3, 12)
        x = rng.randint(-w, area.width)
        y = rng.randint(-h, area.height)
        colour = (
            (255, 255, 255, strength) if rng.random() < 0.5 else (0, 0, 0, strength)
        )
        pg.draw.rect(overlay, colour, pg.Rect(x, y, w, h))
    surface.blit(overlay, area.topleft)


def horizontal_wall(x, y, length):
    return pg.Rect(x, y, length, WALL_THICKNESS)


def vertical_wall(x, y, length):
    return pg.Rect(x, y, WALL_THICKNESS, length)


def create_walls():
    w, h = WORLD_RECT.size
    t = WALL_THICKNESS
    return [
        # Outer walls
        horizontal_wall(0, 0, w),
        horizontal_wall(0, h - t, w),
        vertical_wall(0, 0, h),
        vertical_wall(w - t, 0, MAIN_ENTRANCE.top),
        vertical_wall(w - t, MAIN_ENTRANCE.bottom, h - MAIN_ENTRANCE.bottom),
        # Upper rooms
        horizontal_wall(t, 600, 1800),
        vertical_wall(600, 632, 632),
        vertical_wall(1200, 632, 632),
        vertical_wall(1800, 232, 1032),
        horizontal_wall(t, 1232, 200),
        horizontal_wall(400, 1232, 200),
        horizontal_wall(632, 1232, 200),
        horizontal_wall(1000, 1232, 200),
        horizontal_wall(1232, 1232, 200),
        horizontal_wall(1600, 1232, 200),
        # Courtyard
        horizontal_wall(1000, 2000, 1000),
        vertical_wall(1000, 2200, 800),
        vertical_wall(2000, 2000, 800),
        horizontal_wall(1032, 2968, 1000),
        # Left rooms
        horizontal_wall(t, 1800, 532),
        horizontal_wall(t, 2400, 532),
        horizontal_wall(t, 3000, 532),
        horizontal_wall(t, 3600, 532),
        vertical_wall(532, 1832, 400),
        vertical_wall(532, 2432, 400),
        vertical_wall(532, 3032, 400),
        vertical_wall(532, 3800, 728),
        # Lower rooms
        horizontal_wall(532, 3850, 1600),
        horizontal_wall(2332, 3850, 100),
        horizontal_wall(2632, 3850, 1600),
        vertical_wall(2367, 3850, 678),
        vertical_wall(4232, 3140, 1388),
        horizontal_wall(4232, 3140, 1000),
        horizontal_wall(5632, 3140, 600),
        vertical_wall(6232, 3140, 1200),
        horizontal_wall(6232, 3640, 624),
    ]


ROOMS = {
    # Upper rooms
    "north_hall": pg.Rect(32, 32, 1768, 568),
    "room_a": pg.Rect(32, 632, 568, 600),
    "room_b": pg.Rect(632, 632, 568, 600),
    "room_c": pg.Rect(1232, 632, 568, 600),
    # Courtyard
    "courtyard": pg.Rect(1032, 2032, 968, 936),
    # Left rooms
    "west_1": pg.Rect(32, 1832, 500, 568),
    "west_2": pg.Rect(32, 2432, 500, 568),
    "west_3": pg.Rect(32, 3032, 500, 568),
    "west_4": pg.Rect(32, 3632, 500, 896),
    # Lower rooms
    "lower_west": pg.Rect(564, 3882, 1803, 646),
    "lower_mid": pg.Rect(2399, 3882, 1833, 646),
    "east_hall": pg.Rect(4264, 3172, 1968, 1356),
    "east_room": pg.Rect(6264, 3672, 760, 856),
}


def horizontal_door(x, y, length):
    return pg.Rect(x, y, length, DOOR_THICKNESS)


def vertical_door(x, y, length):
    return pg.Rect(x, y, DOOR_THICKNESS, length)


def create_doors():
    return [
        # Upper rooms
        horizontal_door(232, 1232, 168),
        horizontal_door(832, 1232, 168),
        horizontal_door(1432, 1232, 168),
        vertical_door(1800, 32, 200),
        # Courtyard
        vertical_door(1000, 2032, 168),
        vertical_door(2000, 2800, 168),
        # Left rooms
        vertical_door(532, 2232, 168),
        vertical_door(532, 2832, 168),
        vertical_door(532, 3432, 168),
        vertical_door(532, 3632, 168),
        # Lower rooms
        horizontal_door(2132, 3850, 200),
        horizontal_door(2432, 3850, 200),
        horizontal_door(5232, 3140, 200),
        horizontal_door(5432, 3140, 200),
        vertical_door(6232, 4340, 188),
        horizontal_door(6856, 3640, 168),
    ]


def draw_bed(surface, bed):
    """Draw a bed with a pillow and brown ends. The head is the top edge.

    Args:
        surface: Surface to draw on.
        bed: The bed's rect, as made by 'create_bed'.
    """
    rng = random.Random(1)
    end = 10

    pg.draw.rect(surface, BED_SHEET_COLOUR, bed)  # mattress

    # blanket: from below the pillow down to the foot end
    blanket = pg.Rect(
        bed.left, bed.top + end + 70, bed.width, bed.height - end * 2 - 70
    )
    pg.draw.rect(surface, BED_BLANKET_COLOUR, blanket)

    # pillow, centered near the head
    pillow = pg.Rect(0, 0, bed.width - 40, 50)
    pillow.midtop = (bed.centerx, bed.top + end + 8)
    pg.draw.rect(surface, PILLOW_COLOUR, pillow)
    pg.draw.rect(surface, BED_SHEET_COLOUR, pillow, 2)  # outline

    # brown ends (headboard and footboard)
    pg.draw.rect(surface, BED_END_COLOUR, pg.Rect(bed.left, bed.top, bed.width, end))
    pg.draw.rect(
        surface, BED_END_COLOUR, pg.Rect(bed.left, bed.bottom - end, bed.width, end)
    )
    weather(surface, bed, rng)


def create_bed(x, y, length=160, width=296):
    return pg.Rect(x, y, length, width)


def create_props():
    return [
        create_bed(420, 650),
        create_bed(1020, 650),
        create_bed(1620, 650),
    ]


DOOR_LIGHT = {
    "radius": 70,
    "colour": (220, 40, 30),
    "strength": 80,
    "flicker": 0.1,
}


def create_lights():
    lights = [
        LightSource(
            (MAIN_ENTRANCE.left - 48, MAIN_ENTRANCE.centery),
            radius=110,
            colour=(40, 220, 90),
            strength=120,
            sign=(28, 12),
        ),
    ]
    for area in create_doors():
        lights.append(LightSource(area.center, **DOOR_LIGHT))
    return lights


def render_level(size, walls):
    surface = pg.Surface(size)
    surface.fill(BACKGROUND_COLOUR)

    rng = random.Random(1)
    for _ in range(4000):
        x = rng.randrange(size[0])
        y = rng.randrange(size[1])
        w = rng.randint(8, 60)
        h = rng.randint(8, 60)
        shade = rng.randint(-5, 5)
        colour = tuple(c + shade for c in BACKGROUND_COLOUR)
        pg.draw.rect(surface, colour, (x, y, w, h))

    for wall in walls:
        pg.draw.rect(surface, WALL_COLOUR, wall)
    for bed in create_props():
        draw_bed(surface, bed)

    return surface
