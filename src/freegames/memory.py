"""Memory, puzzle game of number pairs with enhanced features.

Exercises:
1. Count and print how many taps occur.
2. Decrease the number of tiles to a 4x4 grid.
3. Detect when all tiles are revealed.
4. Center single-digit tile.
5. Use letters instead of tiles.
"""

import json
import os
import time
from random import shuffle, choice
from turtle import *


# Constants
DIFFICULTIES = {
    '4x4': {'rows': 4, 'cols': 4, 'tiles': 16, 'powerups': 2},
    '6x6': {'rows': 6, 'cols': 6, 'tiles': 36, 'powerups': 3},
    '8x8': {'rows': 8, 'cols': 8, 'tiles': 64, 'powerups': 4}
}

SCORE_FILE = 'memory_scores.json'
POWERUP_SYMBOLS = {'hint': '?', 'subtract_time': '-5', 'lock': '🔒', 'reveal': '👁️'}
POWERUP_EFFECTS = {'hint': 2000, 'subtract_time': -5, 'lock': 3, 'reveal': 1500}

# Global state
current_difficulty = '4x4'
scores = {'4x4': [], '6x6': [], '8x8': []}
game_state = {'running': False, 'paused': False, 'start_time': 0, 'elapsed_time': 0, 
              'total_clicks': 0, 'valid_clicks': 0, 'paired': 0, 'mark': None, 'hide': []}
powerups = {'hint': 0, 'subtract_time': 0, 'lock': 0, 'reveal': 0}
locked_tiles = []

# Load scores from JSON file
scores = {'4x4': [], '6x6': [], '8x8': []}
def load_scores():
    """Load scores from JSON file."""
    global scores
    if os.path.exists(SCORE_FILE):
        try:
            with open(SCORE_FILE, 'r', encoding='utf-8') as f:
                scores = json.load(f)
        except Exception:
            pass
load_scores()

# Save scores to JSON file
def save_scores():
    """Save scores to JSON file."""
    try:
        with open(SCORE_FILE, 'w', encoding='utf-8') as f:
            json.dump(scores, f)
    except Exception:
        pass

# Draw main menu
def draw_menu():
    """Draw main menu with difficulty options."""
    clear()
    # Clear screen and fill with light gray background to prevent black lines
    up()
    goto(-window_width()//2, window_height()//2)
    down()
    color('white', '#f0f0f0')
    begin_fill()
    for _ in range(2):
        forward(window_width())
        right(90)
        forward(window_height())
        right(90)
    end_fill()
    up()
    goto(0, 150)
    color('black')
    write('MEMORY GAME', align='center', font=('Arial', 24, 'bold'))
    
    # Difficulty selection
    goto(-120, 100)
    write('Difficulty:', align='left', font=('Arial', 16, 'normal'))
    goto(-100, 70)
    write(f'1. 4x4 ({DIFFICULTIES["4x4"]["tiles"]} tiles)', align='left', font=('Arial', 14, 'normal'))
    goto(-100, 40)
    write(f'2. 6x6 ({DIFFICULTIES["6x6"]["tiles"]} tiles)', align='left', font=('Arial', 14, 'normal'))
    goto(-100, 10)
    write(f'3. 8x8 ({DIFFICULTIES["8x8"]["tiles"]} tiles)', align='left', font=('Arial', 14, 'normal'))
    
    # High scores
    goto(50, 100)
    write('High Scores:', align='left', font=('Arial', 16, 'normal'))
    goto(70, 70)
    if scores['4x4']:
        best_4x4 = min(scores['4x4'], key=lambda x: x['time'])
        write(f'4x4: {best_4x4["time"]:.1f}s {best_4x4["clicks"]} clicks', align='left', font=('Arial', 12, 'normal'))
    else:
        write('4x4: No data', align='left', font=('Arial', 12, 'normal'))
    goto(70, 40)
    if scores['6x6']:
        best_6x6 = min(scores['6x6'], key=lambda x: x['time'])
        write(f'6x6: {best_6x6["time"]:.1f}s {best_6x6["clicks"]} clicks', align='left', font=('Arial', 12, 'normal'))
    else:
        write('6x6: No data', align='left', font=('Arial', 12, 'normal'))
    goto(70, 10)
    if scores['8x8']:
        best_8x8 = min(scores['8x8'], key=lambda x: x['time'])
        write(f'8x8: {best_8x8["time"]:.1f}s {best_8x8["clicks"]} clicks', align='left', font=('Arial', 12, 'normal'))
    else:
        write('8x8: No data', align='left', font=('Arial', 12, 'normal'))
    
    # Instructions
    goto(0, -50)
    write('Click difficulty to start\nPress Space to pause during game', align='center', font=('Arial', 12, 'normal'))
    
    # Power-up instructions
    goto(0, -90)
    write('Power-ups: ?=Hint, -=Time -, L=Lock tiles, R=Reveal all', align='center', font=('Arial', 12, 'normal'))
    
    update()

# Handle menu click
def menu_click(x, y):
    """Handle menu click to select difficulty."""
    if -150 < x < 50 and 80 < y < 100:
        select_difficulty('4x4')
    elif -150 < x < 50 and 50 < y < 70:
        select_difficulty('6x6')
    elif -150 < x < 50 and 20 < y < 40:
        select_difficulty('8x8')
    
    draw_menu()

# Select difficulty
def select_difficulty(difficulty):
    """Select game difficulty and start game."""
    global current_difficulty
    current_difficulty = difficulty
    start_game()

# Start the game
def start_game():
    """Initialize and start the game with selected difficulty."""
    global game_state, powerups, locked_tiles
    
    # Reset game state
    diff = DIFFICULTIES[current_difficulty]
    tiles = list(range(diff['tiles'] // 2 - diff['powerups'])) * 2
    shuffle(tiles)
    
    # Add power-up tiles
    powerup_types = list(POWERUP_SYMBOLS.keys())
    for _ in range(diff['powerups']):
        tiles.append(choice(powerup_types))
    shuffle(tiles)
    
    game_state = {
        'running': True, 'paused': False, 'start_time': 0, 'elapsed_time': 0,
        'total_clicks': 0, 'valid_clicks': 0, 'paired': 0, 'mark': None,
        'hide': [True] * diff['tiles'], 'tiles': tiles
    }
    
    powerups = {'hint': 0, 'subtract_time': 0, 'lock': 0, 'reveal': 0}
    locked_tiles = []
    
    # Setup screen
    size = max(diff['rows'], diff['cols']) * 50 + 40
    setup(size, size, 370, 0)
    
    # Start countdown
    for i in range(3, 0, -1):
        clear()
        goto(0, 0)
        write(f'Starting in {i}...', align='center', font=('Arial', 30, 'bold'))
        update()
        ontimer(None, 1000)
    
    # Set game click handler
    onscreenclick(game_click)
    
    game_state['start_time'] = time.time()
    draw_game()

# Draw square
def square(x, y, size=50):
    """Draw a square at (x, y) with specified size."""
    up()
    goto(x, y)
    down()
    color('black', 'white')
    begin_fill()
    for _ in range(4):
        forward(size)
        left(90)
    end_fill()
    up()  # Prevent accidental line drawing

# Convert (x, y) to tile index
def index(x, y, size=50):
    """Convert screen coordinates to tile index."""
    diff = DIFFICULTIES[current_difficulty]
    # Calculate based on tile size and difficulty to ensure correct mapping
    col = int((x + diff['cols']*size//2) // size)
    row = int((-y + diff['rows']*size//2) // size)  # Negative y because turtle uses upwards as positive
    # Check if within bounds
    if 0 <= col < diff['cols'] and 0 <= row < diff['rows']:
        return row * diff['cols'] + col
    return -1

# Convert tile index to (x, y)
def xy(count, size=50):
    """Convert tile index to screen coordinates."""
    diff = DIFFICULTIES[current_difficulty]
    return (count % diff['cols']) * size - diff['cols']*size//2, -(count // diff['cols']) * size + diff['rows']*size//2

# Handle game click
def game_click(x, y):
    """Handle mouse click on game tiles."""
    if not game_state['running'] or game_state['paused']:
        return
    
    game_state['total_clicks'] += 1
    diff = DIFFICULTIES[current_difficulty]
    spot = index(x, y)
    
    if spot < 0 or spot >= diff['tiles'] or not game_state['hide'][spot]:
        return  # Invalid click
    
    if spot in locked_tiles:
        return  # Locked tile
    
    mark = game_state['mark']
    tiles = game_state['tiles']
    tile = tiles[spot]
    
    # Handle power-up
    if tile in POWERUP_SYMBOLS:
        powerups[tile] += 1
        game_state['hide'][spot] = False
        game_state['mark'] = None
        activate_powerup(tile)
        return
    
    # Handle regular tile
    if mark is None or mark == spot or tiles[mark] != tiles[spot]:
        game_state['mark'] = spot
    else:
        game_state['hide'][spot] = False
        game_state['hide'][mark] = False
        game_state['mark'] = None
        game_state['valid_clicks'] += 1
        game_state['paired'] += 1
        
        # Check for victory
        if game_state['paired'] == (diff['tiles'] // 2) - diff['powerups']:
            game_state['running'] = False
            game_state['elapsed_time'] = time.time() - game_state['start_time']
            scores[current_difficulty].append({
                'time': game_state['elapsed_time'],
                'clicks': game_state['total_clicks'],
                'valid_clicks': game_state['valid_clicks'],
                'powerups': sum(powerups.values()),
                'date': time.strftime('%Y-%m-%d %H:%M:%S')
            })
            save_scores()
            show_victory()

# Draw game interface
def draw_game():
    """Draw the game interface including tiles and stats."""
    if not game_state['running']:
        return
    
    clear()
    diff = DIFFICULTIES[current_difficulty]
    
    # Draw tiles
    for count in range(diff['tiles']):
        x, y = xy(count)
        if game_state['hide'][count]:
            square(x, y)
        else:
            # Draw eliminated tiles in light gray
            up()
            goto(x, y)
            down()
            color('black', '#cccccc')  # Medium gray background for better visibility of eliminated tiles
            begin_fill()
            for _ in range(4):
                forward(50)
                left(90)
            end_fill()
            up()
    
    # Draw marked tile
    mark = game_state['mark']
    if mark is not None and game_state['hide'][mark]:
        x, y = xy(mark)
        up()
        goto(x + 10, y + 5)
        color('black')
        tile = game_state['tiles'][mark]
        if tile in POWERUP_SYMBOLS:
            write(POWERUP_SYMBOLS[tile], font=('Arial', 24, 'normal'))
        else:
            write(tile, font=('Arial', 24, 'normal'))
    
    # Draw stats
    up()
    goto(-diff['cols']*25 + 20, diff['rows']*25 + 10)
    color('black')
    elapsed = time.time() - game_state['start_time'] if not game_state['paused'] else game_state['elapsed_time']
    write(f'Time: {elapsed:.1f}s | Clicks: {game_state["total_clicks"]} | Valid: {game_state["valid_clicks"]} | Progress: {game_state["paired"]}/{diff["tiles"]//2}', align='left', font=('Arial', 10, 'normal'))
    
    update()
    ontimer(draw_game, 100)

# Show victory screen
def show_victory():
    """Display victory screen with game statistics."""
    clear()
    diff = DIFFICULTIES[current_difficulty]
    
    goto(0, 50)
    color('black')
    write('VICTORY!', align='center', font=('Arial', 30, 'bold'))
    
    goto(0, 0)
    write(f'Time: {game_state["elapsed_time"]:.1f}s\nClicks: {game_state["total_clicks"]}\nValid Clicks: {game_state["valid_clicks"]}\nPowerups Used: {sum(powerups.values())}', align='center', font=('Arial', 14, 'normal'))
    
    goto(0, -50)
    write('Click anywhere to return to menu', align='center', font=('Arial', 12, 'normal'))
    
    update()
    onscreenclick(return_to_menu)

# Return to menu
def return_to_menu(x, y):
    """Return to main menu after game completion."""
    clear()
    size = max(DIFFICULTIES['8x8']['rows'], DIFFICULTIES['8x8']['cols']) * 50 + 40
    setup(size, size, 370, 0)
    draw_menu()
    onscreenclick(menu_click)

# Pause game
def pause_game():
    """Pause or resume the game."""
    if not game_state['running']:
        return
    
    game_state['paused'] = not game_state['paused']
    if game_state['paused']:
        game_state['elapsed_time'] = time.time() - game_state['start_time']
    else:
        game_state['start_time'] = time.time() - game_state['elapsed_time']
    
    # Draw pause overlay
    if game_state['paused']:
        clear()
        goto(0, 0)
        write('PAUSED\nPress Space to continue', align='center', font=('Arial', 30, 'bold'))
        update()

# Activate power-up
def activate_powerup(powerup_type):
    """Activate selected power-up."""
    print(f'Power-up activated: {powerup_type}')
    if powerup_type == 'hint':
        # Highlight 1 pair for 2 seconds
        diff = DIFFICULTIES[current_difficulty]
        tiles = game_state['tiles']
        hide = game_state['hide']
        
        # Find a hidden pair
        for i in range(diff['tiles']):
            if hide[i] and tiles[i] not in POWERUP_SYMBOLS:
                for j in range(i+1, diff['tiles']):
                    if hide[j] and tiles[j] == tiles[i]:
                        # Highlight the pair
                        x1, y1 = xy(i)
                        x2, y2 = xy(j)
                        
                        up()
                        goto(x1 + 5, y1 + 5)
                        color('red')
                        square(x1 + 5, y1 + 5, size=40)
                        goto(x2 + 5, y2 + 5)
                        square(x2 + 5, y2 + 5, size=40)
                        
                        update()
                        
                        # Hide after 2 seconds
                        ontimer(draw_game, 2000)
                        return
    elif powerup_type == 'subtract_time':
        print('Subtract Time: 5 seconds removed from your total time!')
        # Subtract 5 seconds from time
        game_state['start_time'] += 5
    elif powerup_type == 'lock':
        print('Lock: 3 random tiles will be locked for 5 seconds!')
        # Lock 3 random tiles for 5 seconds
        diff = DIFFICULTIES[current_difficulty]
        hide = game_state['hide']
        
        # Find 3 hidden tiles
        hidden_tiles = [i for i in range(diff['tiles']) if hide[i]]
        locked_tiles.extend(choice(hidden_tiles) for _ in range(min(3, len(hidden_tiles))))
        
        # Unlock after 5 seconds
        ontimer(unlock_tiles, 5000)
    elif powerup_type == 'reveal':
        print('Reveal: All tiles will be revealed for 1.5 seconds!')
        # Reveal all tiles for 1.5 seconds
        diff = DIFFICULTIES[current_difficulty]
        hide = game_state['hide']
        original_hide = hide.copy()
        
        # Reveal all tiles
        game_state['hide'] = [False] * diff['tiles']
        draw_game()
        
        # Hide again after 1.5 seconds
        ontimer(reset_hide, 1500, original_hide)

# Unlock tiles
def unlock_tiles():
    """Unlock all locked tiles."""
    global locked_tiles
    locked_tiles = []
    draw_game()

# Reset hide state
def reset_hide(original_hide):
    """Reset tile hide state to original."""
    game_state['hide'] = original_hide
    draw_game()

# Initialize the game
if __name__ == '__main__':
    screen = Screen()
    screen.title('Memory Game')
    screen.setup(420, 420, 370, 0)
    hideturtle()
    tracer(False)
    
    draw_menu()
    onscreenclick(menu_click)
    listen()
    onkey(pause_game, 'space')
    # Add keyboard shortcuts for difficulty
    onkey(lambda: select_difficulty('4x4'), '1')
    onkey(lambda: select_difficulty('6x6'), '2')
    onkey(lambda: select_difficulty('8x8'), '3')
    
    done()


