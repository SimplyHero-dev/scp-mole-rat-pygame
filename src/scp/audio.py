"""Ambient sound, the lurkers' noise and the jumpscare sound."""

import pygame as pg

from scp.asset_loader import SOUNDS

AMBIENT_CHANNEL = 0
LURKER_CHANNELS = range(1, 8)  # one channel per lurker, so at most 7 are heard
LURKER_SOUNDS = ["lurker_1"]  # names from SOUND_FILES
AMBIENT_VOLUME = 0.2
LURKER_VOLUME = 1.0
PAN_STRENGTH = 0.7  # how much quieter the far ear gets, from 0 to 1
JUMPSCARE_VOLUME = 0.4


class Soundscape:
    """The ambient sound and the noise the lurkers make.

    Each lurker loops its own sound on its own channel. Every frame 'update'
    sets the volume from the distance to the player, and moves the sound toward
    the side the lurker is on.

    Attributes:
        player: The 'Player' who is listening.
        lurkers: Group of 'LurkingMonster' sprites that make noise.
        enabled: False if no sounds were loaded, for example with no audio device.
        muted: True after 'jumpscare' or 'stop'. 'update' then does nothing.
        started: Whether the loops have been started.
        lurker_channels: Maps each lurker to the number of its channel.
    """

    def __init__(self, player, lurkers):
        """Initialize the soundscape.

        Args:
            player: The 'Player' who is listening.
            lurkers: Group of 'LurkingMonster' sprites that make noise.
        """
        self.player = player
        self.lurkers = lurkers
        self.enabled = bool(SOUNDS) and pg.mixer.get_init() is not None
        self.muted = False
        self.started = False
        self.lurker_channels = {}

    def start(self) -> None:
        """Start the loops, or carry on after a pause."""
        if not self.enabled or self.muted:
            return
        pg.mixer.unpause()
        if self.started:
            return
        self.started = True

        ambient = pg.mixer.Channel(AMBIENT_CHANNEL)
        SOUNDS["ambient"].set_volume(AMBIENT_VOLUME)  # after play, which resets volume
        ambient.play(SOUNDS["ambient"], loops=-1, fade_ms=3000)

    def update(self) -> None:
        """Set the sound of the lurkers that can be heard. Call once per frame.

        There are fewer channels than lurkers, so only the nearest lurkers get one.
        The volume depends on the distance, and the sound moves toward the side
        the lurker is on.
        """
        if not self.enabled or self.muted:
            return
        listener = pg.Vector2(self.player.hitbox.center)

        # There are fewer channels than lurkers, so only the nearest are heard.
        audible = [m for m in self.lurkers if m.loudness(listener) > 0]
        audible.sort(key=lambda m: listener.distance_to(m.rect.center))
        audible = audible[: len(LURKER_CHANNELS)]

        # Free the channels of lurkers that died or are now out of earshot.
        for lurker in list(self.lurker_channels):
            if lurker not in audible:
                pg.mixer.Channel(self.lurker_channels.pop(lurker)).stop()
        free = [n for n in LURKER_CHANNELS if n not in self.lurker_channels.values()]

        for lurker in audible:
            if lurker not in self.lurker_channels:
                number = free.pop()
                sound = SOUNDS[LURKER_SOUNDS[number % len(LURKER_SOUNDS)]]
                pg.mixer.Channel(number).play(sound, loops=-1)
                self.lurker_channels[lurker] = number
            channel = pg.mixer.Channel(self.lurker_channels[lurker])
            volume = lurker.loudness(listener) ** 1.5 * LURKER_VOLUME
            offset = pg.Vector2(lurker.rect.center) - listener
            pan = offset.x / offset.length() if offset.length() else 0  # -1 is left
            left = volume * (1 - max(0, pan) * PAN_STRENGTH)
            right = volume * (1 - max(0, -pan) * PAN_STRENGTH)
            channel.set_volume(left, right)

    def jumpscare(self) -> None:
        """Stop all other sound and play the jumpscare sound."""
        if not self.enabled:
            return
        self.muted = True
        pg.mixer.stop()
        SOUNDS["jumpscare"].set_volume(JUMPSCARE_VOLUME)
        SOUNDS["jumpscare"].play()

    def pause(self) -> None:
        """Pause all sound. 'start' carries on again."""
        if self.enabled:
            pg.mixer.pause()

    def stop(self) -> None:
        """Fade out all sound. It cannot be started again."""
        if self.enabled:
            self.muted = True
            pg.mixer.fadeout(400)
