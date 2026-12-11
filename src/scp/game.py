from dataclasses import dataclass, field

import pygame as pg

from scp.audio import Soundscape
from scp.camera import Camera
from scp.display import Display
from scp.doors import Door, LockedDoor
from scp.factory import SpriteFactory
from scp.game_loop import GameLoop, GameMenu, GamePause, GamePlaying, GameEnding, GameIntro
from scp.grid import TILE_HEIGHT, TILE_WIDTH, TILES_X, TILES_Y
from scp.keycards import CardId, Keycard
from scp.level import (
    MAIN_ENTRANCE,
    WORLD_RECT,
    create_environment_props,
    create_environment_prop_rects,
    create_doors,
    create_lights,
    create_props,
    create_walls,
    get_flash_monster_spawns,
    get_lurker_spawns,
    render_level,
)
from scp.lighting import Darkness
from scp.notes import Note
from scp.player import Player
from scp.sprites import AnimationState
from scp.state import GameState, StateError

SCREENRECT = pg.Rect(0, 0, TILE_WIDTH * TILES_X, TILE_HEIGHT * TILES_Y)


@dataclass
class ScpGame:
    """The game: shared state display, and the loop for each screen.

    Create instances with 'ScpGame.create', which also runs 'init'. Then
    call 'start_game' to enter the main menu.

    Attributes:
        screen: The surface the game draws onto. None until 'init' runs.
        screen_rect: Size and position of the game area in pixels.
        fullscreen: Whether the display starts in fullscreen mode.
        state: The current 'GameState'. Loops watch this to know when to stop.
        game_menu: Loop for the main menu. Set by 'init'.
        game_playing: Loop for the gameplay. Set by 'init'.
        display: Display wrapper that presents the game surface and toggles
        fullscreen. Created by 'init'.
    """

    screen: pg.Rect
    screen_rect: pg.Rect
    fullscreen: bool
    state: GameState
    intro_seen: bool = False
    game_menu: GameLoop = field(init=False, default=None)
    game_playing: GameLoop = field(init=False, default=None)
    game_pause: GameLoop = field(init=False, default=None)
    game_ending: GameLoop = field(init=False, default=None)
    game_intro: GameLoop = field(init=False, default=None)

    @classmethod
    def create(cls, fullscreen=False):
        """Create a game and initialize pygame, the display, and assets.

        Args:
            fullscreen: Whether to start in fullscreen mode. The default
            starts in windowed.

        Returns:
            A fully initialized 'ScpGame', in the 'GameState.initialized'
            state and ready for 'start_game'.
        """
        game = cls(
            screen=None,
            screen_rect=SCREENRECT,
            fullscreen=fullscreen,
            state=GameState.initializing,
        )
        game.init()
        return game

    def set_state(self, new_state):
        """Change the game state.

        Args:
            new_state: A 'GameState' value.
        """
        self.state = new_state

    def assert_state_is(self, *expected_states: GameState):
        if self.state not in expected_states:
            raise StateError(
                f"Expected the state to be one of {expected_states} not {self.state}"
            )

    def init(self):
        self.assert_state_is(GameState.initializing)
        pg.init()

        pg.mixer.pre_init(
            frequency=44100,
            size=32,
            channels=2,
            buffer=512,
        )
        pg.font.init()

        self.display = Display(self.screen_rect.size, fullscreen=self.fullscreen)

        self.screen = self.display.game_surface

        # imported here due to loading needing the display to exist.
        from scp.asset_loader import (
            load_all_animations,
            load_all_images,
            load_all_sounds,
        )

        load_all_images()
        load_all_sounds()
        load_all_animations()

        self.walls = create_walls() + create_props() + create_environment_prop_rects()
        self.level_surface = render_level(
            WORLD_RECT.size,
            self.walls,
        )

        self.set_state(GameState.initialized)
        self.game_menu = GameMenu(game=self)
        self.game_pause = GamePause(game=self)
        self.game_ending = GameEnding(game=self)
        self.game_intro = GameIntro(game=self)
        self.new_game()

    def new_game(self):
        """Set up a fresh run: player, monsters, doors and keycards."""
        from scp.asset_loader import PLAYER_WALKING

        layers = pg.sprite.LayeredUpdates()
        bullets = pg.sprite.Group()
        solid_rects = list(self.walls)  # copy, since doors add to it
        enemies = pg.sprite.Group()
        factory = SpriteFactory(
            layers=layers,
            bullets=bullets,
            solid_rects=solid_rects,
            bounds=WORLD_RECT,
            enemies=enemies,
        )
        camera = Camera(self.screen_rect.size, WORLD_RECT.size)

        player = Player.create_from_surface(
            surface=PLAYER_WALKING[0],
            groups=[layers],
            position=(1500, 1500),
            solid_rects=solid_rects,
            factory=factory,
            animations={
                AnimationState.idle: [PLAYER_WALKING[0]],
                AnimationState.walking: PLAYER_WALKING,
            },
            animation_speed=8,
        )

        monster_spawns = get_flash_monster_spawns(
            count=10,
            room_chance=0.20,
        )

        for position in monster_spawns:
            factory.create_flash_monster(position, player)

        lurkers = pg.sprite.Group()
        for position in get_lurker_spawns(5, monster_spawns, player.hitbox.center):
            factory.create_lurking_monster(position, player, lurkers)

        interactables = pg.sprite.Group()
        for area in create_doors():
            Door.create(area, [layers, interactables], solid_rects)

        LockedDoor.create(
            MAIN_ENTRANCE,
            [layers, interactables],
            solid_rects,
            required_cards={CardId.guard, CardId.records},
            locked_message="The main entrance is locked.",
        )

        Keycard.create(CardId.guard, (6364, 3772), [layers, interactables])
        Keycard.create(CardId.records, (350, 700), [layers, interactables])

        Note.create(
            "Emergency log",
            [
                "DO NOT use any form of light source",
                "They will hunt you",
                "I don't know where any other member is,",
                "but i am not staying here",
                "",
                "— Operator Thillainathan",
            ],
            (900, 800),
            [layers, interactables],
        )

        Note.create(
            "Torn Page",
            [
                "this place is getting weirder every day",
                "",
                "I keep seeing things, but the doctor says its just a side effect of chemo",
            ],
            (1600, 2100),
            [layers, interactables],
        )

        Note.create(
            "11/12/2026",
            [
                "I am gonna try getting to the main entrance",
                "The monsters seem to only move if you use your flashlight",
                "Lord have mercy",
                "",
                "— Operator Aasgaard",
            ],
            (4800, 3400),
            [layers, interactables],
        )

        Note.create(
            "Patient Journal - Room 04",
            [
                "14 October",
                "",
                "The doctor says the headaches",
                "are probably caused by stress.",
                "I have been sleeping poorly.",
                "There is a constant noise in",
                "the ventilation above my bed.",
                "",
            ],
            (450, 850),
            [layers, interactables],
        )

        Note.create(
            "Personal Note - Dr. Williams",
            [
                "The staff are exhausted, and",
                "management refuses to hire more.",
                "I am not sure if the government even cares about this hospital anymore",
                "",
                "Three patients have described",
                "the same dream this week.",
                "Probably a coincidence.",
                "",
                "I should get some sleep.",
                "I don't get paid enough for this anyway",
            ],
            (500, 1880),
            [layers, interactables],
        )

        Note.create(
            "Field Report - Day 1",
            [
                "Site assessment: Incomplete.",
                "",
                "The hospital appears abandoned.",
                "Humans have not been here for a long time,",
                "but several rooms show signs of",
                "recent occupancy.",
                "",
                "We will try turning on the main power",
                "",
                "— MTF Xi-13 unit 2",
            ],
            (400, 350),
            [layers, interactables],
        )

        Note.create(
            "Final Log - Operative Thillainathan",
            [
                "It's inside me now.",
                "My skin burns.",
                "",
                "I tried opening the main entrance, its locked.",
                "Im fucked.",
                "",
                "God help me.",
                "I hear the screams of children",
            ],
            (6200, 2000),
            [layers, interactables],
        )

        self.game_playing = GamePlaying(
            game=self,
            layers=layers,
            player=player,
            camera=camera,
            darkness=Darkness(self.screen_rect.size, create_lights()),
            interactables=interactables,
            lurkers=lurkers,
            soundscape=Soundscape(player, lurkers),
        )

    def start_game(self):
        self.assert_state_is(GameState.initialized)
        self.set_state(GameState.main_menu)
        self.loop()

    def loop(self):
        while self.state != GameState.quitting:
            if self.state == GameState.main_menu:
                self.game_menu.loop()
            elif self.state == GameState.intro:
                self.game_intro.loop()
            elif self.state == GameState.game_playing:
                self.game_playing.loop()
            elif self.state == GameState.paused:
                self.game_pause.loop()
            elif self.state == GameState.game_ending:
                self.game_ending.loop()
        self.quit()

    def quit(self):
        pg.quit()
