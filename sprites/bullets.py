"""
Bullet sprites with object pooling
"""
import pygame
import settings
from utils.sprite_factory import sprite_factory


class Bullet(pygame.sprite.Sprite):
    """A single bullet"""

    def __init__(self, bullet_type="player"):
        """
        Initialize bullet

        Args:
            bullet_type: "player" or "enemy"
        """
        super().__init__()

        self.bullet_type = bullet_type
        self.active = False
        self.x = 0
        self.y = 0
        self.velocity_x = 0
        self.velocity_y = 0

        # Sprite
        self.image = sprite_factory.get_bullet_sprite(bullet_type)
        self.rect = self.image.get_rect()

    def activate(self, x, y, velocity_x=0, velocity_y=0):
        """
        Activate and fire the bullet

        Args:
            x: Starting X position
            y: Starting Y position
            velocity_x: X velocity (default 0)
            velocity_y: Y velocity (negative for upward)
        """
        self.active = True
        self.x = float(x)
        self.y = float(y)
        self.velocity_x = float(velocity_x)
        self.velocity_y = float(velocity_y)
        self.rect.center = (int(self.x), int(self.y))

    def deactivate(self):
        """Deactivate the bullet (return to pool)"""
        self.active = False

    def update(self, delta_time):
        """
        Update bullet position

        Args:
            delta_time: Time since last frame in seconds
        """
        if not self.active:
            return

        # Move bullet
        self.x += self.velocity_x * delta_time
        self.y += self.velocity_y * delta_time

        # Update rect
        self.rect.center = (int(self.x), int(self.y))

        # Deactivate if off screen
        if (self.y < -10 or self.y > settings.SCREEN_HEIGHT + 10 or
            self.x < -10 or self.x > settings.SCREEN_WIDTH + 10):
            self.deactivate()

    def draw(self, screen):
        """
        Draw the bullet

        Args:
            screen: Pygame surface to draw on
        """
        if self.active:
            screen.blit(self.image, self.rect)


class BulletPool:
    """Object pool for bullets"""

    def __init__(self, bullet_type, pool_size):
        """
        Initialize bullet pool

        Args:
            bullet_type: "player" or "enemy"
            pool_size: Number of bullets in pool
        """
        self.bullet_type = bullet_type
        self.bullets = [Bullet(bullet_type) for _ in range(pool_size)]

    def acquire(self, x, y, velocity_x=0, velocity_y=0):
        """
        Get an inactive bullet from the pool

        Args:
            x: Starting X position
            y: Starting Y position
            velocity_x: X velocity
            velocity_y: Y velocity

        Returns:
            Bullet instance or None if pool exhausted
        """
        for bullet in self.bullets:
            if not bullet.active:
                bullet.activate(x, y, velocity_x, velocity_y)
                return bullet
        return None

    def get_active_bullets(self):
        """
        Get list of active bullets

        Returns:
            List of active Bullet instances
        """
        return [b for b in self.bullets if b.active]

    def update(self, delta_time):
        """Update all bullets"""
        for bullet in self.bullets:
            if bullet.active:
                bullet.update(delta_time)

    def draw(self, screen):
        """Draw all active bullets"""
        for bullet in self.bullets:
            if bullet.active:
                bullet.draw(screen)


class BulletManager:
    """Manages both player and enemy bullet pools"""

    def __init__(self):
        """Initialize bullet manager with pools"""
        self.player_pool = BulletPool("player", settings.BULLET_POOL_SIZE)
        self.enemy_pool = BulletPool("enemy", settings.BULLET_POOL_SIZE)

        self.player_bullet = None  # Track the one player bullet

    def can_fire_player_bullet(self):
        """
        Check if player can fire (only 1 bullet allowed)

        Returns:
            True if player can fire
        """
        return self.player_bullet is None or not self.player_bullet.active

    def add_player_bullet(self, pos):
        """
        Fire a player bullet

        Args:
            pos: Tuple of (x, y) starting position

        Returns:
            Bullet instance or None if couldn't fire
        """
        if self.can_fire_player_bullet():
            self.player_bullet = self.player_pool.acquire(
                pos[0], pos[1],
                velocity_x=0,
                velocity_y=-settings.PLAYER_BULLET_SPEED
            )
            return self.player_bullet
        return None

    def can_fire_enemy_bullet(self):
        """
        Check if enemies can fire (max 4 bullets)

        Returns:
            True if enemies can fire
        """
        active_count = len(self.enemy_pool.get_active_bullets())
        return active_count < settings.MAX_ENEMY_BULLETS

    def add_enemy_bullet(self, x, y, velocity_x, velocity_y):
        """
        Fire an enemy bullet

        Args:
            x: Starting X position
            y: Starting Y position
            velocity_x: X velocity
            velocity_y: Y velocity

        Returns:
            Bullet instance or None if couldn't fire
        """
        if self.can_fire_enemy_bullet():
            return self.enemy_pool.acquire(x, y, velocity_x, velocity_y)
        return None

    def get_player_bullets(self):
        """Get list of active player bullets"""
        bullets = self.player_pool.get_active_bullets()
        # Update player_bullet reference
        if self.player_bullet and not self.player_bullet.active:
            self.player_bullet = None
        return bullets

    def get_enemy_bullets(self):
        """Get list of active enemy bullets"""
        return self.enemy_pool.get_active_bullets()

    def update(self, delta_time):
        """Update all bullets"""
        self.player_pool.update(delta_time)
        self.enemy_pool.update(delta_time)

    def draw(self, screen):
        """Draw all bullets"""
        self.player_pool.draw(screen)
        self.enemy_pool.draw(screen)

    def clear_all(self):
        """Deactivate all bullets"""
        for bullet in self.player_pool.bullets:
            bullet.deactivate()
        for bullet in self.enemy_pool.bullets:
            bullet.deactivate()
        self.player_bullet = None
