"""
Base Game State class
All game states inherit from this base class
"""
import pygame


class GameState:
    """Base class for all game states"""

    def __init__(self):
        """Initialize the game state"""
        pass

    def enter(self, game_data):
        """
        Called when entering this state

        Args:
            game_data: Dictionary containing game data (score, lives, stage, etc.)
        """
        pass

    def exit(self):
        """Called when exiting this state"""
        pass

    def update(self, delta_time, events, game_data):
        """
        Update the state logic

        Args:
            delta_time: Time since last frame in seconds
            events: List of pygame events
            game_data: Dictionary containing game data

        Returns:
            String name of next state, or current state name to continue
        """
        return self.__class__.__name__.lower().replace("state", "")

    def render(self, screen):
        """
        Render the state to the screen

        Args:
            screen: Pygame surface to draw on
        """
        pass
