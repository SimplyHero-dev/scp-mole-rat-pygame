import importlib.resources

import pygame as pg

FLASH_MONSTER_SCALE = 2.5


def load(module_path, name):
    ref = importlib.resources.files(module_path) / name
    return importlib.resources.as_file(ref)


def import_image(asset_name: str):
    with load("scp.assets.gfx", asset_name) as resource:
        return pg.image.load(resource).convert_alpha()


def import_sound(asset_name: str):
    with load("scp.assets.audio", asset_name) as resource:
        return pg.mixer.Sound(resource)


SOUND_FILES = {
    "ambient": "ambient.wav",
    "lurker_1": "lurker_1.wav",
    "jumpscare": "jumpscare.wav",
    "shoot": "shoot.wav",
}

SOUNDS = {}


def import_spritesheet(asset_name: str, frame_width: int, frame_height: int):
    """
    Loads a spritesheet and slices it into individual frame Surfaces, reading left-to-right, top-to-bottom.

    Returns:
        The individual frames sliced from a spritesheet
    """
    with load("scp.assets.gfx", asset_name) as resource:
        sheet = pg.image.load(resource).convert_alpha()

    sheet_width, sheet_height = sheet.get_size()
    frames = []
    for y in range(0, sheet_height, frame_height):
        for x in range(0, sheet_width, frame_width):
            frame = sheet.subsurface(pg.Rect(x, y, frame_width, frame_height)).copy()
            frames.append(frame)
    return frames


def load_all_sounds():
    """Load the sounds. Does nothing if there is no audio device."""
    if pg.mixer.get_init() is None:
        return
    pg.mixer.set_num_channels(16)
    pg.mixer.set_reserved(8)  # channels 0-7 are for 'Soundscape' only
    for name, filename in SOUND_FILES.items():
        SOUNDS[name] = import_sound(filename)


SPRITES = {
    "backdrop": "main_menu_background.png",
    "blank": "blank.png",
    "player": "player.png",
}

IMAGE_SPRITES = {}


def load_all_images():
    for sprite_index, sprite_name in SPRITES.items():
        img = import_image(sprite_name)
        for flipped_x in (True, False):
            for flipped_y in (True, False):
                new_img = pg.transform.flip(img, flip_x=flipped_x, flip_y=flipped_y)
                IMAGE_SPRITES[(flipped_x, flipped_y, sprite_index)] = new_img


PLAYER_WALKING = []
FLASH_MONSTER_IDLE = []
FLASH_MONSTER_WALKING = []
FLASH_MONSTER_HIT = []
FLASH_MONSTER_ATTACK = []


def load_all_animations():
    PLAYER_WALKING.clear()
    PLAYER_WALKING.extend(
        import_spritesheet(
            "soldierwalking.png",
            frame_width=160,
            frame_height=230,
        )
    )

    FLASH_MONSTER_IDLE.clear()
    FLASH_MONSTER_IDLE.extend(
        pg.transform.scale_by(frame, FLASH_MONSTER_SCALE)
        for frame in import_spritesheet(
            "Idle_4.png",
            frame_width=128,
            frame_height=128,
        )[12:16]
    )

    FLASH_MONSTER_WALKING.clear()
    FLASH_MONSTER_WALKING.extend(
        pg.transform.scale_by(frame, FLASH_MONSTER_SCALE)
        for frame in import_spritesheet(
            "Run.png",
            frame_width=128,
            frame_height=128,
        )[18:24]
    )

    FLASH_MONSTER_HIT.clear()
    FLASH_MONSTER_HIT.extend(
        pg.transform.scale_by(frame, FLASH_MONSTER_SCALE)
        for frame in import_spritesheet(
            "hit_1.png",
            frame_width=128,
            frame_height=128,
        )[15:20]
    )

    FLASH_MONSTER_ATTACK.clear()
    FLASH_MONSTER_ATTACK.extend(
        pg.transform.scale_by(frame, FLASH_MONSTER_SCALE)
        for frame in import_spritesheet(
            "Attack_5.png",
            frame_width=128,
            frame_height=128,
        )[42:56]
    )

    # ___FLIPPED = [pygame.transform.flip(frame, True, False) for frame in ___]
