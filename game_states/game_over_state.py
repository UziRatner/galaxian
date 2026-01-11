"""
Game Over State
"""
import pygame
import settings
from game_states.game_state import GameState


class GameOverState(GameState):
    """Game over screen"""

    def __init__(self):
        """Initialize game over state"""
        super().__init__()
        self.timer = 0
        self.display_time = 3.0  # Display for 3 seconds
        self.font_large = None
        self.font_small = None

        try:
            self.font_large = pygame.font.Font(None, 64)
            self.font_small = pygame.font.Font(None, 32)
        except:
            pass

    def enter(self, game_data):
        """
        Enter game over state

        Args:
            game_data: Dictionary containing game data
        """
        self.timer = 0
        self.game_data = game_data

    def exit(self):
        """Exit game over state"""
        pass

    def update(self, delta_time, events, game_data):
        """
        Update game over state

        Args:
            delta_time: Time since last frame
            events: List of pygame events
            game_data: Dictionary containing game data

        Returns:
            Next state name
        """
        self.game_data = game_data
        self.timer += delta_time

        # Check for input to return to title
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in [pygame.K_SPACE, pygame.K_RETURN]:
                    # Return to attract mode
                    return "restart"

        # Auto-transition after display time
        if self.timer >= self.display_time:
            # For now, stay in game over
            # Later can transition to attract mode
            pass

        return "game_over"

    def render(self, screen):
        """
        Render game over screen

        Args:
            screen: Pygame surface to draw on
        """
        # Clear screen to black
        screen.fill(settings.BLACK)

        if not self.font_large or not self.font_small:
            return

        # Render "GAME OVER"
        game_over_text = self.font_large.render("GAME OVER", True, settings.SCORE_COLOR)
        text_rect = game_over_text.get_rect()
        text_rect.center = (settings.SCREEN_WIDTH // 2, settings.SCREEN_HEIGHT // 2 - 50)
        screen.blit(game_over_text, text_rect)

        # Render final score
        score = self.game_data.get("score", 0)
        score_text = self.font_small.render(f"FINAL SCORE: {score:06d}", True, settings.WHITE)
        text_rect = score_text.get_rect()
        text_rect.center = (settings.SCREEN_WIDTH // 2, settings.SCREEN_HEIGHT // 2 + 20)
        screen.blit(score_text, text_rect)

        # Render high score if achieved
        high_score = self.game_data.get("high_score", 0)
        if score >= high_score:
            new_high_text = self.font_small.render("NEW HIGH SCORE!", True, settings.PLAYER_YELLOW)
            text_rect = new_high_text.get_rect()
            text_rect.center = (settings.SCREEN_WIDTH // 2, settings.SCREEN_HEIGHT // 2 + 70)
            screen.blit(new_high_text, text_rect)

        # Render restart instruction (blink after 1 second)
        if self.timer > 1.0 and int(self.timer * 2) % 2 == 0:
            restart_text = self.font_small.render("PRESS SPACE TO RESTART", True, settings.WHITE)
            text_rect = restart_text.get_rect()
            text_rect.center = (settings.SCREEN_WIDTH // 2, settings.SCREEN_HEIGHT - 100)
            screen.blit(restart_text, text_rect)
