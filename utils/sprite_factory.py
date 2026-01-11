"""
Procedural sprite generation with caching
All sprites are code-generated using Pygame drawing primitives
"""
import pygame
import settings


class SpriteFactory:
    """Factory for generating and caching procedural sprites"""

    def __init__(self):
        """Initialize the sprite factory with empty cache"""
        self.cache = {}

    def get_player_sprite(self, wing_frame=0):
        """
        Generate player ship sprite

        Args:
            wing_frame: Wing animation frame (0 or 1)

        Returns:
            Pygame surface with player sprite
        """
        key = f"player_{wing_frame}"
        if key in self.cache:
            return self.cache[key]

        surface = pygame.Surface((settings.SPRITE_SIZE, settings.SPRITE_SIZE), pygame.SRCALPHA)

        # Main body (white triangle)
        pygame.draw.polygon(surface, settings.PLAYER_WHITE, [
            (8, 2),   # Top point
            (4, 14),  # Bottom left
            (8, 12),  # Bottom center
            (12, 14), # Bottom right
        ])

        # Cockpit (yellow circle)
        pygame.draw.circle(surface, settings.PLAYER_YELLOW, (8, 6), 2)

        # Wings (cyan, animated)
        wing_offset = 1 if wing_frame == 0 else 2
        pygame.draw.line(surface, settings.PLAYER_CYAN, (4, 8), (2, 8 + wing_offset), 2)
        pygame.draw.line(surface, settings.PLAYER_CYAN, (12, 8), (14, 8 + wing_offset), 2)

        self.cache[key] = surface
        return surface

    def get_enemy_sprite(self, enemy_type, wing_frame=0):
        """
        Generate enemy sprite

        Args:
            enemy_type: Type of enemy ("drone", "emissary", "hornet", "flagship")
            wing_frame: Wing animation frame (0 or 1)

        Returns:
            Pygame surface with enemy sprite
        """
        key = f"{enemy_type}_{wing_frame}"
        if key in self.cache:
            return self.cache[key]

        surface = pygame.Surface((settings.SPRITE_SIZE, settings.SPRITE_SIZE), pygame.SRCALPHA)

        if enemy_type == "drone":
            self._draw_drone(surface, wing_frame)
        elif enemy_type == "emissary":
            self._draw_emissary(surface, wing_frame)
        elif enemy_type == "hornet":
            self._draw_hornet(surface, wing_frame)
        elif enemy_type == "flagship":
            self._draw_flagship(surface, wing_frame)

        self.cache[key] = surface
        return surface

    def _draw_drone(self, surface, wing_frame):
        """Draw blue drone sprite"""
        # Body (ellipse)
        pygame.draw.ellipse(surface, settings.BLUE_DRONE, (6, 4, 4, 8))

        # Wings (flapping animation)
        wing_y = 6 + (1 if wing_frame == 0 else -1)
        pygame.draw.ellipse(surface, settings.BLUE_DRONE_LIGHT, (2, wing_y, 4, 4))
        pygame.draw.ellipse(surface, settings.BLUE_DRONE_LIGHT, (10, wing_y, 4, 4))

    def _draw_emissary(self, surface, wing_frame):
        """Draw purple emissary sprite"""
        # Body with antenna
        pygame.draw.rect(surface, settings.PURPLE_EMISSARY, (6, 6, 4, 6))
        pygame.draw.line(surface, settings.PURPLE_EMISSARY, (8, 6), (8, 2), 1)
        pygame.draw.circle(surface, settings.PLAYER_YELLOW, (8, 2), 1)

        # Larger wings
        wing_spread = 2 if wing_frame == 0 else 1
        pygame.draw.polygon(surface, settings.PURPLE_EMISSARY_LIGHT, [
            (6, 8), (2 + wing_spread, 6), (2 + wing_spread, 10)
        ])
        pygame.draw.polygon(surface, settings.PURPLE_EMISSARY_LIGHT, [
            (10, 8), (14 - wing_spread, 6), (14 - wing_spread, 10)
        ])

    def _draw_hornet(self, surface, wing_frame):
        """Draw red hornet sprite"""
        # Pointed body
        pygame.draw.polygon(surface, settings.RED_HORNET, [
            (8, 3), (6, 8), (8, 12), (10, 8)
        ])

        # Sharp wings
        wing_angle = 10 if wing_frame == 0 else 15
        left_wing = [(6, 8), (2, 8 - wing_angle), (4, 8 + wing_angle)]
        right_wing = [(10, 8), (14, 8 - wing_angle), (12, 8 + wing_angle)]
        pygame.draw.polygon(surface, settings.RED_HORNET_LIGHT, left_wing)
        pygame.draw.polygon(surface, settings.RED_HORNET_LIGHT, right_wing)

    def _draw_flagship(self, surface, wing_frame):
        """Draw flagship sprite"""
        # Main hull
        pygame.draw.ellipse(surface, settings.CYAN_FLAGSHIP, (4, 4, 8, 8))
        pygame.draw.rect(surface, settings.YELLOW_FLAGSHIP, (7, 6, 2, 4))

        # Command pod
        pygame.draw.circle(surface, settings.WHITE, (8, 6), 2)

        # Large wings
        wing_y_offset = 2 if wing_frame == 0 else 3
        pygame.draw.polygon(surface, settings.CYAN_FLAGSHIP, [
            (4, 8), (0, 8 + wing_y_offset), (2, 12)
        ])
        pygame.draw.polygon(surface, settings.CYAN_FLAGSHIP, [
            (12, 8), (16, 8 + wing_y_offset), (14, 12)
        ])

    def get_explosion_sprite(self, frame):
        """
        Generate explosion animation frame

        Args:
            frame: Frame number (0-3)

        Returns:
            Pygame surface with explosion sprite
        """
        key = f"explosion_{frame}"
        if key in self.cache:
            return self.cache[key]

        if frame >= settings.EXPLOSION_FRAMES:
            frame = settings.EXPLOSION_FRAMES - 1

        surface = pygame.Surface((settings.EXPLOSION_SIZE, settings.EXPLOSION_SIZE), pygame.SRCALPHA)

        color = settings.EXPLOSION_COLORS[frame]
        sizes = [8, 12, 14, 10]
        size = sizes[frame]

        center = settings.EXPLOSION_SIZE // 2

        # Multiple overlapping circles for explosion effect
        pygame.draw.circle(surface, color, (center, center), size)
        pygame.draw.circle(surface, settings.WHITE, (center, center), size // 2)

        # Particles
        import random
        random.seed(frame)  # Consistent particles per frame
        for _ in range(4):
            angle = random.uniform(0, 6.283)  # 0 to 2*pi
            dist = random.uniform(size * 0.7, size * 1.2)
            x = center + int(pygame.math.Vector2(dist, 0).rotate_rad(angle).x)
            y = center + int(pygame.math.Vector2(dist, 0).rotate_rad(angle).y)
            pygame.draw.circle(surface, color, (x, y), 2)

        self.cache[key] = surface
        return surface

    def get_bullet_sprite(self, bullet_type="player"):
        """
        Generate bullet sprite

        Args:
            bullet_type: "player" or "enemy"

        Returns:
            Pygame surface with bullet sprite
        """
        key = f"bullet_{bullet_type}"
        if key in self.cache:
            return self.cache[key]

        surface = pygame.Surface((settings.BULLET_SIZE, settings.BULLET_SIZE), pygame.SRCALPHA)

        color = settings.BULLET_PLAYER if bullet_type == "player" else settings.BULLET_ENEMY
        pygame.draw.rect(surface, color, (0, 0, settings.BULLET_SIZE, settings.BULLET_SIZE))

        self.cache[key] = surface
        return surface


# Global sprite factory instance
sprite_factory = SpriteFactory()
