"""
Collision detection system using spatial hash grid
Optimized for 60 FPS performance with many entities
"""
import pygame
import settings


class SpatialGrid:
    """Spatial hash grid for efficient collision detection"""

    def __init__(self, cell_size=None):
        """
        Initialize spatial grid

        Args:
            cell_size: Size of grid cells in pixels
        """
        self.cell_size = cell_size or settings.COLLISION_CELL_SIZE
        self.grid = {}

    def clear(self):
        """Clear the grid"""
        self.grid = {}

    def insert(self, sprite):
        """
        Insert sprite into grid cells it overlaps

        Args:
            sprite: Sprite with rect attribute
        """
        if not hasattr(sprite, 'rect'):
            return

        cells = self._get_cells(sprite.rect)
        for cell in cells:
            if cell not in self.grid:
                self.grid[cell] = []
            self.grid[cell].append(sprite)

    def query(self, rect):
        """
        Get all sprites that might collide with rect

        Args:
            rect: Pygame rect to query

        Returns:
            Set of sprites that might collide
        """
        cells = self._get_cells(rect)
        sprites = set()

        for cell in cells:
            if cell in self.grid:
                sprites.update(self.grid[cell])

        return sprites

    def _get_cells(self, rect):
        """
        Get grid cells that rect overlaps

        Args:
            rect: Pygame rect

        Returns:
            List of (x, y) cell coordinates
        """
        cells = []

        x1 = rect.left // self.cell_size
        y1 = rect.top // self.cell_size
        x2 = rect.right // self.cell_size
        y2 = rect.bottom // self.cell_size

        for x in range(x1, x2 + 1):
            for y in range(y1, y2 + 1):
                cells.append((x, y))

        return cells


class CollisionSystem:
    """Manages collision detection for all game entities"""

    def __init__(self):
        """Initialize collision system"""
        self.enemy_grid = SpatialGrid()
        self.bullet_grid = SpatialGrid()

    def check_collisions(self, player, player_bullets, enemies, enemy_bullets):
        """
        Check all collisions between game entities

        Args:
            player: Player sprite
            player_bullets: List of active player bullets
            enemies: List of enemy sprites
            enemy_bullets: List of active enemy bullets

        Returns:
            Dictionary with collision results:
            {
                "enemy_hits": [(enemy, bullet), ...],
                "player_hit": bool,
                "player_hit_by": bullet or enemy (if player_hit is True),
                "bullets_to_remove": [bullet, ...]
            }
        """
        hits = {
            "enemy_hits": [],
            "player_hit": False,
            "player_hit_by": None,
            "bullets_to_remove": []
        }

        # Rebuild spatial grids
        self.enemy_grid.clear()
        self.bullet_grid.clear()

        # Insert enemies and enemy bullets into grids
        for enemy in enemies:
            if enemy.alive:
                self.enemy_grid.insert(enemy)

        for bullet in enemy_bullets:
            if bullet.active:
                self.bullet_grid.insert(bullet)

        # Check player bullets vs enemies
        for bullet in player_bullets:
            if not bullet.active:
                continue

            # Query nearby enemies
            nearby_enemies = self.enemy_grid.query(bullet.rect)

            for enemy in nearby_enemies:
                if not enemy.alive:
                    continue

                # Check collision
                if bullet.rect.colliderect(enemy.rect):
                    hits["enemy_hits"].append((enemy, bullet))
                    hits["bullets_to_remove"].append(bullet)
                    break  # Bullet can only hit one enemy

        # Check enemy bullets vs player
        if player.alive and not player.invincible:
            nearby_bullets = self.bullet_grid.query(player.rect)

            for bullet in nearby_bullets:
                if not bullet.active:
                    continue

                if player.rect.colliderect(bullet.rect):
                    hits["player_hit"] = True
                    hits["player_hit_by"] = bullet
                    hits["bullets_to_remove"].append(bullet)
                    break  # Player can only be hit once per frame

        # Check enemies vs player (kamikaze collision)
        if player.alive and not player.invincible:
            nearby_enemies = self.enemy_grid.query(player.rect)

            for enemy in nearby_enemies:
                if not enemy.alive or enemy.state != "diving":
                    continue

                if player.rect.colliderect(enemy.rect):
                    hits["player_hit"] = True
                    hits["player_hit_by"] = enemy
                    hits["enemy_hits"].append((enemy, None))  # Enemy also destroyed
                    break

        return hits
