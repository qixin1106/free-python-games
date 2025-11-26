# Configuration for Flappy Bird Upgrade

# Screen settings
SCREEN_WIDTH = 420
SCREEN_HEIGHT = 420

# Bird settings
BIRD_SIZE = 10
INITIAL_JUMP_FORCE = 30
MIN_JUMP_FORCE = 25  # For short taps (<=0.3s)
GRAVITY = -5

# Difficulty settings
DIFFICULTY_SETTINGS = {
    'easy': {
        'obstacle_speed': 2,
        'obstacle_frequency': 15,  # Lower = less frequent
        'gravity': -4,
        'obstacle_size': 15
    },
    'medium': {
        'obstacle_speed': 3,
        'obstacle_frequency': 10,
        'gravity': -5,
        'obstacle_size': 20
    },
    'hard': {
        'obstacle_speed': 4,
        'obstacle_frequency': 7,
        'gravity': -6,
        'obstacle_size': 25
    }
}

# Dynamic difficulty
DIFFICULTY_STEP = 15  # Score needed to increase difficulty
MAX_DIFFICULTY_LEVEL = 3
DIFFICULTY_INCREASE_FACTOR = 1.15  # 15% increase per level

# Life settings
INITIAL_LIVES = 3
MAX_LIVES = 5
LIFE_BONUS_SCORE = 20

# Scoring
BASE_SCORE = 1
COMBO_THRESHOLD = 5
COMBO_BONUS = 2

# UI settings
TEXT_COLOR = 'black'
TEXT_SIZE = 14
LIFE_COLOR = 'red'
COMBO_COLOR = 'gold'
DIFFICULTY_COLOR = 'blue'
TIMER_COLOR = 'purple'

# Game flow
GAME_STATES = ['menu', 'playing', 'game_over']