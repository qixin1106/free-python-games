"""Snake, classic arcade game.

Modified with new features:
1. Main menu interface
2. Game over interface
3. Scoring system
4. High score local save
5. Increasing game speed
6. Special foods with various effects
"""

from random import randrange, choice
from turtle import *
import json
import time

from freegames import square, vector

# Game states
MENU = 'menu'
PLAYING = 'playing'
GAME_OVER = 'game_over'

# Food types
FOOD_TYPES = [
    {'color': 'red', 'points': 10, 'effect': None, 'probability': 0.7},
    {'color': 'blue', 'points': 10, 'effect': 'shorten', 'probability': 0.15},
    {'color': 'green', 'points': 10, 'effect': 'speed', 'probability': 0.15},
    {'color': 'gold', 'points': 10, 'effect': 'double_points', 'probability': 0.15},
    {'color': 'purple', 'points': 10, 'effect': 'wall_pass', 'probability': 0.15},
]

# Adjust probabilities to sum to 1
total_prob = sum(food['probability'] for food in FOOD_TYPES)
for food in FOOD_TYPES:
    food['probability'] /= total_prob

# Global variables

score = 0
high_score = 0
game_state = MENU
speed = 100  # milliseconds
food_effects = {}
high_score_file = 'snake_high_score.json'

food = vector(0, 0)
snake = [vector(10, 0)]
aim = vector(0, -10)
current_food_type = {'color': 'red', 'points': 10, 'effect': None}


def load_high_score():
    """Load high score from file."""
    global high_score
    try:
        with open(high_score_file, 'r') as f:
            data = json.load(f)
            high_score = data.get('high_score', 0)
    except FileNotFoundError:
        high_score = 0


def save_high_score():
    """Save high score to file."""
    global high_score
    if score > high_score:
        high_score = score
        with open(high_score_file, 'w') as f:
            json.dump({'high_score': high_score}, f)


def select_food_type():
    """Select a random food type based on probabilities."""
    rand = randrange(0, 1000) / 1000
    cumulative_prob = 0
    for food_type in FOOD_TYPES:
        cumulative_prob += food_type['probability']
        if rand <= cumulative_prob:
            return food_type
    return FOOD_TYPES[0]  # Fallback


def start_game():
    """Start a new game."""
    global game_state, score, speed, snake, aim, food, current_food_type, food_effects
    game_state = PLAYING
    score = 0
    speed = 100
    snake = [vector(10, 0)]
    aim = vector(0, -10)
    food.x = randrange(-15, 15) * 10
    food.y = randrange(-15, 15) * 10
    current_food_type = select_food_type()
    food_effects = {}


def reset_game():
    """Reset the game to menu state."""
    global game_state
    game_state = MENU


def on_key_release(key):
    """Handle key presses based on game state."""
    global game_state, aim
    if game_state == MENU:
        start_game()
    elif game_state == GAME_OVER:
        if key.lower() == 'r':
            start_game()
        elif key.lower() == 'q':
            bye()
    else:
        # Handle direction keys, prevent 180-degree turns
        if key == 'Right' and aim.x != -10:
            change(10, 0)
        elif key == 'Left' and aim.x != 10:
            change(-10, 0)
        elif key == 'Up' and aim.y != -10:
            change(0, 10)
        elif key == 'Down' and aim.y != 10:
            change(0, -10)


def change(x, y):
    """Change snake direction."""
    aim.x = x
    aim.y = y


def inside(head):
    """Return True if head inside boundaries or wall pass is active."""
    if 'wall_pass' in food_effects:
        return True
    return -200 < head.x < 190 and -200 < head.y < 190


def draw_menu():
    """Draw the main menu."""
    clear()
    penup()
    goto(0, 50)
    pendown()
    write('Snake Game', align='center', font=('Courier', 24, 'bold'))
    penup()
    goto(0, -20)
    pendown()
    write('Press any key to start', align='center', font=('Courier', 16, 'normal'))
    penup()
    goto(0, -50)
    pendown()
    write(f'High Score: {high_score}', align='center', font=('Courier', 16, 'normal'))
    update()


def draw_game_over():
    """Draw the game over screen."""
    clear()
    penup()
    goto(0, 50)
    pendown()
    write('You Died', align='center', font=('Courier', 24, 'bold'))
    penup()
    goto(0, -20)
    pendown()
    write(f'Your Score: {score}', align='center', font=('Courier', 16, 'normal'))
    penup()
    goto(0, -50)
    pendown()
    write(f'High Score: {high_score}', align='center', font=('Courier', 16, 'normal'))
    penup()
    goto(0, -80)
    pendown()
    write('Press R to play again, Q to quit', align='center', font=('Courier', 16, 'normal'))
    update()


def move():
    """Move snake forward one segment."""
    global score, speed, game_state, current_food_type, aim

    # Handle menu and game over
    if game_state == MENU:
        draw_menu()
    elif game_state == GAME_OVER:
        draw_game_over()
    else:
        # Clear screen before drawing game
        clear()
        # Handle food effects
        current_time = time.time()
        effects_to_remove = []
        for effect, end_time in food_effects.items():
            if current_time >= end_time:
                effects_to_remove.append(effect)
                if effect == 'speed':
                    speed = min(speed + 50, 100)  # Reset to original speed
        for effect in effects_to_remove:
            del food_effects[effect]

        head = snake[-1].copy()
        head.move(aim)

        # Handle wall pass
        if 'wall_pass' in food_effects:
            if head.x >= 200:
                head.x = -190
            elif head.x <= -200:
                head.x = 190
            if head.y >= 200:
                head.y = -190
            elif head.y <= -200:
                head.y = 190

        if not inside(head) or head in snake:
            save_high_score()
            game_state = GAME_OVER
            ontimer(move, speed)
            return

        snake.append(head)

        if head == food:
            # Calculate points
            points = current_food_type['points']
            if 'double_points' in food_effects:
                points *= 2
            score += points

            # Handle food effects
            if current_food_type['effect']:
                if current_food_type['effect'] == 'shorten':
                    if len(snake) > 3:
                        snake.pop(0)
                        snake.pop(0)
                elif current_food_type['effect'] == 'speed':
                    speed = max(speed - 50, 10)  # Max speed is 10ms
                    food_effects['speed'] = time.time() + 2
                elif current_food_type['effect'] == 'double_points':
                    food_effects['double_points'] = time.time() + 5
                elif current_food_type['effect'] == 'wall_pass':
                    food_effects['wall_pass'] = time.time() + 5

            # Increase speed every 5 foods
            if (score // 10) % 5 == 0 and speed > 10:
                speed = max(speed - 1, 10)

            # Generate new food
            food.x = randrange(-15, 15) * 10
            food.y = randrange(-15, 15) * 10
            current_food_type = select_food_type()
        else:
            snake.pop(0)

        # Draw snake
        for body in snake:
            square(body.x, body.y, 9, 'black')

        # Draw food
        square(food.x, food.y, 9, current_food_type['color'])

        # Draw score
        penup()
        goto(-190, 190)
        pendown()
        write(f'Score: {score}', align='left', font=('Courier', 12, 'normal'))
        penup()
        goto(100, 190)
        pendown()
        write(f'High Score: {high_score}', align='right', font=('Courier', 12, 'normal'))

        # Draw active effects
        y_pos = 170
        if 'double_points' in food_effects:
            penup()
            goto(-190, y_pos)
            pendown()
            write('Double Points!', align='left', font=('Courier', 10, 'normal'))
            y_pos -= 15
        if 'wall_pass' in food_effects:
            penup()
            goto(-190, y_pos)
            pendown()
            write('Wall Pass!', align='left', font=('Courier', 10, 'normal'))
            y_pos -= 15
        if 'speed' in food_effects:
            penup()
            goto(-190, y_pos)
            pendown()
            write('Speed Boost!', align='left', font=('Courier', 10, 'normal'))
            y_pos -= 15

        update()
        ontimer(move, speed)


setup(420, 420, 370, 0)
hideturtle()
tracer(False)
load_high_score()
# Set up key bindings for all printable characters
def handle_key(key):
    on_key_release(key)

# Bind all letter keys
for letter in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ':
    onkey(lambda k=letter: handle_key(k), letter)

# Bind all number keys
for num in '0123456789':
    onkey(lambda k=num: handle_key(k), num)

# Bind special keys
onkey(lambda: handle_key('Right'), 'Right')
onkey(lambda: handle_key('Left'), 'Left')
onkey(lambda: handle_key('Up'), 'Up')
onkey(lambda: handle_key('Down'), 'Down')
onkey(lambda: handle_key('Space'), 'space')
onkey(lambda: handle_key('Return'), 'Return')
onkey(lambda: handle_key('Escape'), 'Escape')

listen()
move()
done()
