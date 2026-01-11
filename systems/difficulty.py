"""
Difficulty scaling system
Stage-based difficulty parameters that increase as player progresses
"""
import settings


class DifficultyScaling:
    """Manages difficulty progression across stages"""

    def __init__(self, stage):
        """
        Initialize difficulty scaling for stage

        Args:
            stage: Current stage number (1-based)
        """
        self.stage = stage

        # Clamp stage for scaling calculations (max at stage 5)
        stage_clamped = min(stage, 5)

        # Speed multipliers (1.0x to 1.4x)
        self.enemy_speed_mult = 1.0 + (stage_clamped - 1) * settings.DIFFICULTY_INCREMENT_PER_STAGE
        self.dive_speed_mult = 1.0 + (stage_clamped - 1) * settings.DIFFICULTY_INCREMENT_PER_STAGE

        # Bullet accuracy (20% to 60%)
        self.bullet_accuracy = settings.BASE_BULLET_ACCURACY + (stage_clamped - 1) * settings.DIFFICULTY_INCREMENT_PER_STAGE

        # Attack frequency (seconds between waves)
        # Starts at 3.0s, decreases to 1.5s
        self.attack_interval = max(
            1.5,
            settings.BASE_ATTACK_INTERVAL - (stage_clamped - 1) * 0.4
        )

        # Max simultaneous attackers (1 to 3)
        self.max_attackers = min(1 + (stage_clamped - 1) // 2, 3)

        # Enemy bullet speed increase (1.0x to 1.4x)
        self.bullet_speed_mult = 1.0 + (stage_clamped - 1) * 0.08

    def get_score_multiplier(self):
        """
        Get score multiplier for this stage

        Returns:
            Score multiplier (1.0 for stage 1, increases by 0.2 per stage)
        """
        return 1.0 + (self.stage - 1) * 0.2

    def get_enemy_speed(self, base_speed):
        """
        Apply speed multiplier to base enemy speed

        Args:
            base_speed: Base enemy speed

        Returns:
            Scaled speed
        """
        return base_speed * self.enemy_speed_mult

    def get_dive_speed(self, base_speed):
        """
        Apply dive speed multiplier

        Args:
            base_speed: Base dive speed

        Returns:
            Scaled dive speed
        """
        return base_speed * self.dive_speed_mult

    def get_bullet_speed(self, base_speed):
        """
        Apply bullet speed multiplier

        Args:
            base_speed: Base bullet speed

        Returns:
            Scaled bullet speed
        """
        return base_speed * self.bullet_speed_mult

    def __repr__(self):
        """String representation"""
        return (f"DifficultyScaling(stage={self.stage}, "
                f"enemy_speed={self.enemy_speed_mult:.2f}x, "
                f"accuracy={self.bullet_accuracy:.0%}, "
                f"attack_interval={self.attack_interval:.1f}s)")
