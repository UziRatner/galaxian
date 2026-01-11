"""
Scoring system with flagship bonuses
Handles point calculation and high score persistence
"""
import settings


class ScoringSystem:
    """Manages game scoring"""

    # Base scores for each enemy type
    SCORES = {
        "drone": settings.SCORE_DRONE,
        "emissary": settings.SCORE_EMISSARY,
        "hornet": settings.SCORE_HORNET,
        "flagship": settings.SCORE_FLAGSHIP_ALONE,
    }

    @staticmethod
    def calculate_enemy_score(enemy, escorts_destroyed=0, stage=1):
        """
        Calculate score for destroying an enemy

        Args:
            enemy: Enemy instance that was destroyed
            escorts_destroyed: Number of escorts destroyed with flagship (0-2)
            stage: Current stage number (for multiplier)

        Returns:
            Score value
        """
        # Get base score
        base_score = ScoringSystem.SCORES.get(enemy.enemy_type, 10)

        # Flagship bonus scoring
        if enemy.enemy_type == "flagship":
            if escorts_destroyed >= 2:
                base_score = settings.SCORE_FLAGSHIP_TWO_ESCORTS
            elif escorts_destroyed == 1:
                base_score = settings.SCORE_FLAGSHIP_ONE_ESCORT
            else:
                base_score = settings.SCORE_FLAGSHIP_ALONE

        # Diving bonus (1.5x if killed during dive)
        if enemy.state == "diving":
            base_score = int(base_score * settings.DIVING_BONUS_MULTIPLIER)

        # Stage multiplier
        stage_multiplier = 1.0 + (stage - 1) * 0.2
        final_score = int(base_score * stage_multiplier)

        return final_score

    @staticmethod
    def calculate_stage_clear_bonus(stage, time_remaining=0):
        """
        Calculate bonus for clearing a stage

        Args:
            stage: Stage number
            time_remaining: Time bonus (optional)

        Returns:
            Bonus score
        """
        base_bonus = settings.STAGE_CLEAR_BONUS_BASE * stage
        time_bonus = int(time_remaining * 10)

        return base_bonus + time_bonus

    @staticmethod
    def should_award_extra_life(old_score, new_score):
        """
        Check if player should get an extra life

        Args:
            old_score: Score before points added
            new_score: Score after points added

        Returns:
            True if extra life should be awarded
        """
        # Extra life at certain score threshold
        return (old_score < settings.EXTRA_LIFE_SCORE and
                new_score >= settings.EXTRA_LIFE_SCORE)

    @staticmethod
    def load_high_score():
        """
        Load high score from file

        Returns:
            High score value
        """
        try:
            with open("high_score.txt", "r") as f:
                return int(f.read().strip())
        except:
            return 0

    @staticmethod
    def save_high_score(score):
        """
        Save high score to file

        Args:
            score: Score to save
        """
        try:
            with open("high_score.txt", "w") as f:
                f.write(str(score))
        except:
            pass


class ScoreTracker:
    """Tracks scoring state for flagship escort bonuses"""

    def __init__(self):
        """Initialize score tracker"""
        self.flagship_dive_group = {}  # Maps flagship to its escorts

    def register_flagship_dive(self, flagship, escorts):
        """
        Register a flagship dive with escorts

        Args:
            flagship: Flagship enemy
            escorts: List of escort enemies
        """
        self.flagship_dive_group[id(flagship)] = {
            "flagship": flagship,
            "escorts": list(escorts),
            "escorts_alive": len(escorts)
        }

    def get_escort_count(self, flagship):
        """
        Get number of escorts still alive for flagship

        Args:
            flagship: Flagship enemy

        Returns:
            Number of alive escorts (0-2)
        """
        flagship_id = id(flagship)

        if flagship_id not in self.flagship_dive_group:
            return 0

        group = self.flagship_dive_group[flagship_id]

        # Count still-alive escorts
        alive_count = 0
        for escort in group["escorts"]:
            if escort.alive:
                alive_count += 1

        return alive_count

    def remove_flagship(self, flagship):
        """
        Remove flagship from tracking

        Args:
            flagship: Flagship enemy
        """
        flagship_id = id(flagship)
        if flagship_id in self.flagship_dive_group:
            del self.flagship_dive_group[flagship_id]

    def clear(self):
        """Clear all tracking"""
        self.flagship_dive_group = {}
