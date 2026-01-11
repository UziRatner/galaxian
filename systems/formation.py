"""
Formation grid management
Manages the 46-enemy formation layout, sway animation, and attack coordination
"""
import math
import random
import pygame
import settings
from sprites.enemies import Enemy, EnemyGroup


class FormationSlot:
    """A single slot in the formation grid"""

    def __init__(self, base_x, base_y, enemy_type):
        """
        Initialize formation slot

        Args:
            base_x: Base X position (before sway)
            base_y: Base Y position (before breathing)
            enemy_type: Type of enemy for this slot
        """
        self.base_x = base_x
        self.base_y = base_y
        self.enemy_type = enemy_type
        self.enemy = None  # Enemy occupying this slot

        # Current position (with sway and breathing applied)
        self.x = base_x
        self.y = base_y

        # Unique ID for breathing animation phase
        self.id = id(self)


class Formation:
    """Manages enemy formation grid and attack waves"""

    def __init__(self):
        """Initialize formation"""
        self.slots = []
        self._create_formation_grid()

        # Animation timers
        self.sway_time = 0
        self.breathing_time = 0

        # Attack wave management
        self.attack_phase = 1
        self.attack_timer = 0
        self.attack_cooldown = settings.BASE_ATTACK_INTERVAL

    def _create_formation_grid(self):
        """Create the authentic Galaxian formation layout (46 enemies)"""
        self.slots = []

        # Center X of formation
        center_x = settings.SCREEN_WIDTH // 2

        # Row 1: Flagship (1 enemy, center)
        flagship_y = settings.FORMATION_TOP_Y
        self.slots.append(FormationSlot(center_x, flagship_y, "flagship"))

        # Row 2: Red Hornets (2 enemies, flanking)
        hornet_y = flagship_y + settings.SLOT_SPACING_Y
        hornet_spacing = settings.SLOT_SPACING_X * 2.5
        self.slots.append(FormationSlot(center_x - hornet_spacing, hornet_y, "hornet"))
        self.slots.append(FormationSlot(center_x + hornet_spacing, hornet_y, "hornet"))

        # Row 3: Purple Emissaries (6 enemies)
        emissary_y = hornet_y + settings.SLOT_SPACING_Y
        for i in range(6):
            offset = (i - 2.5) * settings.SLOT_SPACING_X
            self.slots.append(FormationSlot(center_x + offset, emissary_y, "emissary"))

        # Rows 4-7: Blue Drones (37 enemies in 4 rows)
        drone_counts = [8, 9, 10, 10]  # Number of drones per row
        drone_start_y = emissary_y + settings.SLOT_SPACING_Y

        for row_idx, count in enumerate(drone_counts):
            y = drone_start_y + (row_idx * settings.SLOT_SPACING_Y)
            for i in range(count):
                offset = (i - (count - 1) / 2.0) * settings.SLOT_SPACING_X
                self.slots.append(FormationSlot(center_x + offset, y, "drone"))

    def spawn_enemies(self):
        """
        Spawn all enemies in formation

        Returns:
            EnemyGroup containing all spawned enemies
        """
        enemy_group = EnemyGroup()

        for slot in self.slots:
            enemy = Enemy(slot.enemy_type, slot)
            slot.enemy = enemy
            enemy_group.add(enemy)

        return enemy_group

    def update(self, delta_time):
        """
        Update formation animation (sway and breathing)

        Args:
            delta_time: Time since last frame in seconds
        """
        # Update timers
        self.sway_time += delta_time
        self.breathing_time += delta_time
        self.attack_timer += delta_time

        # Calculate sway offset (horizontal)
        sway_offset = math.sin(self.sway_time * settings.FORMATION_SWAY_SPEED) * settings.FORMATION_SWAY_AMPLITUDE

        # Update all slot positions
        for slot in self.slots:
            # Apply sway
            slot.x = slot.base_x + sway_offset

            # Apply breathing animation (subtle vertical)
            breathing_offset = math.sin(self.breathing_time * 2 + slot.id * 0.01) * 2
            slot.y = slot.base_y + breathing_offset

            # Update enemy position if present
            if slot.enemy and slot.enemy.state == "formation":
                slot.enemy.x = slot.x
                slot.enemy.y = slot.y

    def should_trigger_attack(self):
        """
        Check if it's time to trigger an attack wave

        Returns:
            True if attack should be triggered
        """
        if self.attack_timer >= self.attack_cooldown:
            self.attack_timer = 0
            return True
        return False

    def select_attackers(self, stage, remaining_enemies):
        """
        Select enemies for attack wave based on current phase

        Args:
            stage: Current stage number
            remaining_enemies: Number of enemies still alive

        Returns:
            List of Enemy instances to attack
        """
        attackers = []

        # Get available enemies in formation
        available = [slot.enemy for slot in self.slots
                     if slot.enemy and slot.enemy.alive and slot.enemy.state == "formation"]

        if not available:
            return attackers

        # Phase-based attack selection
        if self.attack_phase <= 2:
            # Phase 1-2: Single drones
            drones = [e for e in available if e.enemy_type == "drone"]
            if drones:
                attackers.append(random.choice(drones))

        elif self.attack_phase <= 4:
            # Phase 3-4: Emissaries
            emissaries = [e for e in available if e.enemy_type == "emissary"]
            if emissaries:
                attackers.append(random.choice(emissaries))

        elif self.attack_phase <= 6:
            # Phase 5-6: Hornets
            hornets = [e for e in available if e.enemy_type == "hornet"]
            if hornets:
                attackers.append(random.choice(hornets))

        else:
            # Phase 7+: Flagship
            flagship = [e for e in available if e.enemy_type == "flagship"]
            if flagship:
                attackers.append(flagship[0])

        # Cycle phases
        self.attack_phase = (self.attack_phase % 7) + 1

        return attackers

    def get_flagship(self):
        """
        Get the flagship enemy

        Returns:
            Flagship Enemy or None
        """
        for slot in self.slots:
            if slot.enemy and slot.enemy_type == "flagship" and slot.enemy.alive:
                return slot.enemy
        return None

    def get_escorts_for_flagship(self, flagship, max_escorts=2):
        """
        Get escort enemies near flagship

        Args:
            flagship: Flagship enemy
            max_escorts: Maximum number of escorts

        Returns:
            List of Enemy instances
        """
        escorts = []

        # Find nearest hornets/emissaries in formation
        available = [slot.enemy for slot in self.slots
                     if slot.enemy and slot.enemy.alive and slot.enemy.state == "formation"
                     and slot.enemy_type in ["hornet", "emissary"]]

        if not available:
            return escorts

        # Sort by distance to flagship
        available.sort(key=lambda e: abs(e.x - flagship.x) + abs(e.y - flagship.y))

        # Return closest escorts
        return available[:max_escorts]

    def count_alive_enemies(self):
        """
        Count number of alive enemies

        Returns:
            Number of alive enemies
        """
        count = 0
        for slot in self.slots:
            if slot.enemy and slot.enemy.alive:
                count += 1
        return count
