"""
Playing State - Main gameplay
"""
import pygame
import settings
from game_states.game_state import GameState
from sprites.starfield import Starfield
from sprites.player import Player
from sprites.bullets import BulletManager
from systems.formation import Formation
from systems.attack_patterns import AttackManager
from systems.collision import CollisionSystem
from systems.scoring import ScoringSystem, ScoreTracker
from sprites.explosions import ExplosionPool
from ui.hud import HUD


class PlayingState(GameState):
    """Main gameplay state"""

    def __init__(self):
        """Initialize playing state"""
        super().__init__()

        self.starfield = None
        self.player = None
        self.bullet_manager = None
        self.hud = None
        self.game_data = {}

        # Formation and enemies
        self.formation = None
        self.enemies = None
        self.attack_manager = None

        # Combat systems
        self.collision_system = None
        self.explosion_pool = None
        self.score_tracker = None

    def enter(self, game_data):
        """
        Initialize the playing state

        Args:
            game_data: Dictionary containing game data
        """
        self.game_data = game_data

        # Create starfield background
        self.starfield = Starfield()

        # Create player at bottom-center
        player_x = settings.SCREEN_WIDTH // 2
        player_y = settings.SCREEN_HEIGHT - 60
        self.player = Player(player_x, player_y)

        # Create bullet manager
        self.bullet_manager = BulletManager()

        # Create formation and enemies
        self.formation = Formation()
        self.enemies = self.formation.spawn_enemies()

        # Create attack manager
        stage = game_data.get("stage", 1)
        self.attack_manager = AttackManager(stage)

        # Create combat systems
        self.collision_system = CollisionSystem()
        self.explosion_pool = ExplosionPool()
        self.score_tracker = ScoreTracker()

        # Create HUD
        self.hud = HUD()

        # Initialize score/death tracking
        self._score_to_add = 0
        self._player_died = False

    def exit(self):
        """Cleanup when exiting state"""
        pass

    def update(self, delta_time, events, game_data):
        """
        Update playing state

        Args:
            delta_time: Time since last frame in seconds
            events: List of pygame events
            game_data: Dictionary containing game data

        Returns:
            Next state name
        """
        # Handle input
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.player.move_left(delta_time)
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.player.move_right(delta_time)
        else:
            self.player.stop()

        # Handle shooting
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in [pygame.K_SPACE, pygame.K_UP]:
                    if self.bullet_manager.can_fire_player_bullet():
                        bullet_pos = self.player.shoot()
                        self.bullet_manager.add_player_bullet(bullet_pos)

        # Update starfield
        self.starfield.update(delta_time)

        # Update player
        self.player.update(delta_time)

        # Update bullets
        self.bullet_manager.update(delta_time)

        # Update formation (sway and breathing)
        self.formation.update(delta_time)

        # Update enemies
        if self.enemies:
            self.enemies.update_all(delta_time, self.player.get_pos(), None)

        # Trigger attack waves
        if self.attack_manager and self.attack_manager.should_trigger_attack(delta_time):
            # Select enemies for attack
            remaining = self.formation.count_alive_enemies()
            attackers = self.formation.select_attackers(game_data.get("stage", 1), remaining)

            # Generate attack paths and begin dives
            for enemy in attackers:
                if enemy and enemy.alive and enemy.state == "formation":
                    attack_path = self.attack_manager.generate_path(enemy, self.player.get_pos())
                    enemy.begin_dive(attack_path)

        # Enemy shooting (during dive)
        stage = game_data.get("stage", 1)
        accuracy = 0.2 + (stage - 1) * 0.1  # Increases with stage

        for enemy in self.enemies:
            if enemy.wants_to_shoot():
                if self.bullet_manager.can_fire_enemy_bullet():
                    bullet_data = enemy.shoot(self.player.get_pos(), accuracy)
                    if bullet_data:
                        x, y, vx, vy = bullet_data
                        self.bullet_manager.add_enemy_bullet(x, y, vx, vy)

        # Update explosions
        if self.explosion_pool:
            self.explosion_pool.update(delta_time)

        # Collision detection
        if self.collision_system:
            alive_enemies = [e for e in self.enemies if e.alive]
            player_bullets = self.bullet_manager.get_player_bullets()
            enemy_bullets = self.bullet_manager.get_enemy_bullets()

            hits = self.collision_system.check_collisions(
                self.player,
                player_bullets,
                alive_enemies,
                enemy_bullets
            )

            # Process enemy hits
            current_score = game_data.get("score", 0)
            for enemy, bullet in hits["enemy_hits"]:
                # Calculate score
                escort_count = self.score_tracker.get_escort_count(enemy) if enemy.enemy_type == "flagship" else 0
                points = ScoringSystem.calculate_enemy_score(enemy, escort_count, stage)
                current_score += points

                # Spawn explosion
                if self.explosion_pool:
                    self.explosion_pool.spawn(enemy.x, enemy.y)

                # Destroy enemy
                enemy.destroy()

                # Clean up flagship tracking
                if enemy.enemy_type == "flagship":
                    self.score_tracker.remove_flagship(enemy)

            # Update score in game data (will be used by main.py)
            if hasattr(self, '_score_to_add'):
                self._score_to_add += current_score - game_data.get("score", 0)
            else:
                self._score_to_add = current_score - game_data.get("score", 0)

            # Process player hit
            if hits["player_hit"]:
                # Spawn explosion
                if self.explosion_pool:
                    self.explosion_pool.spawn(self.player.x, self.player.y)

                # Kill player
                self.player.die()

                # Will be handled by main.py (lives decrement)
                self._player_died = True

            # Remove bullets
            for bullet in hits["bullets_to_remove"]:
                bullet.deactivate()

        # Check for stage clear
        if self.formation:
            alive_count = self.formation.count_alive_enemies()
            if alive_count == 0:
                # Stage cleared!
                return "stage_clear"

        # Store game data for rendering
        self.game_data = game_data

        return "playing"

    def render(self, screen):
        """
        Render playing state

        Args:
            screen: Pygame surface to draw on
        """
        # Render background
        screen.fill(settings.BLACK)
        self.starfield.render(screen)

        # Render enemies
        if self.enemies:
            self.enemies.draw_all(screen)

        # Render bullets
        self.bullet_manager.draw(screen)

        # Render explosions
        if self.explosion_pool:
            self.explosion_pool.draw(screen)

        # Render player
        self.player.draw(screen)

        # Render HUD
        self.hud.render(
            screen,
            self.game_data.get("score", 0),
            self.game_data.get("high_score", 0),
            self.game_data.get("lives", 3),
            self.game_data.get("stage", 1)
        )
