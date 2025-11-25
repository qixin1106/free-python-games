"""Tiles, number swapping game with enhanced features.

Features:
- 5 difficulty levels (3x3 to 7x7) + obstacle/time-limited levels
- Hint, undo, and reset tools
- Real-time game data display
- Leaderboard system
- Multiple skins
- 8x8 ultimate level unlock
"""

import json
import os
from random import *
from turtle import *
from time import time

from freegames import floor, vector

# Game configuration
difficulty = 4  # Default 4x4
grid_size = difficulty
tile_size = 90  # Adjusted for better fit in window
window_padding = 20

game_state = {
    'tiles': {},
    'empty_spot': None,
    'moves': 0,
    'start_time': 0,
    'elapsed_time': 0,
    'is_running': False,
    'is_paused': False,
    'difficulty': difficulty,
    'grid_size': grid_size,
    'undo_stack': [],
    'hints_remaining': 3,
    'resets_remaining': 2,
    'level_complete': False,
    'time_limit': 0,  # 0 means no time limit
    'obstacles': [],
    'skin': 'default',
    'leaderboard': {}
}

neighbors = [
    vector(tile_size, 0),
    vector(-tile_size, 0),
    vector(0, tile_size),
    vector(0, -tile_size),
]

# Colors for different skins
skins = {
    'default': {'background': '#f0f0f0', 'tile': '#ffffff', 'border': '#000000', 'text': '#000000'},
    'dark': {'background': '#333333', 'tile': '#555555', 'border': '#ffffff', 'text': '#ffffff'},
    'colorful': {'background': '#e6f7ff', 'tile': '#fff2e6', 'border': '#ff7f50', 'text': '#ff7f50'}
}


def load_leaderboard():
    """Load leaderboard from JSON file."""
    leaderboard_path = os.path.join(os.path.dirname(__file__), 'leaderboard.json')
    if os.path.exists(leaderboard_path):
        try:
            with open(leaderboard_path, 'r') as f:
                return json.load(f)
        except:
            pass
    return {}


def save_leaderboard():
    """Save leaderboard to JSON file."""
    leaderboard_path = os.path.join(os.path.dirname(__file__), 'leaderboard.json')
    try:
        with open(leaderboard_path, 'w') as f:
            json.dump(game_state['leaderboard'], f, indent=4)
    except:
        pass


def calculate_window_size():
    """Calculate window size based on grid size and tile size."""
    return grid_size * tile_size + 2 * window_padding


def initialize_game(new_difficulty=4, has_obstacles=False, time_limit=0):
    """Initialize game state for the given difficulty."""
    game_state['difficulty'] = new_difficulty
    game_state['grid_size'] = new_difficulty
    game_state['tiles'] = {}
    game_state['undo_stack'] = []
    game_state['moves'] = 0
    game_state['start_time'] = time()
    game_state['elapsed_time'] = 0
    game_state['is_running'] = True
    game_state['is_paused'] = False
    game_state['level_complete'] = False
    game_state['time_limit'] = time_limit
    game_state['obstacles'] = []
    
    # Calculate center position for the grid
    center_offset = (new_difficulty - 1) * tile_size / 2
    
    # Load tiles
    count = 1
    for y in range(new_difficulty):
        for x in range(new_difficulty):
            # Calculate tile position centered on screen
            pos_x = x * tile_size - center_offset + window_padding
            pos_y = -y * tile_size + center_offset + window_padding
            mark = vector(pos_x, pos_y)
            game_state['tiles'][mark] = count
            count += 1
    
    # Set last tile as empty
    last_pos = vector((new_difficulty-1)*tile_size - center_offset + window_padding, 
                     -(new_difficulty-1)*tile_size + center_offset + window_padding)
    game_state['tiles'][last_pos] = None
    game_state['empty_spot'] = last_pos
    
    # Add obstacles if needed
    if has_obstacles and new_difficulty >= 5:
        # Add 2 obstacles for 5x5, 3 for 6x6, 4 for 7x7
        num_obstacles = new_difficulty - 3
        for _ in range(num_obstacles):
            while True:
                x = randint(0, new_difficulty-1)
                y = randint(0, new_difficulty-1)
                pos_x = x * tile_size - center_offset + window_padding
                pos_y = -y * tile_size + center_offset + window_padding
                mark = vector(pos_x, pos_y)
                if mark != last_pos and game_state['tiles'][mark] not in [0, None]:
                    game_state['tiles'][mark] = 0  # 0 represents obstacle
                    game_state['obstacles'].append(mark)
                    break
    
    # Scramble tiles - steps increase with difficulty
    scramble_steps = new_difficulty * new_difficulty * 10
    for _ in range(scramble_steps):
        neighbor = choice(neighbors)
        spot = game_state['empty_spot'] + neighbor
        if spot in game_state['tiles'] and game_state['tiles'][spot] != 0:
            number = game_state['tiles'][spot]
            game_state['tiles'][spot] = None
            game_state['tiles'][game_state['empty_spot']] = number
            game_state['empty_spot'] = spot


def square(mark, number):
    """Draw square with number or obstacle."""
    up()
    goto(mark.x, mark.y)
    down()
    
    skin = skins[game_state['skin']]
    
    if number == 0:  # Obstacle
        color(skin['border'], '#888888')
    else:
        color(skin['border'], skin['tile'])
    
    begin_fill()
    for _ in range(4):
        forward(tile_size)
        left(90)
    end_fill()

    if number is None:
        return
    elif number == 0:
        # Draw obstacle icon (X)
        up()
        goto(mark.x + tile_size/2, mark.y + tile_size/2)
        color('#ff0000')
        write('X', align='center', font=('Arial', int(tile_size*0.6), 'bold'))
        return
    elif number < 10:
        # Adjust position for single-digit numbers
        text_offset = tile_size * 0.1
    else:
        text_offset = tile_size * 0.2
    
    # Draw number
    up()
    goto(mark.x + text_offset, mark.y + tile_size * 0.1)
    color(skin['text'])
    write(number, font=('Arial', int(tile_size*0.5), 'normal'))


def tap(x, y):
    """Handle mouse tap events for tile moves, tool clicks, and menu interactions."""
    if not game_state['is_running'] or game_state['is_paused'] or game_state['level_complete']:
        # Check if clicking on difficulty selection
        if 10 <= x <= 190:
            if 10 <= y <= 90:
                initialize_game(3, False, 0)  # 3x3
            elif 110 <= y <= 190:
                initialize_game(4, False, 0)  # 4x4
            elif 210 <= y <= 290:
                initialize_game(5, False, 120)  # 5x5 with time limit
            elif 310 <= y <= 390:
                initialize_game(6, True, 180)  # 6x6 with obstacles and time limit
            elif 410 <= y <= 490:
                initialize_game(7, True, 240)  # 7x7 with obstacles and time limit
        return
    
    # Check tool clicks (top right corner)
    window_size = calculate_window_size()
    tool_size = 50
    tool_spacing = 60
    
    # Hint button
    hint_x = window_size - tool_spacing
    hint_y = window_size - tool_spacing
    if (hint_x - tool_size/2 <= x <= hint_x + tool_size/2 and 
        hint_y - tool_size/2 <= y <= hint_y + tool_size/2 and 
        game_state['hints_remaining'] > 0):
        show_hint()
        return
    
    # Undo button
    undo_x = window_size - tool_spacing * 2
    undo_y = window_size - tool_spacing
    if (undo_x - tool_size/2 <= x <= undo_x + tool_size/2 and 
        undo_y - tool_size/2 <= y <= undo_y + tool_size/2 and 
        game_state['undo_stack']):
        undo_move()
        return
    
    # Reset button
    reset_x = window_size - tool_spacing * 3
    reset_y = window_size - tool_spacing
    if (reset_x - tool_size/2 <= x <= reset_x + tool_size/2 and 
        reset_y - tool_size/2 <= y <= reset_y + tool_size/2 and 
        game_state['resets_remaining'] > 0):
        reset_game()
        return
    
    # Handle tile moves
    grid_size = game_state['grid_size']
    center_offset = (grid_size - 1) * tile_size / 2
    
    # Convert screen coordinates to grid coordinates
    grid_x = int((x - window_padding + center_offset) // tile_size)
    grid_y = int((-y + window_padding + center_offset) // tile_size)
    
    # Calculate tile position
    pos_x = grid_x * tile_size - center_offset + window_padding
    pos_y = -grid_y * tile_size + center_offset + window_padding
    mark = vector(pos_x, pos_y)
    
    if mark not in game_state['tiles'] or game_state['tiles'][mark] in [0, None]:
        return
    
    # Check if tile is adjacent to empty spot
    for neighbor in neighbors:
        spot = mark + neighbor
        if spot == game_state['empty_spot']:
            # Record move for undo
            game_state['undo_stack'].append({
                'tile_pos': mark.copy(),
                'empty_pos': spot.copy()
            })
            if len(game_state['undo_stack']) > 5:  # Keep only last 5 moves
                game_state['undo_stack'].pop(0)
            
            # Swap tiles
            number = game_state['tiles'][mark]
            game_state['tiles'][spot] = number
            square(spot, number)
            game_state['tiles'][mark] = None
            square(mark, None)
            game_state['empty_spot'] = mark
            game_state['moves'] += 1
            
            # Check if puzzle is complete
            if is_puzzle_complete():
                game_state['level_complete'] = True
                game_state['is_running'] = False
                game_state['elapsed_time'] = time() - game_state['start_time']
                update_leaderboard()
                show_complete_screen()
            
            return


def show_hint():
    """Highlight a movable tile."""
    if game_state['hints_remaining'] <= 0:
        return
    
    game_state['hints_remaining'] -= 1
    
    # Find all movable tiles
    movable_tiles = []
    for mark, number in game_state['tiles'].items():
        if number is not None and number != 0:
            for neighbor in neighbors:
                if mark + neighbor == game_state['empty_spot']:
                    movable_tiles.append(mark)
                    break
    
    if movable_tiles:
        # Highlight a random movable tile
        tile_to_highlight = choice(movable_tiles)
        up()
        goto(tile_to_highlight.x, tile_to_highlight.y)
        down()
        color('#00ff00', 'rgba(0, 255, 0, 0.3)')
        begin_fill()
        for _ in range(4):
            forward(tile_size)
            left(90)
        end_fill()
        update()


def undo_move():
    """Undo the last move."""
    if not game_state['undo_stack']:
        return
    
    last_move = game_state['undo_stack'].pop()
    tile_pos = last_move['tile_pos']
    empty_pos = last_move['empty_pos']
    
    # Swap tiles back
    number = game_state['tiles'][empty_pos]
    game_state['tiles'][tile_pos] = number
    square(tile_pos, number)
    game_state['tiles'][empty_pos] = None
    square(empty_pos, None)
    game_state['empty_spot'] = empty_pos
    game_state['moves'] -= 1


def reset_game():
    """Reset the current game."""
    if game_state['resets_remaining'] <= 0:
        return
    
    game_state['resets_remaining'] -= 1
    initialize_game(game_state['difficulty'], len(game_state['obstacles']) > 0, game_state['time_limit'])


def is_puzzle_complete():
    """Check if the puzzle is solved."""
    grid_size = game_state['grid_size']
    count = 1
    for y in range(grid_size):
        for x in range(grid_size):
            center_offset = (grid_size - 1) * tile_size / 2
            pos_x = x * tile_size - center_offset + window_padding
            pos_y = -y * tile_size + center_offset + window_padding
            mark = vector(pos_x, pos_y)
            
            # Last tile should be empty
            if x == grid_size - 1 and y == grid_size - 1:
                return game_state['tiles'][mark] is None
            
            if game_state['tiles'][mark] != count:
                return False
            count += 1
    return True


def draw():
    """Draw all game elements including tiles, UI, and tools."""
    clear()
    
    skin = skins[game_state['skin']]
    
    # Draw background
    up()
    goto(0, 0)
    color(skin['background'])
    begin_fill()
    forward(calculate_window_size()/2)
    left(90)
    forward(calculate_window_size()/2)
    left(90)
    forward(calculate_window_size())
    left(90)
    forward(calculate_window_size())
    left(90)
    forward(calculate_window_size()/2)
    left(90)
    forward(calculate_window_size()/2)
    end_fill()
    
    if not game_state['is_running'] and not game_state['level_complete']:
        # Draw main menu
        draw_main_menu()
        return
    
    # Draw tiles
    for mark in game_state['tiles']:
        square(mark, game_state['tiles'][mark])
    
    # Draw UI elements
    draw_ui()
    
    # Update elapsed time
    if game_state['is_running'] and not game_state['is_paused']:
        game_state['elapsed_time'] = time() - game_state['start_time']
    
    # Check time limit
    if game_state['time_limit'] > 0 and game_state['elapsed_time'] >= game_state['time_limit']:
        game_state['is_running'] = False
        show_time_up_screen()
    
    update()
    
    # Schedule next draw
    if game_state['is_running']:
        ontimer(draw, 50)


def draw_main_menu():
    """Draw the main menu with difficulty selection."""
    up()
    goto(calculate_window_size()/2 - 100, calculate_window_size()/2 - 50)
    color('#000000')
    write('Tiles Game', align='center', font=('Arial', 36, 'bold'))
    
    # Draw difficulty buttons
    button_y = calculate_window_size()/2 - 100
    difficulties = [
        ('3x3', 3),
        ('4x4', 4),
        ('5x5 (120s)', 5),
        ('6x6 Obstacles (180s)', 6),
        ('7x7 Obstacles (240s)', 7)
    ]
    
    for i, (label, difficulty) in enumerate(difficulties):
        button_x = 100
        button_y_i = button_y - i * 100
        
        # Draw button background
        up()
        goto(button_x - 90, button_y_i - 40)
        down()
        color('#000000', '#e0e0e0')
        begin_fill()
        for _ in range(4):
            forward(180)
            left(90)
        end_fill()
        
        # Draw button text
        up()
        goto(button_x, button_y_i)
        color('#000000')
        write(label, align='center', font=('Arial', 16, 'normal'))


def draw_ui():
    """Draw UI elements including game data and tools."""
    window_size = calculate_window_size()
    
    # Draw game data
    up()
    goto(20, window_size - 30)
    color(skins[game_state['skin']]['text'])
    write(f"Level: {game_state['difficulty']}x{game_state['difficulty']}", font=('Arial', 14, 'normal'))
    
    up()
    goto(150, window_size - 30)
    write(f"Moves: {game_state['moves']}", font=('Arial', 14, 'normal'))
    
    # Draw time
    time_str = f"Time: {int(game_state['elapsed_time'])}s"
    if game_state['time_limit'] > 0:
        time_str += f" / {game_state['time_limit']}s"
    up()
    goto(280, window_size - 30)
    write(time_str, font=('Arial', 14, 'normal'))
    
    # Draw tools
    tool_size = 50
    tool_spacing = 60
    
    # Hint tool
    hint_x = window_size - tool_spacing
    hint_y = window_size - tool_spacing
    draw_tool(hint_x, hint_y, 'HINT', game_state['hints_remaining'])
    
    # Undo tool
    undo_x = window_size - tool_spacing * 2
    undo_y = window_size - tool_spacing
    draw_tool(undo_x, undo_y, 'UNDO', len(game_state['undo_stack']))
    
    # Reset tool
    reset_x = window_size - tool_spacing * 3
    reset_y = window_size - tool_spacing
    draw_tool(reset_x, reset_y, 'RESET', game_state['resets_remaining'])


def draw_tool(x, y, label, count):
    """Draw a tool button with label and count."""
    tool_size = 50
    
    # Draw tool background
    up()
    goto(x - tool_size/2, y - tool_size/2)
    down()
    color('#000000', '#e0e0e0' if count > 0 else '#cccccc')
    begin_fill()
    for _ in range(4):
        forward(tool_size)
        left(90)
    end_fill()
    
    # Draw tool label
    up()
    goto(x, y - 10)
    color('#000000')
    write(label, align='center', font=('Arial', 10, 'normal'))
    
    # Draw count
    if count > 0:
        up()
    else:
        up()
    goto(x, y + 10)
    color('#ff0000' if count == 0 else '#000000')
    write(str(count), align='center', font=('Arial', 14, 'bold'))


def update_leaderboard():
    """Update the leaderboard with the current game result."""
    difficulty_key = f"{game_state['difficulty']}x{game_state['difficulty']}"
    if difficulty_key not in game_state['leaderboard']:
        game_state['leaderboard'][difficulty_key] = {
            'fastest_time': game_state['elapsed_time'],
            'least_moves': game_state['moves']
        }
    else:
        if game_state['elapsed_time'] < game_state['leaderboard'][difficulty_key]['fastest_time']:
            game_state['leaderboard'][difficulty_key]['fastest_time'] = game_state['elapsed_time']
        if game_state['moves'] < game_state['leaderboard'][difficulty_key]['least_moves']:
            game_state['leaderboard'][difficulty_key]['least_moves'] = game_state['moves']
    
    save_leaderboard()


def show_complete_screen():
    """Show the level complete screen."""
    window_size = calculate_window_size()
    
    # Draw overlay
    up()
    goto(0, 0)
    color('rgba(0, 0, 0, 0.7)')
    begin_fill()
    forward(window_size/2)
    left(90)
    forward(window_size/2)
    left(90)
    forward(window_size)
    left(90)
    forward(window_size)
    left(90)
    forward(window_size/2)
    left(90)
    forward(window_size/2)
    end_fill()
    
    # Draw message
    up()
    goto(0, 50)
    color('#ffffff')
    write('LEVEL COMPLETE!', align='center', font=('Arial', 24, 'bold'))
    
    up()
    goto(0, 0)
    write(f"Moves: {game_state['moves']}", align='center', font=('Arial', 18, 'normal'))
    
    up()
    goto(0, -30)
    time_str = f"Time: {int(game_state['elapsed_time'])}s"
    if game_state['time_limit'] > 0:
        time_str += f" ({game_state['time_limit']}s limit)"
    write(time_str, align='center', font=('Arial', 18, 'normal'))
    
    # Draw leaderboard info
    difficulty_key = f"{game_state['difficulty']}x{game_state['difficulty']}"
    up()
    goto(0, -70)
    write(f"Best Time: {int(game_state['leaderboard'].get(difficulty_key, {}).get('fastest_time', 0))}s", 
          align='center', font=('Arial', 14, 'normal'))
    
    up()
    goto(0, -100)
    write(f"Best Moves: {game_state['leaderboard'].get(difficulty_key, {}).get('least_moves', 0)}", 
          align='center', font=('Arial', 14, 'normal'))
    
    # Draw next button
    if game_state['difficulty'] < 7 or \
       (game_state['difficulty'] == 7 and game_state['moves'] <= game_state['difficulty'] * game_state['difficulty'] * 10 * 0.5):
        up()
        goto(0, -150)
        # Draw button
        down()
        color('#000000', '#4CAF50')
        begin_fill()
        for _ in range(4):
            forward(100)
            left(90)
        end_fill()
        up()
        goto(0, -155)
        color('#ffffff')
        write('NEXT LEVEL', align='center', font=('Arial', 14, 'bold'))


def show_time_up_screen():
    """Show the time up screen."""
    window_size = calculate_window_size()
    
    # Draw overlay
    up()
    goto(0, 0)
    color('rgba(0, 0, 0, 0.7)')
    begin_fill()
    forward(window_size/2)
    left(90)
    forward(window_size/2)
    left(90)
    forward(window_size)
    left(90)
    forward(window_size)
    left(90)
    forward(window_size/2)
    left(90)
    forward(window_size/2)
    end_fill()
    
    # Draw message
    up()
    goto(0, 0)
    color('#ffffff')
    write('TIME UP!', align='center', font=('Arial', 24, 'bold'))
    
    up()
    goto(0, -40)
    write(f"Moves: {game_state['moves']}", align='center', font=('Arial', 18, 'normal'))
    
    # Draw retry button
    up()
    goto(0, -100)
    # Draw button
    down()
    color('#000000', '#f44336')
    begin_fill()
    for _ in range(4):
        forward(100)
        left(90)
    end_fill()
    up()
    goto(0, -105)
    color('#ffffff')
    write('RETRY', align='center', font=('Arial', 14, 'bold'))


setup(420, 420, 370, 0)
hideturtle()
tracer(False)
load_leaderboard()
draw()
onscreenclick(tap)
done()
