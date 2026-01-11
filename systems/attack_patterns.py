"""
Enemy attack pattern generators
Mathematical dive paths for authentic Galaxian behavior
"""
import math
import random
import settings
from utils.math_helpers import (
    bezier_curve, bezier_tangent, circular_arc,
    figure_eight_curve, sine_wave_offset, clamp
)


class AttackPath:
    """Represents a path for enemy to follow during attack"""

    def __init__(self, waypoints, pattern_type, speed_multiplier=1.0):
        """
        Initialize attack path

        Args:
            waypoints: List of (x, y) control points
            pattern_type: Type of pattern ("basic_dive", "loop", "figure_eight", "flagship_sweep")
            speed_multiplier: Speed multiplier for this path
        """
        self.waypoints = waypoints
        self.pattern_type = pattern_type
        self.speed = speed_multiplier
        self.t = 0  # Current parameter (0 to 1)

        # For parametric patterns (figure-8)
        self.parametric_range = 2 * math.pi if pattern_type == "figure_eight" else 1.0

        # Oscillation parameters (for basic dive lateral wave)
        self.oscillation_amplitude = 15
        self.oscillation_frequency = math.pi * 3

    def get_position(self, t):
        """
        Get position and orientation at parameter t

        Args:
            t: Parameter value (0 to path completion)

        Returns:
            Tuple of ((x, y), angle) where angle is in radians
        """
        # Normalize t to [0, 1] for most patterns
        if self.pattern_type != "figure_eight":
            normalized_t = clamp(t, 0, 1)
        else:
            # Figure-8 uses full parametric range
            normalized_t = t % self.parametric_range

        # Calculate base position from waypoints
        if self.pattern_type == "figure_eight":
            # Special case: parametric figure-8
            if len(self.waypoints) >= 3:
                center_x, center_y = self.waypoints[0]
                width = self.waypoints[1][0] if len(self.waypoints) > 1 else 80
                height = self.waypoints[1][1] if len(self.waypoints) > 1 else 100

                pos = figure_eight_curve(center_x, center_y, width, height, normalized_t)
                angle = bezier_tangent(self.waypoints, normalized_t)
            else:
                pos = self.waypoints[0] if self.waypoints else (0, 0)
                angle = 0
        else:
            # Bezier curve path
            pos = bezier_curve(self.waypoints, normalized_t)
            angle = bezier_tangent(self.waypoints, normalized_t)

        # Apply oscillation for basic dive pattern
        if self.pattern_type == "basic_dive":
            lateral_offset = sine_wave_offset(
                normalized_t,
                self.oscillation_amplitude,
                self.oscillation_frequency
            )
            pos = (pos[0] + lateral_offset, pos[1])

        return (pos, angle)

    def is_complete(self):
        """
        Check if path is complete

        Returns:
            True if path is complete
        """
        if self.pattern_type == "figure_eight":
            # Figure-8 completes after one full cycle
            return self.t >= self.parametric_range
        else:
            return self.t >= 1.0

    def update(self, delta_time):
        """
        Update path progress

        Args:
            delta_time: Time since last frame
        """
        self.t += delta_time * self.speed


def basic_dive(enemy_pos, player_pos, stage_multiplier=1.0):
    """
    Basic curved dive pattern for Blue Drones
    Simple bezier curve with sine wave oscillation

    Args:
        enemy_pos: Enemy starting position (x, y)
        player_pos: Player position (x, y)
        stage_multiplier: Difficulty multiplier

    Returns:
        AttackPath instance
    """
    # Randomize direction (left or right arc)
    direction = random.choice([-1, 1])

    # Control points for bezier curve
    control_points = [
        enemy_pos,  # Start at formation
        (
            enemy_pos[0] + direction * random.uniform(30, 60),
            enemy_pos[1] + 150
        ),  # Mid curve
        (
            enemy_pos[0] + direction * random.uniform(-20, 20),
            settings.SCREEN_HEIGHT + 30
        )  # Exit bottom
    ]

    # Base speed adjusted by stage
    speed = 0.4 * stage_multiplier

    path = AttackPath(control_points, "basic_dive", speed)
    return path


def loop_path(enemy_pos, player_pos, stage_multiplier=1.0):
    """
    Double-loop dive pattern for Purple Emissaries
    Dives toward player, then performs two loops before exiting

    Args:
        enemy_pos: Enemy starting position (x, y)
        player_pos: Player position (x, y)
        stage_multiplier: Difficulty multiplier

    Returns:
        AttackPath instance
    """
    # Direction toward player
    direction = 1 if player_pos[0] > enemy_pos[0] else -1

    # Phase 1: Dive toward player
    dive_point = (
        player_pos[0] + direction * 40,
        player_pos[1] - 100
    )

    # Phase 2: Large loop
    loop1_center = (
        dive_point[0] + direction * 60,
        dive_point[1] - 80
    )
    loop1_radius = settings.LOOP_RADIUS_LARGE

    # Generate circular arc for first loop
    loop1_points = circular_arc(
        loop1_center[0], loop1_center[1],
        loop1_radius,
        math.pi / 2,  # Start at bottom
        math.pi / 2 + 2 * math.pi,  # Full circle
        20
    )

    # Phase 3: Smaller loop
    loop2_center = (
        loop1_center[0] - direction * 40,
        loop1_center[1] - 60
    )
    loop2_radius = settings.LOOP_RADIUS_SMALL

    loop2_points = circular_arc(
        loop2_center[0], loop2_center[1],
        loop2_radius,
        math.pi / 2,
        math.pi / 2 + 2 * math.pi,
        15
    )

    # Phase 4: Exit bottom
    exit_point = (
        loop2_points[-1][0],
        settings.SCREEN_HEIGHT + 30
    )

    # Combine all phases into bezier control points
    control_points = [
        enemy_pos,
        dive_point,
    ] + loop1_points[::3] + loop2_points[::3] + [exit_point]

    # Faster than basic dive
    speed = 0.5 * stage_multiplier

    path = AttackPath(control_points, "loop", speed)
    return path


def figure_eight_dive(enemy_pos, player_pos, stage_multiplier=1.0):
    """
    Figure-8 dive pattern for Red Hornets
    Uses Lissajous curve (x=sin(t), y=sin(2t)) followed by aggressive dive

    Args:
        enemy_pos: Enemy starting position (x, y)
        player_pos: Player position (x, y)
        stage_multiplier: Difficulty multiplier

    Returns:
        AttackPath instance
    """
    # Center of figure-8 is between enemy and player
    center_x = (enemy_pos[0] + player_pos[0]) / 2
    center_y = enemy_pos[1] + 200

    # Figure-8 dimensions
    width = settings.FIGURE_EIGHT_WIDTH
    height = settings.FIGURE_EIGHT_HEIGHT

    # Control points: [center, (width, height), exit_point]
    # The path generator will use these parametrically
    exit_point = (player_pos[0], settings.SCREEN_HEIGHT + 30)

    control_points = [
        (center_x, center_y),  # Center of figure-8
        (width, height),       # Dimensions
        exit_point             # Exit point after figure-8
    ]

    # Fastest dive pattern
    speed = 0.35 * stage_multiplier  # Slower parameter speed for parametric curve

    path = AttackPath(control_points, "figure_eight", speed)
    return path


def flagship_sweep(enemy_pos, player_pos, escorts=None, stage_multiplier=1.0):
    """
    Wide sweeping arc for Flagship with optional escorts in V-formation
    Flagship leads, escorts maintain offset positions

    Args:
        enemy_pos: Flagship starting position (x, y)
        player_pos: Player position (x, y)
        escorts: List of escort enemies
        stage_multiplier: Difficulty multiplier

    Returns:
        Tuple of (flagship_path, escort_paths) where escort_paths is a list
    """
    # Wide arc parameters
    arc_width = 200
    arc_depth = 300

    # Direction of sweep (toward player)
    direction = 1 if player_pos[0] > enemy_pos[0] else -1

    # Control points for wide bezier sweep
    control_points = [
        enemy_pos,  # Start
        (
            enemy_pos[0] + direction * arc_width * 0.5,
            enemy_pos[1] + arc_depth * 0.3
        ),  # First curve
        (
            enemy_pos[0] + direction * arc_width,
            enemy_pos[1] + arc_depth * 0.7
        ),  # Wide sweep
        (
            player_pos[0] + direction * 30,
            player_pos[1] + 80
        ),  # Dive toward player
        (
            player_pos[0] - direction * arc_width * 0.5,
            enemy_pos[1] + arc_depth
        ),  # Continue sweep
        (
            enemy_pos[0],
            settings.SCREEN_HEIGHT + 30
        )  # Exit bottom
    ]

    # Flagship is slower but more menacing
    speed = 0.3 * stage_multiplier

    flagship_path = AttackPath(control_points, "flagship_sweep", speed)

    # Create escort paths (V-formation offsets)
    escort_paths = []
    if escorts:
        for i, escort in enumerate(escorts):
            # V-formation: escorts trail behind and to sides
            if i == 0:  # Left escort
                offset_x = -40
                offset_y = 30
            else:  # Right escort
                offset_x = 40
                offset_y = 30

            # Create offset control points
            escort_control_points = [
                (p[0] + offset_x, p[1] + offset_y)
                for p in control_points
            ]

            escort_path = AttackPath(escort_control_points, "escort", speed)
            escort_paths.append(escort_path)

    return (flagship_path, escort_paths)


def return_to_formation_path(current_pos, formation_slot_pos):
    """
    Generate path for enemy returning to formation after dive
    Enemy re-enters from top of screen and curves back to slot

    Args:
        current_pos: Current enemy position (usually off-screen)
        formation_slot_pos: Target formation slot position

    Returns:
        AttackPath instance
    """
    # Re-entry point at top of screen
    entry_x = formation_slot_pos[0] + random.uniform(-40, 40)
    entry_y = -20

    # Control points for smooth return
    control_points = [
        entry_y,  # Top of screen
        (
            (entry_x + formation_slot_pos[0]) / 2,
            (entry_y + formation_slot_pos[1]) / 2
        ),  # Midpoint
        formation_slot_pos  # Formation slot
    ]

    # Return is faster than dive
    speed = 0.6

    path = AttackPath(control_points, "return", speed)
    return path


class AttackManager:
    """Manages attack wave timing and pattern selection"""

    def __init__(self, stage):
        """
        Initialize attack manager

        Args:
            stage: Current stage number
        """
        self.stage = stage
        self.attack_timer = 0
        self.attack_interval = settings.BASE_ATTACK_INTERVAL

        # Adjust interval based on stage
        self.attack_interval = max(
            1.5,
            self.attack_interval - (stage - 1) * 0.4
        )

    def should_trigger_attack(self, delta_time):
        """
        Update timer and check if attack should trigger

        Args:
            delta_time: Time since last frame

        Returns:
            True if attack should trigger
        """
        self.attack_timer += delta_time

        if self.attack_timer >= self.attack_interval:
            self.attack_timer = 0
            return True

        return False

    def generate_path(self, enemy, player_pos):
        """
        Generate appropriate attack path for enemy type

        Args:
            enemy: Enemy instance
            player_pos: Player position tuple

        Returns:
            AttackPath instance
        """
        enemy_pos = enemy.get_pos()
        stage_mult = 1.0 + (self.stage - 1) * 0.1

        if enemy.enemy_type == "drone":
            return basic_dive(enemy_pos, player_pos, stage_mult)

        elif enemy.enemy_type == "emissary":
            return loop_path(enemy_pos, player_pos, stage_mult)

        elif enemy.enemy_type == "hornet":
            return figure_eight_dive(enemy_pos, player_pos, stage_mult)

        elif enemy.enemy_type == "flagship":
            # Flagship attack (will handle escorts separately)
            path, _ = flagship_sweep(enemy_pos, player_pos, None, stage_mult)
            return path

        else:
            # Fallback to basic dive
            return basic_dive(enemy_pos, player_pos, stage_mult)
