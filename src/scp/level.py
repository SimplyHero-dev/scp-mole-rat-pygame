"""The map: walls, doors, props, lights and where the monsters spawn."""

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
    (400, 400),  # north_hall (new)
    (1100, 250),  # north_hall (new)
    (1700, 500),  # near upper exit (new)
    # Central area
    (2100, 1600),  # open corridor
    (1500, 1800),  # courtyard approach
    (1500, 2500),  # courtyard
    (2500, 2400),  # eastern courtyard approach
    (2800, 1800),  # central open area
    (1800, 1400),  # central approach (new)
    (2200, 2000),  # courtyard edge (new)
    (3100, 1600),  # central east (new)
    (2700, 3000),  # south of courtyard (new)
    # Western section
    (800, 1900),  # west entrance
    (800, 2550),  # west corridor
    (800, 3200),  # west corridor
    (300, 2700),  # west_2
    (250, 2000),  # west_1 (new)
    (250, 3300),  # west_3 (new)
    (400, 3900),  # west_4 (new)
    (900, 2800),  # west corridor (new)
    # Lower section
    (1700, 3500),  # lower approach
    (2100, 4200),  # lower_west
    (3300, 4200),  # lower_mid
    (3800, 3500),  # lower_mid entrance
    (1200, 4100),  # lower_west (new)
    (2800, 4100),  # lower_mid (new)
    (3600, 3900),  # lower approach (new)
    (2000, 3800),  # between lower rooms (new)
    # Eastern section
    (4700, 2900),  # east approach
    (5200, 3500),  # east_hall
    (5800, 4000),  # east_hall
    (6600, 4200),  # east_room
    (4500, 3400),  # east approach (new)
    (5000, 3100),  # east_hall (new)
    (5500, 3800),  # east_hall (new)
    (6400, 3900),  # east_room (new)
    (6000, 3400),  # near east doors (new)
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
# Indices of spawn points that are inside rooms
FLASH_MONSTER_ROOM_SPAWNS = {
    2,
    3,
    4,  # room_a, room_b, room_c
    19,
    20,
    21,  # west rooms
    28,
    29,
    30,  # lower rooms
    36,
    37,  # east_room area
}


def get_flash_monster_spawns(count: int = 10, rng=None, room_chance: float = 0.20):
    """Pick spawn positions for the flash monsters.

    Most monsters spawn in the open areas, and a few in the rooms.

    Args:
        count: How many positions to pick.
        rng: A 'random.Random', or None to use the default random generator.
        room_chance: Share of the monsters that spawn in rooms, from 0 to 1.

    Returns:
        A shuffled list of (x, y) positions, with no repeats.
    """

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


def get_lurker_spawns(count: int, taken, start, rng=None, min_distance: int = 600):
    """Pick spawn positions for the invisible monsters.

    Args:
        count: How many positions to pick.
        taken: Positions already used by other monsters.
        start: The player's start position.
        rng: A 'random.Random', or None to use the default random generator.
        min_distance: Closest a monster may be to the start, in pixels.
    """
    rng = rng or random
    free = [
        pos
        for pos in FLASH_MONSTER_SPAWNS
        if pos not in taken and pg.Vector2(pos).distance_to(start) >= min_distance
    ]
    return rng.sample(free, min(count, len(free)))


def weather(surface, area, rng, density: float = 1.0, strength: int = 14) -> None:
    """Make whatever is already drawn in 'area' look worn and dirty.

    Args:
        surface: Surface to draw on.
        area: Rect to make dirty. Nothing outside it is touched.
        rng: A 'random.Random', so the result is always the same.
        density: How many patches. 1.0 is about one per 150 pixels.
        strength: How visible the patches are (0-255, higher is more visible).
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


def horizontal_wall(x: int, y: int, length: int):
    """Create a wall that runs from left to right.

    Args:
        x: Left edge in pixels.
        y: Top edge in pixels.
        length: Length of the wall in pixels.

    Returns:
        The wall as a 'pg.Rect'.
    """
    return pg.Rect(x, y, length, WALL_THICKNESS)


def vertical_wall(x: int, y: int, length: int):
    """Create a wall that runs from top to bottom.

    Args:
        x: Left edge in pixels.
        y: Top edge in pixels.
        length: Length of the wall in pixels.

    Returns:
        The wall as a 'pg.Rect'.
    """
    return pg.Rect(x, y, WALL_THICKNESS, length)


def create_walls():
    """Create the rects of all the walls, including the outer walls.

    The right outer wall has a gap at 'MAIN_ENTRANCE'.

    Returns:
        A list of 'pg.Rect'.
    """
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


def horizontal_door(x: int, y: int, length: int):
    """Create the area of a door in a wall that runs from left to right.

    Args:
        x: Left edge in pixels.
        y: Top edge in pixels.
        length: Width of the door in pixels.

    Returns:
        The door's area as a 'pg.Rect'.
    """
    return pg.Rect(x, y, length, DOOR_THICKNESS)


def vertical_door(x: int, y: int, length: int):
    """Create the area of a door in a wall that runs from top to bottom.

    Args:
        x: Left edge in pixels.
        y: Top edge in pixels.
        length: Height of the door in pixels.

    Returns:
        The door's area as a 'pg.Rect'.
    """
    return pg.Rect(x, y, DOOR_THICKNESS, length)


def create_doors():
    """Create the areas of all the doors.

    Returns:
        A list of 'pg.Rect'.
    """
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


def draw_bed(surface, bed) -> None:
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


# Hospital prop colours
PROP_OUTLINE = (35, 35, 35)
METAL_COLOUR = (85, 91, 91)
METAL_LIGHT = (125, 130, 125)
CABINET_COLOUR = (100, 105, 101)
WOOD_COLOUR = (78, 65, 51)
SCREEN_COLOUR = (35, 55, 58)
WHEEL_COLOUR = (30, 30, 30)


def _draw_prop_shape(surface, kind: str, rect) -> None:
    """Draw the shape of a hospital prop, with a small shadow.

    Args:
        surface: Surface to draw on.
        kind: The type of prop, a key of 'PROP_SIZES'.
        rect: Where the prop goes.
    """
    # Subtle shadow
    shadow = rect.move(5, 5)
    pg.draw.rect(surface, (25, 25, 25), shadow)

    if kind == "cabinet":
        pg.draw.rect(surface, CABINET_COLOUR, rect)
        pg.draw.rect(surface, PROP_OUTLINE, rect, 4)
        pg.draw.line(
            surface,
            PROP_OUTLINE,
            (rect.centerx, rect.top),
            (rect.centerx, rect.bottom),
            3,
        )
        pg.draw.circle(surface, METAL_LIGHT, (rect.centerx - 7, rect.centery), 3)
        pg.draw.circle(surface, METAL_LIGHT, (rect.centerx + 7, rect.centery), 3)

    elif kind == "desk":
        pg.draw.rect(surface, WOOD_COLOUR, rect)
        pg.draw.rect(surface, PROP_OUTLINE, rect, 4)
        pg.draw.line(
            surface,
            (110, 95, 75),
            (rect.left + 8, rect.centery),
            (rect.right - 8, rect.centery),
            3,
        )

    elif kind == "computer":
        pg.draw.rect(surface, METAL_COLOUR, rect)
        pg.draw.rect(surface, PROP_OUTLINE, rect, 3)

        screen = rect.inflate(-8, -8)
        pg.draw.rect(surface, SCREEN_COLOUR, screen)
        pg.draw.rect(surface, METAL_LIGHT, screen, 2)

    elif kind == "chair":
        pg.draw.rect(surface, (65, 70, 72), rect)
        pg.draw.rect(surface, PROP_OUTLINE, rect, 3)

        back = pg.Rect(rect.left, rect.top, rect.width, max(5, rect.height // 4))
        pg.draw.rect(surface, METAL_LIGHT, back)

    elif kind == "cart":
        pg.draw.rect(surface, METAL_COLOUR, rect)
        pg.draw.rect(surface, PROP_OUTLINE, rect, 3)

        pg.draw.line(
            surface,
            METAL_LIGHT,
            (rect.left + 5, rect.centery),
            (rect.right - 5, rect.centery),
            3,
        )

        for pos in [
            (rect.left + 5, rect.top + 5),
            (rect.right - 5, rect.top + 5),
            (rect.left + 5, rect.bottom - 5),
            (rect.right - 5, rect.bottom - 5),
        ]:
            pg.draw.circle(surface, WHEEL_COLOUR, pos, 4)

    elif kind == "bin":
        pg.draw.rect(surface, (65, 75, 72), rect)
        pg.draw.rect(surface, PROP_OUTLINE, rect, 3)
        pg.draw.rect(surface, METAL_LIGHT, (rect.left - 2, rect.top, rect.width + 4, 5))

    elif kind == "iv":
        # IV stand
        cx = rect.centerx
        pg.draw.line(surface, METAL_LIGHT, (cx, rect.top), (cx, rect.bottom - 8), 3)
        pg.draw.line(
            surface, METAL_LIGHT, (cx - 12, rect.top + 8), (cx + 12, rect.top + 8), 3
        )
        pg.draw.rect(surface, (100, 130, 140), (cx - 6, rect.top + 12, 12, 18))
        pg.draw.circle(surface, PROP_OUTLINE, (cx, rect.bottom - 5), 7)

    elif kind == "bench":
        pg.draw.rect(surface, WOOD_COLOUR, rect)
        pg.draw.rect(surface, PROP_OUTLINE, rect, 3)

        pg.draw.line(
            surface,
            (115, 95, 72),
            (rect.left, rect.centery),
            (rect.right, rect.centery),
            3,
        )

    elif kind == "plant":
        pg.draw.rect(surface, (95, 65, 45), rect)
        pg.draw.rect(surface, PROP_OUTLINE, rect, 3)

        cx, cy = rect.center
        for dx, dy in [(0, -8), (-9, 0), (9, 0), (0, 8)]:
            pg.draw.circle(surface, (48, 75, 49), (cx + dx, cy + dy), 8)

    elif kind == "stretcher":
        pg.draw.rect(surface, METAL_COLOUR, rect)
        pg.draw.rect(surface, PROP_OUTLINE, rect, 3)

        mattress = rect.inflate(-8, -8)
        pg.draw.rect(surface, (110, 110, 100), mattress)

        for px in [rect.left + 8, rect.right - 8]:
            pg.draw.circle(surface, WHEEL_COLOUR, (px, rect.bottom - 3), 5)


def draw_prop(surface, kind: str, x: int, y: int, rng=None) -> None:
    """Draw a prop and make it look worn and dirty.

    Args:
        surface: Surface to draw on.
        kind: The type of prop, a key of 'PROP_SIZES'.
        x: Left edge in pixels.
        y: Top edge in pixels.
        rng: A 'random.Random', or None for the same result every time.
    """
    if rng is None:
        rng = random.Random(1)

    width, height = PROP_SIZES[kind]

    prop_surface = pg.Surface((width + 5, height + 5), pg.SRCALPHA)
    rect = pg.Rect(0, 0, width, height)

    _draw_prop_shape(prop_surface, kind, rect)

    weather(
        prop_surface,
        rect,
        rng,
        density=0.5,
        strength=18,
    )

    surface.blit(prop_surface, (x, y))


PROP_SIZES = {
    "cabinet": (65, 55),
    "desk": (180, 60),
    "computer": (40, 30),
    "chair": (40, 45),
    "cart": (65, 45),
    "bin": (30, 35),
    "iv": (30, 65),
    "bench": (180, 45),
    "plant": (55, 55),
    "stretcher": (65, 125),
}


def create_environment_props():
    """Return the hospital props as a list of (type, x, y) tuples."""
    return [
        # North hall
        ("desk", 100, 70),
        ("computer", 150, 80),
        ("chair", 400, 90),
        ("bench", 750, 70),
        ("cabinet", 1100, 70),
        ("bin", 1650, 500),
        ("plant", 1450, 480),
        # Upper patient rooms
        ("cabinet", 45, 680),
        ("iv", 350, 680),
        ("chair", 520, 1080),
        ("cabinet", 650, 680),
        ("iv", 950, 680),
        ("bin", 1120, 1100),
        ("cabinet", 1250, 680),
        ("iv", 1550, 680),
        ("chair", 1720, 1080),
        # Western rooms
        ("cabinet", 45, 1850),
        ("cabinet", 145, 1850),
        ("cabinet", 245, 1850),
        ("stretcher", 50, 2050),
        ("desk", 345, 1850),
        ("computer", 385, 1850),
        ("chair", 420, 1950),
        ("cabinet", 45, 2450),
        ("cabinet", 145, 2450),
        ("cart", 430, 2500),
        ("cabinet", 45, 3050),
        ("cabinet", 145, 3050),
        ("cabinet", 245, 3050),
        ("cabinet", 45, 3650),
        ("stretcher", 420, 3950),
        # Courtyard perimeter
        ("bench", 1100, 2050),
        ("plant", 1850, 2100),
        ("bench", 1100, 2900),
        ("plant", 1850, 2850),
        # Eastern hospital wing
        ("bench", 4350, 3200),
        ("cabinet", 4500, 4400),
        ("cart", 6100, 3250),
        ("stretcher", 6100, 4200),
        ("bin", 4300, 4400),
        # Eastern room
        ("desk", 6350, 3700),
        ("computer", 6400, 3710),
        ("cabinet", 6900, 3900),
    ]


def create_environment_prop_rects():
    """Return the rects of the props. They block movement."""
    return [
        pg.Rect(x, y, *PROP_SIZES[kind]) for kind, x, y in create_environment_props()
    ]


def create_bed(x: int, y: int, length: int = 160, width: int = 296):
    """Create the rect of a bed.

    Args:
        x: Left edge in pixels.
        y: Top edge in pixels.
        length: Size along the x axis in pixels.
        width: Size along the y axis in pixels.

    Returns:
        The bed as a 'pg.Rect'.
    """
    return pg.Rect(x, y, length, width)


def create_props():
    """Create the rects of the beds.

    Returns:
        A list of 'pg.Rect'.
    """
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
    """Create the light sources: a green light at the main entrance and a red one at each door.

    Returns:
        A list of 'LightSource'.
    """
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
    """Draw the whole map on one surface.

    Args:
        size: (width, height) of the map in pixels.
        walls: Not used. The walls are taken from 'create_walls'.

    Returns:
        A 'pg.Surface' with the floor, walls, beds and props.
    """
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

    for wall in create_walls():
        pg.draw.rect(surface, WALL_COLOUR, wall)
    for bed in create_props():
        draw_bed(surface, bed)

    prop_rng = random.Random(2)

    for kind, x, y in create_environment_props():
        draw_prop(surface, kind, x, y, prop_rng)

    return surface
