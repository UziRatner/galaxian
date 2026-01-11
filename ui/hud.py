"""
Heads-Up Display (HUD) for score, lives, and stage
"""
import pygame
import settings
from utils.sprite_factory import sprite_factory


class HUD:
    """Game HUD rendering"""

    def __init__(self):
        """Initialize HUD"""
        try:
            self.font_large = pygame.font.Font(None, 32)
            self.font_small = pygame.font.Font(None, 24)
        except:
            self.font_large = None
            self.font_small = None

    def render(self, screen, score, high_score, lives, stage):
        """
        Render the HUD

        Args:
            screen: Pygame surface to draw on
            score: Current score
            high_score: High score
            lives: Number of lives remaining
            stage: Current stage number
        """
        if not self.font_large or not self.font_small:
            return

        # Score (top-left, red)
        score_text = self.font_small.render(f"SCORE: {score:06d}", True, settings.SCORE_COLOR)
        screen.blit(score_text, (10, 10))

        # High score (top-center, white)
        high_score_text = self.font_small.render(f"HIGH: {high_score:06d}", True, settings.WHITE)
        text_rect = high_score_text.get_rect()
        text_rect.centerx = settings.SCREEN_WIDTH // 2
        text_rect.top = 10
        screen.blit(high_score_text, text_rect)

        # Stage (top-right, white)
        stage_text = self.font_small.render(f"STAGE {stage}", True, settings.WHITE)
        text_rect = stage_text.get_rect()
        text_rect.right = settings.SCREEN_WIDTH - 10
        text_rect.top = 10
        screen.blit(stage_text, text_rect)

        # Lives (bottom-left, as ship icons)
        self._render_lives(screen, lives)

    def _render_lives(self, screen, lives):
        """
        Render lives as ship icons

        Args:
            screen: Pygame surface to draw on
            lives: Number of lives to display
        """
        # Draw small ship icons for remaining lives
        ship_sprite = sprite_factory.get_player_sprite(0)

        # Scale down ship sprite for lives display
        small_ship = pygame.transform.scale(ship_sprite, (12, 12))

        x_start = 10
        y = settings.SCREEN_HEIGHT - 30

        for i in range(lives):
            screen.blit(small_ship, (x_start + i * 16, y))
