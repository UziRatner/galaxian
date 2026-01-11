"""
Enemy sprites with state machines
"""
import pygame
import math
import settings
from utils.sprite_factory import sprite_factory


class Enemy(pygame.sprite.Sprite):
    """Base enemy class with state machine"""

    def __init__(self, enemy_type, formation_slot):
        """
        Initialize enemy

        Args:
            enemy_type: Type of enemy ("drone", "emissary", "hornet", "flagship")
            formation_slot: Reference to formation slot
        """
        super().__init__()

        self.enemy_type = enemy_type
        self.formation_slot = formation_slot

        # Position
        self.x = float(formation_slot.x)
        self.y = float(formation_slot.y)

        # State machine
        self.state = "formation"  # "formation", "diving", "returning", "dead"

        # Attack path (will be set when diving)
        self.attack_path = None
        self.path_progress = 0

        # Animation
        self.wing_frame = 0
        self.wing_timer = 0
        self.rotation = 0  # For orienting sprite during dive

        # Shooting
        self.can_shoot = True
        self.shoot_cooldown = 0

        # Sprite
        self.image = sprite_factory.get_enemy_sprite(enemy_type, self.wing_frame)
        self.rect = self.image.get_rect()
        self.rect.center = (int(self.x), int(self.y))

        # Alive flag
        self.alive = True

    def begin_dive(self, attack_path):
        """
        Begin diving attack

        Args:
            attack_path: AttackPath instance to follow
        """
        if self.state == "formation":
            self.state = "diving"
            self.attack_path = attack_path
            self.path_progress = 0
            self.formation_slot.enemy = None  # Release formation slot

    def update(self, delta_time, player_pos=None, stage_difficulty=None):
        """
        Update enemy

        Args:
            delta_time: Time since last frame in seconds
            player_pos: Player position tuple (x, y)
            stage_difficulty: Difficulty parameters
        """
        if not self.alive:
            return

        # Update state-specific logic
        if self.state == "formation":
            self._update_formation_state(delta_time)
        elif self.state == "diving":
            self._update_diving_state(delta_time, player_pos, stage_difficulty)
        elif self.state == "returning":
            self._update_returning_state(delta_time)

        # Wing flapping animation
        self.wing_timer += delta_time
        if self.wing_timer >= settings.WING_FLAP_INTERVAL:
            self.wing_frame = 1 - self.wing_frame
            self.wing_timer = 0

            # Update sprite
            self.image = sprite_factory.get_enemy_sprite(self.enemy_type, self.wing_frame)

            # Apply rotation if diving
            if self.state == "diving" and self.rotation != 0:
                self.image = pygame.transform.rotate(self.image, math.degrees(self.rotation))

        # Update rect
        self.rect.center = (int(self.x), int(self.y))

        # Update shooting cooldown
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= delta_time

    def _update_formation_state(self, delta_time):
        """Update when in formation (handled by formation manager)"""
        # Position is set by formation manager
        # This method is here for future formation-specific behavior
        pass

    def _update_diving_state(self, delta_time, player_pos, stage_difficulty):
        """Update when diving"""
        if not self.attack_path:
            return

        # Update attack path
        if hasattr(self.attack_path, 'update'):
            self.attack_path.update(delta_time)

        # Get current position from path
        if hasattr(self.attack_path, 'get_position'):
            pos, angle = self.attack_path.get_position(self.attack_path.t)
            self.x, self.y = pos
            self.rotation = angle
        else:
            # Fallback: Path is complete
            self.state = "returning"
            return

        # Check if path complete
        if hasattr(self.attack_path, 'is_complete') and self.attack_path.is_complete():
            # Check if off screen
            if self.y > settings.SCREEN_HEIGHT + 20:
                self.state = "returning"
                # Will be handled by formation manager

    def _update_returning_state(self, delta_time):
        """Update when returning to formation"""
        # This will be handled by formation manager
        # For now, just mark as formation if slot is available
        if self.formation_slot and self.formation_slot.enemy is None:
            self.state = "formation"
            self.formation_slot.enemy = self
            self.x = float(self.formation_slot.x)
            self.y = float(self.formation_slot.y)
            self.rotation = 0

    def wants_to_shoot(self):
        """
        Check if enemy wants to shoot

        Returns:
            True if enemy should attempt to shoot
        """
        return (self.state == "diving" and
                self.can_shoot and
                self.shoot_cooldown <= 0)

    def shoot(self, player_pos, accuracy):
        """
        Calculate bullet trajectory

        Args:
            player_pos: Player position tuple (x, y)
            accuracy: Accuracy value (0.0 to 1.0)

        Returns:
            Tuple of (x, y, velocity_x, velocity_y) for bullet
        """
        # Predictive aiming
        import random

        # Simple prediction (player is moving, aim ahead)
        # For now, just aim at player
        target_x = player_pos[0]
        target_y = player_pos[1]

        # Apply accuracy spread
        if random.random() > accuracy:
            spread = (1 - accuracy) * 80
            target_x += random.uniform(-spread, spread)

        # Calculate angle
        dx = target_x - self.x
        dy = target_y - self.y
        angle = math.atan2(dy, dx)

        # Calculate velocity
        speed = settings.ENEMY_BULLET_SPEED
        velocity_x = math.cos(angle) * speed
        velocity_y = math.sin(angle) * speed

        # Set cooldown
        self.shoot_cooldown = random.uniform(0.8, 1.5)

        return (self.x, self.y, velocity_x, velocity_y)

    def destroy(self):
        """Destroy the enemy"""
        self.alive = False
        self.state = "dead"
        if self.formation_slot:
            self.formation_slot.enemy = None

    def get_pos(self):
        """
        Get enemy position

        Returns:
            Tuple of (x, y)
        """
        return (self.x, self.y)

    def draw(self, screen):
        """
        Draw the enemy

        Args:
            screen: Pygame surface to draw on
        """
        if self.alive:
            screen.blit(self.image, self.rect)


class EnemyGroup(pygame.sprite.Group):
    """Group of enemies"""

    def update_all(self, delta_time, player_pos, stage_difficulty):
        """
        Update all enemies in group

        Args:
            delta_time: Time since last frame
            player_pos: Player position tuple
            stage_difficulty: Difficulty parameters
        """
        for enemy in self.sprites():
            enemy.update(delta_time, player_pos, stage_difficulty)

    def draw_all(self, screen):
        """Draw all enemies"""
        for enemy in self.sprites():
            enemy.draw(screen)

    def get_alive_enemies(self):
        """Get list of alive enemies"""
        return [e for e in self.sprites() if e.alive]
