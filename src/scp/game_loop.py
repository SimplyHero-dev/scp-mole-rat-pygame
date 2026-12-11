import random
from dataclasses import dataclass
from typing import TYPE_CHECKING

import pygame as pg

from scp.asset_loader import IMAGE_SPRITES
from scp.audio import Soundscape
from scp.camera import Camera
from scp.level import ROOMS
from scp.lighting import Darkness
from scp.player import Player
from scp.state import GameState

if TYPE_CHECKING:
    from scp.game import ScpGame

DESIRED_FPS = 60

INTERACT_KEY = pg.K_e
REACH = 148
SCARE_FRAMES = 60

MENU_ITEMS = ["Start", "Fullscreen", "Quit"]
PAUSE_ITEMS = ["Resume", "Fullscreen", "Return to menu", "Quit game"]
TEXT_COLOUR = (110, 110, 110)
SELECTED_COLOUR = (230, 230, 230)


def create_surface(size, flags=pg.SRCALPHA):
    """Create a blank surface.

    Args:
        size: (width, height) of the surface in pixels
        flags: Pygame surface flags. The default gives the surface a
            per-pixel alpha channel so it can be drawn with transparency.

    Returns:
        A new, fully transparent 'pg.Surface'.
    """
    return pg.Surface(size, flags=flags)


@dataclass
class GameLoop:
    """Base class for a screen's event handling and main loop.

    Attributes:
        game: Game object that provides the screen, the display wrapper, and the shared game state.
    """

    game: "ScpGame"

    def handle_events(self):
        """Process all pending pygame events.

        Handles all the shared quit and fullscreen keys, then passes every event
        to 'handle_event' so subclasses can react to it as well.
        """
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.set_state(GameState.quitting)

            elif event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    self.on_escape()
                elif event.key == pg.K_f:
                    self.game.display.toggle_fullscreen()

            self.handle_event(event)

    def on_escape(self):
        """React to the Escape key. Quits by default; screens override this."""
        self.set_state(GameState.quitting)

    def loop(self):
        while self.state != GameState.quitting:
            self.handle_events()

    def handle_event(self, event):
        """Handle a single event. Override in subclasses.

        Args:
            event: The pygame event to handle
        """

    def set_state(self, new_state):
        self.game.set_state(new_state)

    @property
    def screen(self):
        return self.game.screen

    @property
    def state(self):
        """The current 'GameState'."""
        return self.game.state


class GameMenu(GameLoop):
    """The main menu screen."""

    def loop(self):
        """Run the menu until the state is no longer 'GameState.main_menu'."""
        clock = pg.time.Clock()
        backdrop = IMAGE_SPRITES[(False, False, "backdrop")]
        background = create_surface(self.game.screen_rect.size)
        background.blit(
            pg.transform.scale(backdrop, self.game.screen_rect.size), (0, 0)
        )
        title_font = pg.font.Font(None, 120)
        item_font = pg.font.Font(None, 64)
        self.selected = 0

        while self.state == GameState.main_menu:
            self.handle_events()
            if self.state != GameState.main_menu:
                break
            self.screen.blit(background, (0, 0))
            self._draw(title_font, item_font)
            self.game.display.present()
            pg.display.set_caption(f"FPS {round(clock.get_fps())}")
            clock.tick(DESIRED_FPS)

    def _draw(self, title_font, item_font):
        centre_x = self.screen.get_width() // 2

        title = title_font.render("SCP: MOLE RAT", True, SELECTED_COLOUR)
        self.screen.blit(title, title.get_rect(center=(centre_x, 250)))

        for i, label in enumerate(MENU_ITEMS):
            selected = i == self.selected
            colour = SELECTED_COLOUR if selected else TEXT_COLOUR
            text = item_font.render(label, True, colour)
            rect = text.get_rect(center=(centre_x, 450 + i * 80))
            self.screen.blit(text, rect)
            if selected:
                marker = pg.Rect(0, 0, 12, 12)
                marker.midright = (rect.left - 20, rect.centery)
                pg.draw.rect(self.screen, colour, marker)

    def handle_event(self, event):
        """Move the selection or activate the highlighted item.

        Args:
            event: The pygame event to handle.
        """
        if event.type != pg.KEYDOWN:
            return
        if event.key in (pg.K_UP, pg.K_w):
            self.selected = (self.selected - 1) % len(MENU_ITEMS)
        elif event.key in (pg.K_DOWN, pg.K_s):
            self.selected = (self.selected + 1) % len(MENU_ITEMS)
        elif event.key in (pg.K_RETURN, pg.K_SPACE):
            self._activate(MENU_ITEMS[self.selected])

    def _activate(self, item):
        """Do what the chosen menu item says."""
        if item == "Start":
            self._fade_out()
            self.game.game_playing.fade_alpha = 255
            if not self.game.intro_seen:
                self.game.intro_seen = True
                self.set_state(GameState.intro)
            else:
                self.set_state(GameState.game_playing)
        elif item == "Fullscreen":
            self.game.display.toggle_fullscreen()
        elif item == "Quit":
            self.set_state(GameState.quitting)

    def _fade_out(self, frames=30):
        """Fade the current screen to black."""
        clock = pg.time.Clock()
        snapshot = self.screen.copy()
        black = pg.Surface(self.screen.get_size())

        for i in range(1, frames + 1):
            pg.event.pump()  # keeps the window responsive
            black.set_alpha(255 * i // frames)
            self.screen.blit(snapshot, (0, 0))
            self.screen.blit(black, (0, 0))
            self.game.display.present()
            clock.tick(DESIRED_FPS)


class GameIntro(GameLoop):
    """One-time briefing shown when the game is first launched."""

    def loop(self):
        clock = pg.time.Clock()
        title_font = pg.font.Font(None, 64)
        body_font = pg.font.Font(None, 36)
        hint_font = pg.font.Font(None, 28)

        # Placeholder text – replace with your real briefing later
        lines = [
            "MTF BRIEFING - OPERATION MOLE RAT",
            "",
            "You have been deployed to investigate",
            "anomalous activity at a remote site.",
            "",
            "Your team has gone silent.",
            "Locate the remaining operatives",
            "and determine the nature of the threat.",
            "",
            "Secure. Contain. Protect.",
        ]

        while self.state == GameState.intro:
            self.handle_events()
            if self.state != GameState.intro:
                break

            self.screen.fill((10, 12, 14))

            # Title
            title = title_font.render("SCP: MOLE RAT", True, SELECTED_COLOUR)
            self.screen.blit(
                title,
                title.get_rect(center=(self.screen.get_width() // 2, 120)),
            )

            # Body text
            y = 220
            for line in lines:
                text = body_font.render(line, True, TEXT_COLOUR)
                self.screen.blit(
                    text,
                    text.get_rect(center=(self.screen.get_width() // 2, y)),
                )
                y += 42

            # Continue hint
            hint = hint_font.render(
                "Press Enter or Space to continue", True, (140, 140, 140)
            )
            self.screen.blit(
                hint,
                hint.get_rect(
                    center=(self.screen.get_width() // 2, self.screen.get_height() - 80)
                ),
            )

            self.game.display.present()
            clock.tick(DESIRED_FPS)

    def on_escape(self):
        self.set_state(GameState.game_playing)

    def handle_event(self, event):
        if event.type == pg.KEYDOWN and event.key in (
            pg.K_RETURN,
            pg.K_SPACE,
            pg.K_ESCAPE,
        ):
            self._fade_out()
            self.set_state(GameState.game_playing)

    def _fade_out(self, frames=30):
        """Fade the current screen to black."""
        clock = pg.time.Clock()
        snapshot = self.screen.copy()
        black = pg.Surface(self.screen.get_size())

        for i in range(1, frames + 1):
            pg.event.pump()  # keeps the window responsive
            black.set_alpha(255 * i // frames)
            self.screen.blit(snapshot, (0, 0))
            self.screen.blit(black, (0, 0))
            self.game.display.present()
            clock.tick(DESIRED_FPS)


class GamePause(GameLoop):
    """The pause menu, drawn over a dimmed copy of the last game frame."""

    def loop(self):
        """Run the pause menu until the state is no longer 'GameState.paused'."""
        clock = pg.time.Clock()
        frozen = self.screen.copy()  # the last game frame, still on the screen
        dim = create_surface(frozen.get_size())
        dim.fill((0, 0, 0, 170))
        title_font = pg.font.Font(None, 100)
        item_font = pg.font.Font(None, 56)
        self.selected = 0

        while self.state == GameState.paused:
            self.handle_events()
            self.screen.blit(frozen, (0, 0))
            self.screen.blit(dim, (0, 0))
            self._draw(title_font, item_font)
            self.game.display.present()
            clock.tick(DESIRED_FPS)

    def _draw(self, title_font, item_font):
        centre_x = self.screen.get_width() // 2
        title = title_font.render("PAUSED", True, SELECTED_COLOUR)
        self.screen.blit(title, title.get_rect(center=(centre_x, 300)))
        for i, label in enumerate(PAUSE_ITEMS):
            colour = SELECTED_COLOUR if i == self.selected else TEXT_COLOUR
            text = item_font.render(label, True, colour)
            self.screen.blit(text, text.get_rect(center=(centre_x, 450 + i * 70)))

    def on_escape(self):
        self.set_state(GameState.game_playing)

    def handle_event(self, event):
        if event.type != pg.KEYDOWN:
            return
        if event.key in (pg.K_UP, pg.K_w):
            self.selected = (self.selected - 1) % len(PAUSE_ITEMS)
        elif event.key in (pg.K_DOWN, pg.K_s):
            self.selected = (self.selected + 1) % len(PAUSE_ITEMS)
        elif event.key in (pg.K_RETURN, pg.K_SPACE):
            item = PAUSE_ITEMS[self.selected]
            if item == "Resume":
                self.set_state(GameState.game_playing)
            elif item == "Fullscreen":
                self.game.display.toggle_fullscreen()
            elif item == "Return to menu":
                self.set_state(GameState.main_menu)
            elif item == "Quit game":
                self.set_state(GameState.quitting)


@dataclass
class GamePlaying(GameLoop):
    """The gameplay screen."""

    layers: pg.sprite.LayeredUpdates
    player: "Player"
    camera: "Camera"
    darkness: Darkness
    interactables: pg.sprite.Group
    lurkers: pg.sprite.Group
    soundscape: Soundscape
    darkness_enabled: bool = True
    message: str = ""
    message_timer: int = 0
    scare_timer: int = 0
    fade_alpha: int = 0
    show_lurkers: bool = False
    note_title: str = ""
    note_body: list | None = None

    @property
    def mouse_position(self):
        return pg.mouse.get_pos()

    def loop(self):
        clock = pg.time.Clock()
        font = pg.font.Font(None, 28)
        self.soundscape.start()

        while self.state == GameState.game_playing:
            self.handle_events()

            if self.scare_timer > 0:  # the game is frozen during a jumpscare
                self.scare_timer -= 1
                self._draw_jumpscare()
                self.game.display.present()
                clock.tick(DESIRED_FPS)
                if self.scare_timer == 0:
                    self._die()
                continue

            health = self.player.health
            self.layers.update()
            if self.player.health <= 0:
                self._die()
                continue
            # Left the facility through the main entrance
            from scp.level import MAIN_ENTRANCE

            if self.player.hitbox.left > MAIN_ENTRANCE.right:
                self.set_state(GameState.game_ending)
                continue
            if self.player.health < health:
                self.show_message(
                    f"Something hit you! Health: {self.player.health}", 90
                )
            self.camera.follow(self.player.hitbox.center)
            self._check_lurkers()
            self.soundscape.update()

            active = {
                name
                for name, rect in ROOMS.items()
                if self.player.hitbox.colliderect(rect.inflate(48, 48))
            }

            self.screen.fill((0, 0, 0))
            self.screen.blit(
                self.game.level_surface,
                (-round(self.camera.offset.x), -round(self.camera.offset.y)),
            )
            for sprite in self.layers.sprites():
                self.screen.blit(sprite.image, self.camera.apply(sprite.rect))

            if self.darkness_enabled:
                self.darkness.render(self.screen, self.player, self.camera)

            for name, rect in ROOMS.items():
                if name not in active:
                    pg.draw.rect(self.screen, (0, 0, 0), self.camera.apply(rect))
            self._draw_noise(font)
            if self.message_timer > 0:
                self.message_timer -= 1
                text = font.render(self.message, True, (230, 230, 230))
                self.screen.blit(text, (20, self.screen.get_height() - 40))
            if self.note_body is not None:
                self._draw_note()
            self.game.display.present()
            if self.fade_alpha > 0:
                black = pg.Surface(self.screen.get_size())
                black.set_alpha(self.fade_alpha)
                self.screen.blit(black, (0, 0))
                self.fade_alpha = max(0, self.fade_alpha - 8)
            pg.display.set_caption(f"FPS {round(clock.get_fps())}")
            clock.tick(DESIRED_FPS)

        if self.state == GameState.paused:
            self.soundscape.pause()
        else:
            self.soundscape.stop()

    def _check_lurkers(self):
        """Kill the player with a jumpscare if they walk into a lurker."""
        for lurker in self.lurkers:
            if lurker.hitbox.colliderect(self.player.hitbox):
                self.player.health = 0  # dies when the jumpscare ends
                self.soundscape.jumpscare()
                self.scare_timer = SCARE_FRAMES
                return

    def _die(self):
        """Throw away this run and go back to the main menu."""
        self.soundscape.stop()
        self._death_screen()
        self.game.new_game()
        self.set_state(GameState.main_menu)

    def _draw_noise(self, font):
        """Placeholder for sound: text that gets brighter the closer you are."""
        loudness = max(
            (m.loudness(self.player.hitbox.center) for m in self.lurkers),
            default=0,
        )
        if loudness > 0:
            text = font.render("*you hear something*", True, (230, 230, 230))
            text.set_alpha(int(60 + 195 * loudness))
            self.screen.blit(text, (20, 20))

    def _draw_note(self):
        """Full-screen paper overlay for a document."""
        width, height = self.screen.get_size()
        overlay = pg.Surface((width, height), pg.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        paper_w, paper_h = 700, 480
        paper = pg.Surface((paper_w, paper_h))
        paper.fill((230, 220, 190))
        pg.draw.rect(paper, (60, 50, 30), paper.get_rect(), 3)

        title_font = pg.font.Font(None, 42)
        body_font = pg.font.Font(None, 32)
        hint_font = pg.font.Font(None, 26)

        title = title_font.render(self.note_title, True, (30, 25, 15))
        paper.blit(title, title.get_rect(centerx=paper_w // 2, y=30))

        y = 100
        for line in self.note_body:
            text = body_font.render(line, True, (40, 35, 25))
            paper.blit(text, (50, y))
            y += 36

        hint = hint_font.render("Press E or Esc to close", True, (90, 80, 60))
        paper.blit(hint, hint.get_rect(centerx=paper_w // 2, bottom=paper_h - 20))

        self.screen.blit(paper, paper.get_rect(center=(width // 2, height // 2)))

    def _draw_jumpscare(self):
        """Placeholder jumpscare: a shaking face that fills the screen."""
        shake = 20 if self.scare_timer % 4 < 2 else -20
        x = self.screen.get_width() // 2 + shake
        y = self.screen.get_height() // 2
        self.screen.fill((60, 0, 0))
        pg.draw.ellipse(self.screen, (200, 195, 185), (x - 300, y - 420, 600, 840))
        for eye_x in (x - 130, x + 130):
            pg.draw.circle(self.screen, (0, 0, 0), (eye_x, y - 120), 80)
            pg.draw.circle(self.screen, (220, 30, 30), (eye_x, y - 120), 14)
        pg.draw.ellipse(self.screen, (0, 0, 0), (x - 120, y + 80, 240, 280))

    def on_escape(self):
        if self.note_body is not None:
            self.note_body = None
            return
        self.set_state(GameState.paused)

    def handle_event(self, event):
        if self.note_body is not None:
            if event.type == pg.KEYDOWN and event.key in (
                pg.K_e,
                pg.K_ESCAPE,
                pg.K_RETURN,
                pg.K_SPACE,
            ):
                self.note_body = None
            return
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_SPACE:
                self.player.shoot()

            elif event.key == pg.K_p:
                self.darkness_enabled = not self.darkness_enabled

            elif event.key == pg.K_o:  # playtesting: show invisible monsters
                self.show_lurkers = not self.show_lurkers
                for lurker in self.lurkers:
                    lurker.debug_visible = self.show_lurkers

            elif event.key == INTERACT_KEY:
                self._interact()

    def _interact(self):
        pos = self.player.hitbox.center
        nearby = [d for d in self.interactables if d.distance_to(pos) <= REACH]
        if nearby:
            target = min(nearby, key=lambda d: d.distance_to(pos))
            result = target.interact(self.player)

            if isinstance(result, tuple) and result[0] == "NOTE":
                _, title, body = result
                self.note_title = title
                self.note_body = body
            elif result:
                self.show_message(result)

    def show_message(self, text, frames=180):
        self.message = text
        self.message_timer = frames

    def _death_screen(self):
        """Heartbeat, static, then black."""
        clock = pg.time.Clock()
        width, height = self.screen.get_size()
        snapshot = self.screen.copy()

        # Static: a few frames of random grey specks, made once and reused.
        noise = []
        for _ in range(4):
            grain = pg.Surface((width // 4, height // 4), pg.SRCALPHA)
            for _ in range(2500):
                pos = (random.randrange(width // 4), random.randrange(height // 4))
                grain.set_at(pos, (200, 200, 200, random.randint(20, 90)))
            noise.append(pg.transform.scale(grain, (width, height)))

        black = pg.Surface((width, height))

        for frame in range(100):  # 3 seconds
            pg.event.pump()

            # Heartbeat: two quick thumps every 50 frames.
            beat = frame % 50
            thump = max(0, 1 - abs(beat - 4) / 4, 0.7 * (1 - abs(beat - 15) / 4))

            shake = max(0, 20 - frame) + int(6 * thump)
            offset = (random.randint(-shake, shake), random.randint(-shake, shake))

            self.screen.fill((0, 0, 0))
            self.screen.blit(snapshot, offset)

            self.screen.blit(noise[frame // 3 % 4], (0, 0))

            if frame > 35 and random.random() < 0.12:  # screen tear
                y = random.randrange(height - 12)
                strip = self.screen.subsurface((0, y, width, 12)).copy()
                self.screen.blit(strip, (random.randint(-60, 60), y))

            black.set_alpha(max(0, min(255, (frame - 70) * 9)))
            self.screen.blit(black, (0, 0))
            self.game.display.present()
            clock.tick(DESIRED_FPS)
        pg.event.clear(pg.KEYDOWN)  # so earlier key presses don't hit the menu


class GameEnding(GameLoop):
    """Simple ending screen shown after leaving through the main entrance."""

    def loop(self):
        """Show a plain ending screen until the player leaves it."""
        clock = pg.time.Clock()
        font = pg.font.Font(None, 72)
        small = pg.font.Font(None, 36)

        while self.state == GameState.game_ending:
            self.handle_events()
            if self.state != GameState.game_ending:
                break

            self.screen.fill((0, 0, 0))
            text = font.render("You escaped.", True, SELECTED_COLOUR)
            hint = small.render("Press Enter or Escape", True, TEXT_COLOUR)
            self.screen.blit(
                text,
                text.get_rect(
                    center=(
                        self.screen.get_width() // 2,
                        self.screen.get_height() // 2 - 40,
                    )
                ),
            )
            self.screen.blit(
                hint,
                hint.get_rect(
                    center=(
                        self.screen.get_width() // 2,
                        self.screen.get_height() // 2 + 40,
                    )
                ),
            )
            self.game.display.present()
            clock.tick(DESIRED_FPS)

    def on_escape(self):
        self.set_state(GameState.main_menu)

    def handle_event(self, event):
        if event.type == pg.KEYDOWN and event.key in (
            pg.K_RETURN,
            pg.K_SPACE,
            pg.K_ESCAPE,
        ):
            self.game.new_game()
            self.set_state(GameState.main_menu)
