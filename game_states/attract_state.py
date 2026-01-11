"""
Attract Mode / Title Screen
"""
import pygame
import settings
from game_states.game_state import GameState
from sprites.starfield import Starfield


class AttractState(GameState):
    """Title screen with starfield background"""

    def __init__(self):
        """Initialize attract state"""
        super().__init__()
        self.starfield = None
        self.font_title = None
        self.font_normal = None
        self.blink_timer = 0

        try:
            self.font_title = pygame.font.Font(None, 72)
            self.font_normal = pygame.font.Font(None, 32)
        except:
            pass

    def enter(self, game_data):
        """
        Enter attract state

        Args:
            game_data: Dictionary containing game data
        """
        self.game_data = game_data
        self.starfield = Starfield()
        self.blink_timer = 0

    def exit(self):
        """Exit attract state"""
        pass

    def update(self, delta_time, events, game_data):
        """
        Update attract state

        Args:
            delta_time: Time since last frame
            events: List of pygame events
            game_data: Dictionary containing game data

        Returns:
            Next state name
        """
        self.game_data = game_data
        self.blink_timer += delta_time

        # Update starfield
        if self.starfield:
            self.starfield.update(delta_time)

        # Check for input to start game
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in [pygame.K_SPACE, pygame.K_RETURN]:
                    return "playing"

        return "attract"

    def render(self, screen):
        """
        Render attract screen

        Args:
            screen: Pygame surface to draw on
        """
        # Clear screen and render starfield
        screen.fill(settings.BLACK)

        if self.starfield:
            self.starfield.render(screen)

        if not self.font_title or not self.font_normal:
            return

        # Render title
        title_text = self.font_title.render("GALAXIAN", True, settings.PLAYER_YELLOW)
        title_rect = title_text.get_rect()
        title_rect.center = (settings.SCREEN_WIDTH // 2, 200)
        screen.blit(title_text, title_rect)

        # Render subtitle
        subtitle_text = self.font_normal.render("1980 Arcade Recreation", True, settings.WHITE)
        subtitle_rect = subtitle_text.get_rect()
        subtitle_rect.center = (settings.SCREEN_WIDTH // 2, 280)
        screen.blit(subtitle_text, subtitle_rect)

        # Render high score
        high_score = self.game_data.get("high_score", 0)
        high_score_text = self.font_normal.render(f"HIGH SCORE: {high_score:06d}", True, settings.SCORE_COLOR)
        high_score_rect = high_score_text.get_rect()
        high_score_rect.center = (settings.SCREEN_WIDTH // 2, 380)
        screen.blit(high_score_text, high_score_rect)

        # Render blinking start instruction
        if int(self.blink_timer * 2) % 2 == 0:
            start_text = self.font_normal.render("PRESS SPACE TO START", True, settings.WHITE)
            start_rect = start_text.get_rect()
            start_rect.center = (settings.SCREEN_WIDTH // 2, 500)
            screen.blit(start_text, start_rect)

        # Render controls
        controls_y = 600
        controls = [
            "ARROW KEYS or A/D - MOVE",
            "SPACE or UP - SHOOT",
            "ESC - QUIT"
        ]

        for i, text in enumerate(controls):
            control_text = self.font_normal.render(text, True, settings.BLUE_DRONE_LIGHT)
            control_rect = control_text.get_rect()
            control_rect.center = (settings.SCREEN_WIDTH // 2, controls_y + i * 40)

            # Make text smaller
            small_font = pygame.font.Font(None, 24)
            control_text = small_font.render(text, True, settings.BLUE_DRONE_LIGHT)
            control_rect = control_text.get_rect()
            control_rect.center = (settings.SCREEN_WIDTH // 2, controls_y + i * 30)
            screen.blit(control_text, control_rect)
