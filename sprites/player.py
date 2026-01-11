"""
Player ship (Galaxip) sprite and logic
"""
import pygame
import settings
from utils.sprite_factory import sprite_factory


class Player(pygame.sprite.Sprite):
    """Player-controlled spaceship"""

    def __init__(self, x, y):
        """
        Initialize the player

        Args:
            x: Starting X position
            y: Starting Y position
        """
        super().__init__()

        self.x = float(x)
        self.y = float(y)

        # Animation
        self.wing_frame = 0
        self.wing_timer = 0

        # State
        self.alive = True
        self.invincible = False
        self.invincibility_timer = 0

        # Movement
        self.velocity_x = 0

        # Sprite
        self.image = sprite_factory.get_player_sprite(self.wing_frame)
        self.rect = self.image.get_rect()
        self.rect.center = (int(self.x), int(self.y))

    def move_left(self, delta_time):
        """
        Move player left

        Args:
            delta_time: Time since last frame in seconds
        """
        self.velocity_x = -settings.PLAYER_SPEED

    def move_right(self, delta_time):
        """
        Move player right

        Args:
            delta_time: Time since last frame in seconds
        """
        self.velocity_x = settings.PLAYER_SPEED

    def stop(self):
        """Stop horizontal movement"""
        self.velocity_x = 0

    def shoot(self):
        """
        Create a bullet from player position

        Returns:
            Tuple of (x, y) for bullet spawn position
        """
        # Bullet spawns from top center of player
        bullet_x = self.x
        bullet_y = self.y - settings.SPRITE_SIZE // 2
        return (bullet_x, bullet_y)

    def update(self, delta_time):
        """
        Update player state

        Args:
            delta_time: Time since last frame in seconds
        """
        if not self.alive:
            return

        # Apply movement
        if self.velocity_x != 0:
            self.x += self.velocity_x * delta_time

            # Clamp to screen bounds
            self.x = max(settings.PLAYER_MIN_X, min(settings.PLAYER_MAX_X, self.x))

            # Reset velocity (must press again next frame)
            self.velocity_x = 0

        # Update invincibility
        if self.invincible:
            self.invincibility_timer -= delta_time
            if self.invincibility_timer <= 0:
                self.invincible = False

        # Wing flapping animation
        self.wing_timer += delta_time
        if self.wing_timer >= settings.WING_FLAP_INTERVAL:
            self.wing_frame = 1 - self.wing_frame
            self.wing_timer = 0
            self.image = sprite_factory.get_player_sprite(self.wing_frame)

        # Update rect position
        self.rect.center = (int(self.x), int(self.y))

    def die(self):
        """Kill the player"""
        self.alive = False

    def respawn(self, x, y):
        """
        Respawn player at position with invincibility

        Args:
            x: Respawn X position
            y: Respawn Y position
        """
        self.x = float(x)
        self.y = float(y)
        self.alive = True
        self.invincible = True
        self.invincibility_timer = settings.PLAYER_RESPAWN_INVINCIBILITY
        self.rect.center = (int(self.x), int(self.y))

    def get_pos(self):
        """
        Get player position

        Returns:
            Tuple of (x, y)
        """
        return (self.x, self.y)

    def draw(self, screen):
        """
        Draw the player to the screen

        Args:
            screen: Pygame surface to draw on
        """
        if not self.alive:
            return

        # Flicker during invincibility
        if self.invincible:
            # Flicker every 0.1 seconds
            if int(self.invincibility_timer * 10) % 2 == 0:
                return

        screen.blit(self.image, self.rect)
