# Galaxian - Authentic 1980 Arcade Recreation

An authentic pixel-perfect recreation of the classic 1980 Namco arcade game **Galaxian**, built entirely in Python using Pygame.

## Features

### Authentic Arcade Gameplay
- **46 Enemies** in authentic formation (1 Flagship, 2 Hornets, 6 Emissaries, 37 Drones)
- **Mathematically Precise Attack Patterns** using Bezier curves and parametric equations
  - Blue Drones: Simple curved dives with sine-wave oscillation
  - Purple Emissaries: Double-loop circular arc patterns
  - Red Hornets: Figure-8 Lissajous curves
  - Flagship: Wide sweeping arcs with V-formation escorts
- **Authentic Scoring System**
  - Drones: 30 pts, Emissaries: 40 pts, Hornets: 50 pts
  - Flagship bonuses: 60-150 pts depending on escorts destroyed
  - 1.5x diving bonus
  - Extra life at 10,000 points
- **Stage-Based Difficulty Scaling**
  - Enemy speed increases 10% per stage
  - Bullet accuracy increases from 20% to 60%
  - Attack frequency increases

### Technical Features
- **60 FPS Performance** with optimized spatial hash grid collision detection
- **Procedural Graphics** - All sprites generated via code (no image assets)
- **Procedural Sound Effects** - Authentic arcade sounds using waveform synthesis
- **Object Pooling** for bullets and explosions (zero garbage collection lag)
- **State Machine Architecture** for robust game flow
- **High Score Persistence** - Saves between sessions

### Visual & Audio
- **3-Layer Parallax Scrolling Starfield**
- **Authentic Color Palette** matching the original arcade
- **Wing Flapping Animation** for all enemy types
- **4-Frame Explosion Animations** (White → Yellow → Orange → Red)
- **Formation Sway and Breathing** animations
- **Procedural Sound Effects** (player shoot, enemy shoot, explosions, dives)

## Installation

### Requirements
- Python 3.7 or higher
- Pygame
- NumPy (optional, for sound effects)

### Install Dependencies
```bash
pip install pygame numpy
```

## How to Play

### Running the Game
```bash
python3 main.py
```

### Controls
- **Arrow Keys** or **A/D** - Move left/right
- **Space** or **Up Arrow** - Shoot
- **Escape** - Quit game
- **F3** - Toggle FPS display

### Gameplay
1. **Destroy all 46 enemies** to clear the stage
2. **Avoid enemy bullets** and kamikaze attacks
3. **Earn extra lives** at 10,000 points
4. **Progress through stages** with increasing difficulty
5. **Achieve high scores** with strategic targeting

### Scoring Strategy
- Target **diving enemies** for 1.5x bonus points
- Destroy the **Flagship with escorts** for maximum points (150 pts)
- **Clear stages quickly** for time bonuses

## Technical Architecture

### File Structure
```
galaxian/
├── main.py                  # Game entry point, state machine
├── settings.py              # All game constants and parameters
├── sprites/
│   ├── player.py           # Player ship (Galaxip)
│   ├── enemies.py          # Enemy classes with state machines
│   ├── bullets.py          # Bullet sprites with object pooling
│   ├── explosions.py       # 4-frame explosion animations
│   └── starfield.py        # 3-layer parallax background
├── systems/
│   ├── formation.py        # 46-enemy formation grid management
│   ├── attack_patterns.py  # Mathematical dive path generators
│   ├── collision.py        # Spatial hash grid collision detection
│   ├── scoring.py          # Score calculation with bonuses
│   └── difficulty.py       # Stage-based difficulty scaling
├── game_states/
│   ├── attract_state.py    # Title screen
│   ├── playing_state.py    # Main gameplay state
│   ├── stage_clear_state.py # Stage transition
│   └── game_over_state.py  # Game over screen
├── ui/
│   └── hud.py              # Score, lives, stage display
├── audio/
│   └── sound_generator.py  # Procedural sound generation
└── utils/
    ├── sprite_factory.py   # Procedural sprite generation
    └── math_helpers.py     # Bezier curves, vector math
```

### Key Algorithms

#### Attack Pattern Generation
The game uses authentic mathematical patterns for enemy movement:

- **Bezier Curves** (De Casteljau's algorithm) for smooth curved paths
- **Lissajous Curves** for Figure-8 patterns: x = sin(t), y = sin(2t)
- **Circular Arcs** for loop patterns using parametric equations
- **Sine Wave Overlay** for lateral oscillation during dives

#### Collision Detection
- **Spatial Hash Grid** reduces collision checks from O(n²) to O(n)
- **64x64 pixel cells** for optimal performance
- **Bounding box** collision with optional pixel-perfect masks

#### Performance Optimizations
- **Object Pooling** for bullets (10 pre-allocated) and explosions (20 pre-allocated)
- **Sprite Caching** - All procedural sprites generated once and cached
- **Efficient Updates** - Delta time-based movement for smooth 60 FPS

## Game Specifications

### Display
- Resolution: 672 x 768 (3x scaling of original 224 x 256)
- Aspect Ratio: Vertical (arcade cabinet style)
- Frame Rate: 60 FPS

### Gameplay Constants
- Starting Lives: 3
- Max Player Bullets: 1 (authentic arcade limit)
- Max Enemy Bullets: 4
- Enemies Per Stage: 46
- Extra Life Score: 10,000 points

### Enemy Types
| Type | Count | Points | Attack Pattern |
|------|-------|--------|----------------|
| Blue Drone | 37 | 30 | Basic curved dive |
| Purple Emissary | 6 | 40 | Double-loop |
| Red Hornet | 2 | 50 | Figure-8 |
| Flagship | 1 | 60-150 | Wide sweep with escorts |

### Difficulty Progression
| Stage | Enemy Speed | Bullet Accuracy | Attack Interval |
|-------|-------------|-----------------|-----------------|
| 1 | 1.0x | 20% | 3.0s |
| 2 | 1.1x | 30% | 2.6s |
| 3 | 1.2x | 40% | 2.2s |
| 4 | 1.3x | 50% | 1.8s |
| 5+ | 1.4x+ | 60%+ | 1.5s |

## Development

### Implementation Phases
The game was developed in 7 phases over 33 tasks:
1. **Core Framework** - Game loop, starfield, settings
2. **Player & Shooting** - Player movement, bullets, HUD
3. **Formation & Enemies** - 46-enemy grid, animations
4. **Attack Patterns** - Mathematical dive behaviors (MOST CRITICAL)
5. **Combat & Collisions** - Collision detection, scoring, explosions
6. **Progression** - Difficulty scaling, stage transitions
7. **Polish** - Sound effects, attract mode, final touches

### Code Quality
- **Modular Architecture** - Clear separation of concerns
- **Object-Oriented Design** - State machines, sprite classes
- **Performance-First** - Optimized for smooth 60 FPS
- **Maintainable** - Well-documented, consistent style
- **Zero External Assets** - 100% procedural graphics and sound

## Credits

### Original Game
- **Galaxian** © 1980 Namco
- Original arcade game design by Namco

### Recreation
- Developed using Python 3 and Pygame
- All code written from scratch following authentic arcade specifications
- Procedural graphics and sound synthesis
- Created as an educational recreation project

## License

This is a non-commercial educational recreation project. The Galaxian name and original game design are trademarks of Namco/Bandai Namco Entertainment Inc.

## Screenshots

*Run the game to experience authentic Galaxian gameplay!*

---

**Built with ❤️ in Python using Pygame**

Target: 60 FPS | Resolution: 672x768 | Authentic 1980 Arcade Experience
