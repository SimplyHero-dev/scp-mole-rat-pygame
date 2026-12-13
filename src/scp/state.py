"""The states the game can be in."""

import enum


class GameState(enum.Enum):
    """The screens and phases of the game."""

    unknown = "unknown"
    initializing = "initializing"
    initialized = "initialized"
    map_editing = "map_editing"
    game_playing = "game_playing"
    paused = "game_pause"
    main_menu = "main_menu"
    game_ending = "game_ended"
    intro = "intro"
    quitting = "quitting"


class StateError(Exception):
    """Raised when something happens in the wrong state."""
