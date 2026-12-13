"""The base sprite and its animation states and draw layers."""

import enum
from itertools import cycle

import pygame as pg

from scp.asset_loader import IMAGE_SPRITES


class AnimationState(enum.Enum):
    """The animations a sprite can be playing."""

    stopped = "stopped"
    walking = "walking"
    dying = "dying"
    exploding = "exploding"
    idle = "idle"
    hit = "hit"
    attack = "attack"

    @classmethod
    def state_kill_sprite(cls, state):
        """Check whether a sprite is removed when this animation ends.

        Args:
            state: The 'AnimationState' to check.

        Returns:
            True for 'dying' and 'exploding', otherwise False.
        """
        return state in (cls.exploding, cls.dying)


class Sprite(pg.sprite.Sprite):
    """A sprite that can rotate, swap images, animate and has a collision mask.

    Attributes:
        image: The surface that is drawn (already rotated).
        surface: The source surface before rotation.
        image_tiles: Pre-loaded tile surfaces, keyed by (flipped_x, flipped_y,
            index). Can be None.
        index: Tile index of the current image, or None if the sprite was made
            from a plain surface.
        rect: Position and size of the sprite. It is updated after rotation.
        mask: Collision mask made from 'image'.
        orientation: Rotation in degrees (counter-clockwise).
        flipped_x: Whether the horizontally flipped tile is used.
        flipped_y: Whether the vertically flipped tile is used.
    """

    @classmethod
    def create_from_tile(
        cls,
        index,
        groups,
        image_tiles=IMAGE_SPRITES,
        flipped_x: bool = False,
        flipped_y: bool = False,
        **kwargs,
    ):
        """Create a sprite from a pre-loaded tile.

        Args:
            index: Tile index to look up in 'image_tiles'.
            groups: Sprite group(s) the new sprite is added to.
            image_tiles: Tile lookup, keyed by (flipped_x, flipped_y, index).
            flipped_x: Use the horizontally flipped tile.
            flipped_y: Use the vertically flipped tile.
            **kwargs: Passed to '__init__' (e.g. 'orientation', 'position').

        Returns:
            A new instance of 'cls'.
        """
        image = image_tiles[(flipped_x, flipped_y, index)]
        rect = image.get_rect()
        return cls(
            image=image,
            image_tiles=image_tiles,
            index=index,
            groups=groups,
            rect=rect,
            **kwargs,
        )

    @classmethod
    def create_from_surface(
        cls,
        groups,
        surface,
        **kwargs,
    ):
        """Create a sprite from a pygame Surface.

        Args:
            groups: Sprite group(s) the new sprite is added to.
            surface: The surface to use as the sprite image.
            **kwargs: Passed to '__init__' (e.g. 'orientation', 'position').

        Returns:
            A new instance of 'cls' with 'index' set to None.
        """
        rect = surface.get_rect()
        return cls(
            groups=groups,
            image=surface,
            index=None,
            rect=rect,
            **kwargs,
        )

    def __init__(
        self,
        groups,
        image_tiles=None,
        index=None,
        rect=None,
        image=None,
        orientation: float = 0,
        position=(0, 0),
        flipped_x: bool = False,
        flipped_y: bool = False,
        animation_state=AnimationState.stopped,
        frames=None,
        animation_speed: int = 6,
        _animation_tick: int = 0,
        frame_source=None,
        frame_source_flipped=None,
    ) -> None:
        """Initialize the sprite. See the class docstring for the attributes.

        Args:
            groups: Sprite group(s) to add this sprite to.
            image_tiles: Tile lookup used by 'set_sprite_index'.
            index: Tile index of 'image', if it came from a tile.
            rect: Starting rect. Normally 'image.get_rect()'.
            image: Starting surface. If None, no mask or rotation is set up.
            orientation: Starting rotation in degrees (counter-clockwise).
            position: Starting center position, or None to keep the rect as it is.
            flipped_x: Use the horizontally flipped tiles.
            flipped_y: Use the vertically flipped tiles.
            animation_state: The 'AnimationState' the sprite starts in.
            frames: The frames still to show for each animation state. Set by
                'set_animation'.
            animation_speed: How many game frames each picture is shown for.
                A lower number is faster.
        """
        super().__init__(groups)
        self.image = image
        self.image_tiles = image_tiles
        self.index = index
        self.rect = rect
        self.orientation = orientation
        self.flipped_x = flipped_x
        self.flipped_y = flipped_y
        self.animation_state = animation_state
        self.frames = frames
        self.animation_speed = animation_speed
        self._animation_tick = _animation_tick
        self.frame_source = frame_source
        self.frame_source_flipped = frame_source_flipped
        self._last_angle = None
        if self.image is not None:
            self.mask = pg.mask.from_surface(self.image)
            self.surface = self.image.copy()
            self.rotate(self.orientation)
        if self.rect is not None and position is not None:
            self.move(position)

    def move(self, position, center: bool = True) -> None:
        """Move the sprite.

        Args:
            position: (x, y) target position.
            center: If True, 'position' is where the center of the sprite goes.
                Otherwise it is where the top-left corner goes.
        """
        if center:
            self.rect.center = position
        else:
            self.rect.topleft = position

    def rotate(self, angle: float) -> None:
        """Rotate the sprite around its center.

        Args:
            angle: Rotation in degrees, counter-clockwise. Angles above 359 start
                over at 0.
        """
        if angle == self._last_angle:
            return
        new_image = pg.transform.rotate(self.surface, angle % 360)
        new_rect = new_image.get_rect(center=self.rect.center)
        self.image = new_image
        self.rect = new_rect
        self.mask = pg.mask.from_surface(self.image)
        self._last_angle = angle

    def set_sprite_index(self, index: int) -> None:
        """Swap the sprite's image to another tile, keeping position and angle.

        Uses the current 'flipped_x' and 'flipped_y' flags to find the tile.

        Args:
            index: Tile index to switch to.
        """
        self.image = self.image_sprites[(self.flipped_x, self.flipped_y, index)]
        self.surface = self.image.copy()
        self.rect = self.image.get_rect(center=self.rect.center)
        self.mask = pg.mask.from_surface(self.image)
        self.index = index
        self.rotate(self.orientation)

    def animate(self) -> None:
        """Advance the animation. Call once per frame.

        The frame changes every 'animation_speed' calls. When the animation ends the
        sprite stops, or is removed if it was dying or exploding.
        """
        if self.frames is not None:
            roll = self.frames.get(self.animation_state, None)
            if roll is not None:
                self._animation_tick += 1
                if self._animation_tick < self.animation_speed:
                    return
                self._animation_tick = 0

                try:
                    next_index = next(roll)
                    if next_index != self.index:
                        self.index = next_index
                        self.set_frame_by_index(next_index)
                except StopIteration:
                    if AnimationState.state_kill_sprite(self.animation_state):
                        self.kill()
                    self.animation_state = AnimationState.stopped

    def set_animation(
        self, state, source, source_flipped=None, loop: bool = False
    ) -> None:
        """Switch animation, showing frame 0 immediately.

        Args:
            state: The 'AnimationState' to switch to.
            source: List of surfaces for this animation.
            source_flipped: Mirrored surfaces, used when 'flipped_x' is set.
            loop: Repeat forever instead of stopping after one run.
        """
        self.frame_source = source
        self.frame_source_flipped = source_flipped
        if loop:
            # frame 0 is shown now, so the cycle starts at 1 and wraps to 0.
            order = list(range(1, len(source))) + [0]
            self.frames = {state: cycle(order)}
        else:
            self.frames = {state: iter(range(1, len(source)))}
        self.animation_state = state
        self._animation_tick = 0
        self.index = 0
        self.set_frame_by_index(0)

    def set_frame_by_index(self, index: int) -> None:
        """Show a frame of the current animation, mirrored if 'flipped_x' is set.

        Args:
            index: Index of the frame in the frame list.
        """
        if self.flipped_x and self.frame_source_flipped is not None:
            frames = self.frame_source_flipped
        else:
            frames = self.frame_source
        self.surface = frames[index]
        self._last_angle = None
        self.rotate(self.orientation)


class Layer(enum.IntEnum):
    """Draw-order layers; higher values are drawn on top.

    Used via the '_layer' class attribute with pygame's LayeredUpdates.
    """

    background = 0
    items = 1
    enemies = 2
    player = 3
    bullets = 4
    effects = 5


class Background(Sprite):
    """A sprite drawn behind everything else, which the player cannot use."""

    _layer = Layer.background
