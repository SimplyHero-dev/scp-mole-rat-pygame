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
    """The sound.

    Each lurker loops its own sound on its own channel. Every frame 'update'
    sets that channel's volume from the distance to the player and pans it
    toward the side the lurker is on.
    """

    def __init__(self, player, lurkers):
        self.player = player
        self.lurkers = lurkers
        self.enabled = bool(SOUNDS) and pg.mixer.get_init() is not None
        self.muted = False
        self.started = False
        self.lurker_channels = {}

    def start(self):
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

        for i, (lurker, number) in enumerate(zip(self.lurkers, LURKER_CHANNELS)):
            channel = pg.mixer.Channel(number)
            channel.play(SOUNDS[LURKER_SOUNDS[i % len(LURKER_SOUNDS)]], loops=-1)
            channel.set_volume(0, 0)  # silent until 'update' sets it
            self.lurker_channels[lurker] = channel

    def update(self):
        """Set each lurker's volume and panning. Call once per frame."""
        if not self.enabled or self.muted:
            return
        listener = pg.Vector2(self.player.hitbox.center)
        for lurker, channel in list(self.lurker_channels.items()):
            if not lurker.alive():
                channel.stop()
                del self.lurker_channels[lurker]
                continue
            volume = lurker.loudness(listener) ** 1.5 * LURKER_VOLUME
            offset = pg.Vector2(lurker.rect.center) - listener
            pan = offset.x / offset.length() if offset.length() else 0  # -1 is left
            left = volume * (1 - max(0, pan) * PAN_STRENGTH)
            right = volume * (1 - max(0, -pan) * PAN_STRENGTH)
            channel.set_volume(left, right)

    def jumpscare(self):
        """Cut everything and play the jumpscare."""
        if not self.enabled:
            return
        self.muted = True
        pg.mixer.stop()
        SOUNDS["jumpscare"].set_volume(JUMPSCARE_VOLUME)
        SOUNDS["jumpscare"].play()

    def pause(self):
        if self.enabled:
            pg.mixer.pause()

    def stop(self):
        """Fade everything out. The soundscape can't be restarted."""
        if self.enabled:
            self.muted = True
            pg.mixer.fadeout(400)
