"""
Galaxian Game Settings
All game constants, colors, and configuration parameters
"""

# Display settings
SCREEN_WIDTH = 672
SCREEN_HEIGHT = 768
ORIGINAL_WIDTH = 224
ORIGINAL_HEIGHT = 256
SCALE_FACTOR = 3
FPS = 60

# Colors (authentic Galaxian arcade palette)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

# Player colors
PLAYER_WHITE = (255, 255, 255)
PLAYER_YELLOW = (255, 255, 0)
PLAYER_CYAN = (0, 255, 255)

# Enemy colors
BLUE_DRONE = (0, 100, 255)
BLUE_DRONE_LIGHT = (100, 150, 255)
PURPLE_EMISSARY = (200, 0, 255)
PURPLE_EMISSARY_LIGHT = (255, 100, 255)
RED_HORNET = (255, 0, 0)
RED_HORNET_LIGHT = (255, 100, 0)
CYAN_FLAGSHIP = (0, 255, 255)
YELLOW_FLAGSHIP = (255, 255, 0)

# Bullet colors
BULLET_PLAYER = (255, 255, 255)
BULLET_ENEMY = (255, 255, 200)

# Star colors (parallax layers)
STAR_DIM = (100, 100, 100)
STAR_MEDIUM = (180, 180, 180)
STAR_BRIGHT = (255, 255, 255)

# UI colors
TEXT_COLOR = (255, 255, 255)
SCORE_COLOR = (255, 0, 0)

# Explosion colors (4-frame animation)
EXPLOSION_COLORS = [
    (255, 255, 255),  # Frame 0: White
    (255, 255, 100),  # Frame 1: Yellow
    (255, 150, 0),    # Frame 2: Orange
    (255, 50, 0)      # Frame 3: Red
]

# Gameplay constants
PLAYER_SPEED = 200  # pixels per second
PLAYER_BULLET_SPEED = 400
ENEMY_BULLET_SPEED = 200
MAX_PLAYER_BULLETS = 1  # CRITICAL: Only one bullet allowed
MAX_ENEMY_BULLETS = 4

# Player bounds (with screen margins)
PLAYER_MIN_X = 16
PLAYER_MAX_X = 656

# Formation settings
FORMATION_ROWS = 7
FORMATION_TOP_Y = 100
SLOT_SPACING_X = 32
SLOT_SPACING_Y = 24
FORMATION_SWAY_AMPLITUDE = 20
FORMATION_SWAY_SPEED = 0.5

# Enemy counts (46 total)
FLAGSHIP_COUNT = 1
HORNET_COUNT = 2
EMISSARY_COUNT = 6
DRONE_COUNT = 37
TOTAL_ENEMIES = 46

# Scoring
SCORE_DRONE = 30
SCORE_EMISSARY = 40
SCORE_HORNET = 50
SCORE_FLAGSHIP_ALONE = 60
SCORE_FLAGSHIP_ONE_ESCORT = 100
SCORE_FLAGSHIP_TWO_ESCORTS = 150
DIVING_BONUS_MULTIPLIER = 1.5
EXTRA_LIFE_SCORE = 10000

# Lives
STARTING_LIVES = 3
PLAYER_RESPAWN_INVINCIBILITY = 2.0  # seconds

# Difficulty scaling (stage-based)
BASE_ENEMY_SPEED = 1.0
BASE_DIVE_SPEED = 1.0
BASE_BULLET_ACCURACY = 0.2
BASE_ATTACK_INTERVAL = 3.0
DIFFICULTY_INCREMENT_PER_STAGE = 0.1

# Attack timing
ATTACK_COOLDOWN_MIN = 0.5  # seconds
RETURN_TO_FORMATION_DELAY = 1.0  # seconds before re-entry

# Animation timing
WING_FLAP_INTERVAL = 0.12  # seconds per frame
EXPLOSION_FRAME_DURATION = 0.08  # seconds per frame
EXPLOSION_FRAMES = 4

# Sprite sizes (at scale factor 3)
SPRITE_SIZE = 16  # base sprite size in pixels
PLAYER_SPRITE_SIZE = 16
ENEMY_SPRITE_SIZE = 16
BULLET_SIZE = 4
EXPLOSION_SIZE = 20

# Sound settings
SAMPLE_RATE = 22050
SOUND_VOLUME = 0.7
ENABLE_SOUND = True

# Collision detection
COLLISION_CELL_SIZE = 64  # for spatial hash grid

# Object pooling sizes
BULLET_POOL_SIZE = 10
EXPLOSION_POOL_SIZE = 20

# Attack pattern parameters
BEZIER_RESOLUTION = 50  # number of points to calculate for bezier paths
LOOP_RADIUS_LARGE = 80  # pixels
LOOP_RADIUS_SMALL = 50  # pixels
FIGURE_EIGHT_WIDTH = 80  # pixels
FIGURE_EIGHT_HEIGHT = 100  # pixels

# Stage transition
STAGE_CLEAR_DELAY = 2.0  # seconds
STAGE_CLEAR_BONUS_BASE = 1000
