"""
Explosion animation sprites with object pooling
"""
import pygame
import settings
from utils.sprite_factory import sprite_factory


class Explosion(pygame.sprite.Sprite):
    """A single explosion animation"""

    def __init__(self):
        """Initialize explosion"""
        super().__init__()

        self.active = False
        self.x = 0
        self.y = 0
        self.current_frame = 0
        self.frame_timer = 0

        # Sprite
        self.image = sprite_factory.get_explosion_sprite(0)
        self.rect = self.image.get_rect()

    def activate(self, x, y):
        """
        Activate explosion at position

        Args:
            x: X position
            y: Y position
        """
        self.active = True
        self.x = float(x)
        self.y = float(y)
        self.current_frame = 0
        self.frame_timer = 0

        # Update sprite and rect
        self.image = sprite_factory.get_explosion_sprite(0)
        self.rect.center = (int(self.x), int(self.y))

    def deactivate(self):
        """Deactivate explosion (return to pool)"""
        self.active = False

    def update(self, delta_time):
        """
        Update explosion animation

        Args:
            delta_time: Time since last frame in seconds
        """
        if not self.active:
            return

        # Update frame timer
        self.frame_timer += delta_time

        # Check if time to advance frame
        if self.frame_timer >= settings.EXPLOSION_FRAME_DURATION:
            self.frame_timer = 0
            self.current_frame += 1

            # Check if animation complete
            if self.current_frame >= settings.EXPLOSION_FRAMES:
                self.deactivate()
                return

            # Update sprite to next frame
            self.image = sprite_factory.get_explosion_sprite(self.current_frame)
            self.rect.center = (int(self.x), int(self.y))

    def draw(self, screen):
        """
        Draw the explosion

        Args:
            screen: Pygame surface to draw on
        """
        if self.active:
            screen.blit(self.image, self.rect)


class ExplosionPool:
    """Object pool for explosions"""

    def __init__(self, pool_size=None):
        """
        Initialize explosion pool

        Args:
            pool_size: Number of explosions in pool
        """
        pool_size = pool_size or settings.EXPLOSION_POOL_SIZE
        self.explosions = [Explosion() for _ in range(pool_size)]

    def spawn(self, x, y):
        """
        Spawn an explosion at position

        Args:
            x: X position
            y: Y position

        Returns:
            Explosion instance or None if pool exhausted
        """
        for explosion in self.explosions:
            if not explosion.active:
                explosion.activate(x, y)
                return explosion
        return None

    def update(self, delta_time):
        """Update all active explosions"""
        for explosion in self.explosions:
            if explosion.active:
                explosion.update(delta_time)

    def draw(self, screen):
        """Draw all active explosions"""
        for explosion in self.explosions:
            if explosion.active:
                explosion.draw(screen)

    def clear_all(self):
        """Deactivate all explosions"""
        for explosion in self.explosions:
            explosion.deactivate()
