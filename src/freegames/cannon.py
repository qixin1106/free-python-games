"""Cannon, hitting targets with projectiles.

Exercises

1. Keep score by counting target hits.
2. Vary the effect of gravity.
3. Apply gravity to the targets.
4. Change the speed of the ball.
"""

from random import randrange, choice
import math
from turtle import *
from time import time

from freegames import vector

# Game state variables
balls = []
ball_speed = []
targets = []
score = 0
last_shot_time = 0
active_items = []
active_weapon = "default"

class Enemy:
    """Class to store enemy information."""
    def __init__(self, x, y):
        self.pos = vector(x, y)
        self.type = "basic"
        self.color = "blue"
        self.item = None

# Item constants
ITEMS = ["S", "M", "L", "F", "R", "B"]
ITEM_PROBABILITY = 0.2  # 20% chance for special enemy

# Weapon modes
WEAPON_MODES = {"default", "S", "M", "L"}
STACKING_ITEMS = {"R"}


def tap(x, y):
    """Respond to screen tap."""
    # Check if there are any active balls (only allow firing if no balls are active)
    has_active_balls = any(inside(ball) for ball in balls)
    if not has_active_balls:
        if active_weapon == "M":
            # Machine gun mode - fire 3 shots with 0.2s interval
            current_time = time()
            if current_time - last_shot_time > 0.2:
                fire_shot(x, y)
                last_shot_time = current_time
        else:
            fire_shot(x, y)


def fire_shot(x, y):
    """Fire a shot based on current weapon mode."""
    global balls, ball_speed
    
    if active_weapon == "S":
        # Shotgun mode - fire 5 shots in a wider fan shape
        angle_offset = [-0.6, -0.3, 0, 0.3, 0.6]
        for offset in angle_offset:
            new_ball = vector(-199, -199)
            # Calculate speed based on mouse position
            dx = x + 200  # Distance from cannon to target x
            dy = y + 200  # Distance from cannon to target y
            speed_magnitude = ((dx ** 2 + dy ** 2) ** 0.5) / 25  # Base speed magnitude
            # Calculate angle and apply offset
            angle = math.atan2(dy, dx)
            new_speed_x = speed_magnitude * math.cos(angle + offset)
            new_speed_y = speed_magnitude * math.sin(angle + offset)
            new_speed = vector(new_speed_x, new_speed_y)
            # Apply R item effect if active
            if "R" in active_items:
                new_speed *= 2
            balls.append(new_ball)
            ball_speed.append(new_speed)
    else:
        # Default, L, or single shot modes
        new_ball = vector(-199, -199)
        # Calculate speed based on mouse position
        dx = x + 200  # Distance from cannon to target x
        dy = y + 200  # Distance from cannon to target y
        speed_magnitude = ((dx ** 2 + dy ** 2) ** 0.5) / 25  # Base speed magnitude
        
        if active_weapon == "L":
            # Laser mode - calculate straight trajectory
            angle = math.atan2(dy, dx)
            new_speed_x = speed_magnitude * math.cos(angle)
            new_speed_y = speed_magnitude * math.sin(angle)
        else:
            # Default mode - use parabolic trajectory
            new_speed_x = dx / 25
            new_speed_y = dy / 25
        
        new_speed = vector(new_speed_x, new_speed_y)
        # Apply R item effect if active
        if "R" in active_items:
            new_speed *= 2
        balls.append(new_ball)
        ball_speed.append(new_speed)


def inside(xy):
    """Return True if xy within screen."""
    return -200 < xy.x < 200 and -200 < xy.y < 200


def draw():
    """Draw balls and targets."""
    clear()

    # Draw targets
    for target in targets:
        goto(target.pos.x, target.pos.y)
        dot(20, target.color)
        if target.type == "special":
            # Draw letter marker on special enemies
            write(target.item, align="center", font=("Arial", 12, "bold"))

    # Draw balls
    ball_size = 6
    if "F" in active_items:
        ball_size = 30  # 5x original size
    for ball in balls:
        if inside(ball):
            goto(ball.x, ball.y)
            dot(ball_size, 'red')

    # Draw score and active items
    goto(160, 180)
    write(f"得分: {score}", align="center", font=("Arial", 12, "normal"))
    goto(160, 160)
    if active_items:
        write(f"道具: {'+'.join(active_items)}", align="center", font=("Arial", 12, "normal"))
    else:
        write("道具: 默认", align="center", font=("Arial", 12, "normal"))

    update()


def activate_item(item):
    """Activate the effect of the collected item."""
    global active_weapon, active_items
    
    if item == "B":
        # B item - clear screen effect (immediate)
        global targets, score
        score += len(targets)
        targets.clear()
    elif item in STACKING_ITEMS:
        # Stacking items - add to active items without replacing weapon mode
        if item not in active_items:
            active_items.append(item)
    else:
        # Weapon items - replace weapon mode and update active items
        active_weapon = item
        # Update active items list (remove old weapon mode if exists)
        active_items = [i for i in active_items if i not in WEAPON_MODES]
        active_items.append(item)


def game_over():
    """Handle game over state."""
    clear()
    goto(0, 20)
    write("游戏结束！", align="center", font=("Arial", 24, "bold"))
    goto(0, -10)
    write(f"最终得分: {score}", align="center", font=("Arial", 16, "normal"))
    goto(0, -40)
    write("按R键重新开始", align="center", font=("Arial", 14, "normal"))
    update()


def restart_game():
    """Restart the game with reset state."""
    global score, active_weapon, active_items, balls, ball_speed, targets
    score = 0
    active_weapon = "default"
    active_items = []
    balls = []
    ball_speed = []
    targets = []
    # Hide game over message and start new game
    clear()
    move()


def move():
    """Move balls and targets."""
    global score, active_weapon, active_items, balls, ball_speed
    
    # Spawn new targets
    if randrange(40) == 0:
        y = randrange(-150, 150)
        enemy = Enemy(200, y)
        # Determine if this is a basic or special enemy
        if randrange(100) >= 80:
            enemy.type = "special"
            enemy.color = "red"
            enemy.item = choice(ITEMS)
        targets.append(enemy)

    # Move targets
    for target in targets:
        target.pos.x -= 0.5

    # Move balls
    new_balls = []
    new_speeds = []
    for i, ball in enumerate(balls):
        if inside(ball):
            # Apply gravity unless L item is active
            if active_weapon != "L":
                ball_speed[i].y -= 0.35
            ball.move(ball_speed[i])
            new_balls.append(ball)
            new_speeds.append(ball_speed[i])
    balls = new_balls
    ball_speed = new_speeds

    # Check for collisions
    dupe_targets = targets.copy()
    targets.clear()
    
    for target in dupe_targets:
        hit = False
        for i, ball in enumerate(balls):
            # Calculate collision distance based on ball size
            collision_distance = 13
            if "F" in active_items:
                collision_distance = 30
            
            if abs(target.pos - ball) < collision_distance:
                hit = True
                score += 1
                # Activate item if special enemy
                if target.type == "special":
                    activate_item(target.item)
                break
        
        if not hit:
            targets.append(target)
    
    draw()

    # Check for game over (enemy escaped)
    for target in targets:
        if not inside(target.pos):
            game_over()
            return

    ontimer(move, 50)


setup(420, 420, 370, 0)
hideturtle()
up()
tracer(False)
onscreenclick(tap)
onkeypress(restart_game, "r")
listen()
move()
done()
