#!/usr/bin/env python3
"""
Verification script for Galaxian game
Tests all major components
"""
import sys

def verify_imports():
    """Verify all modules can be imported"""
    print("Verifying imports...")
    try:
        import pygame
        import settings
        from sprites.player import Player
        from sprites.enemies import Enemy, EnemyGroup
        from sprites.bullets import BulletManager
        from sprites.explosions import ExplosionPool
        from sprites.starfield import Starfield
        from systems.formation import Formation
        from systems.attack_patterns import AttackManager
        from systems.collision import CollisionSystem
        from systems.scoring import ScoringSystem
        from systems.difficulty import DifficultyScaling
        from game_states.attract_state import AttractState
        from game_states.playing_state import PlayingState
        from game_states.game_over_state import GameOverState
        from game_states.stage_clear_state import StageClearState
        from ui.hud import HUD
        from utils.sprite_factory import sprite_factory
        from utils.math_helpers import bezier_curve
        from main import GalaxianGame
        print("✓ All imports successful")
        return True
    except Exception as e:
        print(f"✗ Import failed: {e}")
        return False

def verify_game_initialization():
    """Verify game can be initialized"""
    print("\nVerifying game initialization...")
    try:
        import pygame
        pygame.init()
        from main import GalaxianGame
        game = GalaxianGame()
        print("✓ Game initialized successfully")
        print(f"  - Starting lives: {game.lives}")
        print(f"  - Starting stage: {game.stage}")
        print(f"  - High score: {game.high_score}")
        print(f"  - Current state: {game.current_state}")
        print(f"  - Available states: {list(game.states.keys())}")
        pygame.quit()
        return True
    except Exception as e:
        print(f"✗ Initialization failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def verify_components():
    """Verify individual components"""
    print("\nVerifying components...")
    try:
        import pygame
        pygame.init()

        # Test sprite factory
        from utils.sprite_factory import sprite_factory
        player_sprite = sprite_factory.get_player_sprite(0)
        drone_sprite = sprite_factory.get_enemy_sprite("drone", 0)
        explosion_sprite = sprite_factory.get_explosion_sprite(0)
        print("✓ Sprite factory working")

        # Test formation
        from systems.formation import Formation
        formation = Formation()
        print(f"✓ Formation created with {len(formation.slots)} slots")

        # Test attack patterns
        from systems.attack_patterns import basic_dive
        path = basic_dive((100, 100), (200, 500))
        print("✓ Attack patterns working")

        # Test collision system
        from systems.collision import CollisionSystem
        collision = CollisionSystem()
        print("✓ Collision system created")

        # Test difficulty scaling
        from systems.difficulty import DifficultyScaling
        difficulty = DifficultyScaling(1)
        print(f"✓ Difficulty scaling: {difficulty}")

        pygame.quit()
        return True
    except Exception as e:
        print(f"✗ Component verification failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all verification tests"""
    print("=" * 50)
    print("GALAXIAN GAME VERIFICATION")
    print("=" * 50)

    results = []
    results.append(verify_imports())
    results.append(verify_game_initialization())
    results.append(verify_components())

    print("\n" + "=" * 50)
    if all(results):
        print("✓ ALL TESTS PASSED - Game is ready to play!")
        print("\nTo play the game, run:")
        print("  python3 main.py")
    else:
        print("✗ Some tests failed - check errors above")
        sys.exit(1)
    print("=" * 50)

if __name__ == "__main__":
    main()
