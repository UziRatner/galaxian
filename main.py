"""
Galaxian - Main Game Entry Point
Authentic recreation of the 1980 Namco arcade game
"""
import pygame
import sys
import settings
from game_states.attract_state import AttractState
from game_states.playing_state import PlayingState
from game_states.game_over_state import GameOverState
from game_states.stage_clear_state import StageClearState
from audio.sound_generator import sound_generator


class GalaxianGame:
    """Main game class managing state machine and game loop"""

    def __init__(self):
        """Initialize the game"""
        pygame.init()

        # Create display
        self.screen = pygame.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
        pygame.display.set_caption("Galaxian")

        # Clock for FPS management
        self.clock = pygame.time.Clock()
        self.running = True

        # Game data
        self.score = 0
        self.high_score = self._load_high_score()
        self.stage = 1
        self.lives = settings.STARTING_LIVES

        # State machine
        self.states = {
            "attract": AttractState(),
            "playing": PlayingState(),
            "game_over": GameOverState(),
            "stage_clear": StageClearState()
        }
        self.current_state = "attract"

        # Initialize current state
        self.states[self.current_state].enter(self._get_game_data())

        # Store events for state updates
        self.events = []

        # FPS display
        self.show_fps = True
        self.font = None
        try:
            self.font = pygame.font.Font(None, 24)
        except:
            pass

    def _load_high_score(self):
        """Load high score from file"""
        try:
            with open("high_score.txt", "r") as f:
                return int(f.read().strip())
        except:
            return 0

    def _save_high_score(self):
        """Save high score to file"""
        try:
            with open("high_score.txt", "w") as f:
                f.write(str(self.high_score))
        except:
            pass

    def run(self):
        """Main game loop targeting 60 FPS"""
        while self.running:
            # Calculate delta time
            delta_time = self.clock.tick(settings.FPS) / 1000.0

            # Handle events
            self.events = pygame.event.get()
            for event in self.events:
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                    elif event.key == pygame.K_F3:
                        self.show_fps = not self.show_fps

            # Update
            self._update(delta_time)

            # Render
            self._render()

            # Display
            pygame.display.flip()

        # Cleanup
        self._save_high_score()
        pygame.quit()
        sys.exit()

    def _update(self, delta_time):
        """Update game logic"""
        # Update current game state
        if self.current_state in self.states:
            state = self.states[self.current_state]
            next_state = state.update(delta_time, self.events, self._get_game_data())

            # Check for score updates from state
            if hasattr(state, '_score_to_add') and state._score_to_add > 0:
                old_score = self.score
                self.score += state._score_to_add
                state._score_to_add = 0

                # Update high score
                if self.score > self.high_score:
                    self.high_score = self.score

                # Check for extra life
                from systems.scoring import ScoringSystem
                if ScoringSystem.should_award_extra_life(old_score, self.score):
                    self.lives += 1

            # Check for player death from state
            if hasattr(state, '_player_died') and state._player_died:
                state._player_died = False
                self.lives -= 1

                # Check for game over
                if self.lives <= 0:
                    next_state = "game_over"
                else:
                    # Respawn player after delay
                    # For now, respawn immediately
                    if hasattr(state, 'player') and state.player:
                        player_x = settings.SCREEN_WIDTH // 2
                        player_y = settings.SCREEN_HEIGHT - 60
                        state.player.respawn(player_x, player_y)

            # Handle restart request from game over
            if next_state == "restart":
                self._restart_game()
                next_state = "attract"

            # State transition
            if next_state != self.current_state:
                self._change_state(next_state)

    def _render(self):
        """Render game graphics"""
        # Render current game state
        if self.current_state in self.states:
            self.states[self.current_state].render(self.screen)

        # Render FPS counter
        if self.show_fps and self.font:
            fps = self.clock.get_fps()
            fps_text = self.font.render(f"FPS: {fps:.1f}", True, settings.WHITE)
            self.screen.blit(fps_text, (10, 10))

    def _get_game_data(self):
        """Get game data dictionary for states"""
        return {
            "score": self.score,
            "high_score": self.high_score,
            "stage": self.stage,
            "lives": self.lives
        }

    def _change_state(self, new_state):
        """Change to a new game state"""
        if self.current_state in self.states:
            self.states[self.current_state].exit()

        # Handle stage transitions
        if new_state == "stage_clear":
            # Increment stage when entering stage clear
            self.stage += 1

        if self.current_state == "stage_clear" and new_state == "playing":
            # Recreate playing state for new stage
            self.states["playing"] = PlayingState()

        self.current_state = new_state

        if new_state in self.states:
            self.states[new_state].enter(self._get_game_data())

    def _restart_game(self):
        """Restart the game from beginning"""
        # Reset game data
        self.score = 0
        self.stage = 1
        self.lives = settings.STARTING_LIVES

        # Recreate playing state to reset everything
        self.states["playing"] = PlayingState()


def main():
    """Entry point"""
    game = GalaxianGame()
    game.run()


if __name__ == "__main__":
    main()
