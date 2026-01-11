"""
Stage Clear State
Brief transition between stages
"""
import pygame
import settings
from game_states.game_state import GameState


class StageClearState(GameState):
    """Stage clear transition screen"""

    def __init__(self):
        """Initialize stage clear state"""
        super().__init__()
        self.timer = 0
        self.display_time = settings.STAGE_CLEAR_DELAY  # 2 seconds
        self.font = None

        try:
            self.font = pygame.font.Font(None, 48)
        except:
            pass

    def enter(self, game_data):
        """
        Enter stage clear state

        Args:
            game_data: Dictionary containing game data
        """
        self.timer = 0
        self.game_data = game_data

    def exit(self):
        """Exit stage clear state"""
        pass

    def update(self, delta_time, events, game_data):
        """
        Update stage clear state

        Args:
            delta_time: Time since last frame
            events: List of pygame events
            game_data: Dictionary containing game data

        Returns:
            Next state name
        """
        self.game_data = game_data
        self.timer += delta_time

        # Transition to next stage after delay
        if self.timer >= self.display_time:
            return "playing"

        return "stage_clear"

    def render(self, screen):
        """
        Render stage clear screen

        Args:
            screen: Pygame surface to draw on
        """
        # Clear screen to black
        screen.fill(settings.BLACK)

        if not self.font:
            return

        # Render "STAGE X CLEAR"
        stage = self.game_data.get("stage", 1)
        stage_text = self.font.render(f"STAGE {stage} CLEAR!", True, settings.PLAYER_YELLOW)
        text_rect = stage_text.get_rect()
        text_rect.center = (settings.SCREEN_WIDTH // 2, settings.SCREEN_HEIGHT // 2)
        screen.blit(stage_text, text_rect)
