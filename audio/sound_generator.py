"""
Procedural sound generation
Generates all game sounds using waveform synthesis
"""
import pygame
import settings

# Try to import numpy for sound generation
try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False


class SoundGenerator:
    """Generates and manages game sounds"""

    def __init__(self):
        """Initialize sound generator"""
        self.enabled = settings.ENABLE_SOUND and NUMPY_AVAILABLE
        self.sounds = {}

        if self.enabled:
            try:
                pygame.mixer.init(frequency=settings.SAMPLE_RATE, size=-16, channels=1)
                self._generate_sounds()
            except:
                self.enabled = False

    def _generate_sounds(self):
        """Generate all game sounds procedurally"""
        if not self.enabled:
            return

        try:
            self.sounds["player_shoot"] = self._create_shoot_sound()
            self.sounds["enemy_shoot"] = self._create_enemy_shoot_sound()
            self.sounds["explosion"] = self._create_explosion_sound()
            self.sounds["enemy_dive"] = self._create_dive_sound()
            self.sounds["player_death"] = self._create_player_death_sound()
        except Exception as e:
            # If sound generation fails, disable sounds
            self.enabled = False
            self.sounds = {}

    def _create_shoot_sound(self, duration=0.1):
        """
        Create player shooting sound (high-pitched laser)

        Args:
            duration: Sound duration in seconds

        Returns:
            Pygame Sound object
        """
        samples = int(settings.SAMPLE_RATE * duration)
        t = np.linspace(0, duration, samples)

        # Descending frequency sweep (laser effect)
        freq_start = 800
        freq_end = 400
        frequency = np.linspace(freq_start, freq_end, samples)

        # Generate wave with exponential decay
        wave = np.sin(2 * np.pi * frequency * t)
        envelope = np.exp(-t * 15)
        wave = wave * envelope * 0.3

        # Convert to 16-bit integer
        wave = np.int16(wave * 32767)
        sound = pygame.sndarray.make_sound(wave)
        sound.set_volume(settings.SOUND_VOLUME)
        return sound

    def _create_enemy_shoot_sound(self, duration=0.12):
        """
        Create enemy shooting sound (lower pitched)

        Args:
            duration: Sound duration in seconds

        Returns:
            Pygame Sound object
        """
        samples = int(settings.SAMPLE_RATE * duration)
        t = np.linspace(0, duration, samples)

        # Lower frequency sweep
        freq_start = 600
        freq_end = 300
        frequency = np.linspace(freq_start, freq_end, samples)

        # Generate wave
        wave = np.sin(2 * np.pi * frequency * t)
        envelope = np.exp(-t * 12)
        wave = wave * envelope * 0.25

        wave = np.int16(wave * 32767)
        sound = pygame.sndarray.make_sound(wave)
        sound.set_volume(settings.SOUND_VOLUME * 0.8)
        return sound

    def _create_explosion_sound(self, duration=0.3):
        """
        Create explosion sound (noise burst)

        Args:
            duration: Sound duration in seconds

        Returns:
            Pygame Sound object
        """
        samples = int(settings.SAMPLE_RATE * duration)
        t = np.linspace(0, duration, samples)

        # White noise
        noise = np.random.uniform(-1, 1, samples)

        # Simple low-pass filter (moving average)
        window_size = 20
        noise_filtered = np.convolve(noise, np.ones(window_size)/window_size, mode='same')

        # Exponential decay envelope
        envelope = np.exp(-t * 8)
        wave = noise_filtered * envelope * 0.4

        wave = np.int16(wave * 32767)
        sound = pygame.sndarray.make_sound(wave)
        sound.set_volume(settings.SOUND_VOLUME)
        return sound

    def _create_dive_sound(self, duration=0.5):
        """
        Create enemy dive sound (doppler-like descending tone)

        Args:
            duration: Sound duration in seconds

        Returns:
            Pygame Sound object
        """
        samples = int(settings.SAMPLE_RATE * duration)
        t = np.linspace(0, duration, samples)

        # Exponential frequency drop (doppler effect)
        freq = 600 * np.exp(-t * 3) + 100
        wave = np.sin(2 * np.pi * freq * t)

        # Envelope
        envelope = 1 - t / duration
        wave = wave * envelope * 0.25

        wave = np.int16(wave * 32767)
        sound = pygame.sndarray.make_sound(wave)
        sound.set_volume(settings.SOUND_VOLUME * 0.6)
        return sound

    def _create_player_death_sound(self, duration=0.4):
        """
        Create player death sound (longer explosion)

        Args:
            duration: Sound duration in seconds

        Returns:
            Pygame Sound object
        """
        samples = int(settings.SAMPLE_RATE * duration)
        t = np.linspace(0, duration, samples)

        # Combination of noise and descending tone
        noise = np.random.uniform(-1, 1, samples)

        # Descending tone
        freq = 400 * np.exp(-t * 4) + 50
        tone = np.sin(2 * np.pi * freq * t)

        # Mix noise and tone
        wave = 0.7 * noise + 0.3 * tone

        # Envelope
        envelope = np.exp(-t * 6)
        wave = wave * envelope * 0.5

        wave = np.int16(wave * 32767)
        sound = pygame.sndarray.make_sound(wave)
        sound.set_volume(settings.SOUND_VOLUME)
        return sound

    def play(self, sound_name):
        """
        Play a sound

        Args:
            sound_name: Name of sound to play
        """
        if not self.enabled:
            return

        if sound_name in self.sounds:
            try:
                self.sounds[sound_name].play()
            except:
                pass

    def stop_all(self):
        """Stop all sounds"""
        if self.enabled:
            pygame.mixer.stop()


# Global sound generator instance
sound_generator = SoundGenerator()
