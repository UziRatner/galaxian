"""
Starfield background with 3-layer parallax scrolling
"""
import pygame
import random
import settings


class Star:
    """A single star in the starfield"""

    def __init__(self, x, y, layer):
        """
        Initialize a star

        Args:
            x: X position
            y: Y position
            layer: Layer number (0=far, 1=mid, 2=near)
        """
        self.x = x
        self.y = y
        self.layer = layer

        # Set speed and color based on layer
        if layer == 0:  # Far layer
            self.speed = 10  # slow
            self.color = settings.STAR_DIM
            self.size = 1
        elif layer == 1:  # Mid layer
            self.speed = 20  # medium
            self.color = settings.STAR_MEDIUM
            self.size = 1
        else:  # Near layer
            self.speed = 35  # fast
            self.color = settings.STAR_BRIGHT
            self.size = 2


class Starfield:
    """3-layer parallax scrolling starfield background"""

    def __init__(self, num_stars_per_layer=30):
        """
        Initialize the starfield

        Args:
            num_stars_per_layer: Number of stars in each layer
        """
        self.stars = []

        # Create stars for each layer
        for layer in range(3):
            for _ in range(num_stars_per_layer):
                x = random.randint(0, settings.SCREEN_WIDTH)
                y = random.randint(0, settings.SCREEN_HEIGHT)
                star = Star(x, y, layer)
                self.stars.append(star)

    def update(self, delta_time):
        """
        Update star positions (scrolling downward)

        Args:
            delta_time: Time since last frame in seconds
        """
        for star in self.stars:
            # Move star downward based on its layer speed
            star.y += star.speed * delta_time

            # Wrap around when star goes off bottom
            if star.y > settings.SCREEN_HEIGHT:
                star.y = 0
                star.x = random.randint(0, settings.SCREEN_WIDTH)

    def render(self, screen):
        """
        Render the starfield to the screen

        Args:
            screen: Pygame surface to draw on
        """
        # Draw stars sorted by layer (far to near)
        for layer in range(3):
            for star in self.stars:
                if star.layer == layer:
                    if star.size == 1:
                        screen.set_at((int(star.x), int(star.y)), star.color)
                    else:
                        # Draw 2x2 pixel for bright stars
                        pygame.draw.rect(
                            screen,
                            star.color,
                            (int(star.x), int(star.y), 2, 2)
                        )
