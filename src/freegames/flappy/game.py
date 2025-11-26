import math
from random import randrange
from turtle import *
from time import time
from freegames import vector
from .config import *

class FlappyGame:
    def __init__(self):
        # Game state
        self.state = GAME_STATES[0]  # Start with menu
        self.difficulty = 'medium'  # Default difficulty
        self.difficulty_level = 1
        self.score = 0
        self.combo = 0
        self.lives = INITIAL_LIVES
        self.start_time = 0
        self.end_time = 0
        
        # Bird state
        self.bird = vector(0, 0)
        self.jump_force = INITIAL_JUMP_FORCE
        self.tap_start_time = 0
        
        # Obstacles
        self.obstacles = []
        self.obstacle_speed = DIFFICULTY_SETTINGS[self.difficulty]['obstacle_speed']
        self.obstacle_frequency = DIFFICULTY_SETTINGS[self.difficulty]['obstacle_frequency']
        self.obstacle_size = DIFFICULTY_SETTINGS[self.difficulty]['obstacle_size']
        self.gravity = DIFFICULTY_SETTINGS[self.difficulty]['gravity']
        
        # UI settings
        self.text_size = TEXT_SIZE
        self.text_color = TEXT_COLOR
        
        # Setup screen
        setup(SCREEN_WIDTH, SCREEN_HEIGHT, 370, 0)
        hideturtle()
        up()
        tracer(False)
        
        # Event listeners
        onscreenclick(self.handle_click)
        onkeypress(self.handle_space, 'space')
        listen()
        
    def handle_click(self, x, y):
        if self.state == 'menu':
            # Handle menu clicks
            if x > -100 and x < 100:
                if y > 50 and y < 100:
                    self.difficulty = 'easy'
                    self.start_game()
                elif y > -10 and y < 40:
                    self.difficulty = 'medium'
                    self.start_game()
                elif y > -70 and y < -20:
                    self.difficulty = 'hard'
                    self.start_game()
        elif self.state == 'game_over':
            # Handle game over clicks
            if x > -100 and x < 100:
                if y > -40 and y < 20:
                    self.restart_game()  # Replay same difficulty
                elif y > -110 and y < -50:
                    self.state = 'menu'  # Return to main menu
                    self.draw_menu()  # Update UI to show main menu
        elif self.state == 'playing':
            self.tap_start_time = time()
            self.bird.y += MIN_JUMP_FORCE
            
    def handle_space(self):
        if self.state == 'playing':
            self.tap_start_time = time()
            self.bird.y += MIN_JUMP_FORCE
            
    def update_jump_force(self):
        if self.tap_start_time > 0:
            tap_duration = time() - self.tap_start_time
            if tap_duration > 0.3:
                self.bird.y += (INITIAL_JUMP_FORCE - MIN_JUMP_FORCE)
            self.tap_start_time = 0
            
    def start_game(self):
        # Initialize game with selected difficulty
        self.state = 'playing'
        self.difficulty_level = 1
        self.score = 0
        self.combo = 0
        self.lives = INITIAL_LIVES
        self.bird = vector(0, 0)
        self.obstacles.clear()
        self.obstacle_speed = DIFFICULTY_SETTINGS[self.difficulty]['obstacle_speed']
        self.obstacle_frequency = DIFFICULTY_SETTINGS[self.difficulty]['obstacle_frequency']
        self.obstacle_size = DIFFICULTY_SETTINGS[self.difficulty]['obstacle_size']
        self.gravity = DIFFICULTY_SETTINGS[self.difficulty]['gravity']
        self.start_time = time()
        self.game_loop()
        
    def restart_game(self):
        # Restart with same difficulty
        self.start_game()
        
    def game_over(self):
        self.state = 'game_over'
        self.end_time = time()
        
    def inside(self, point):
        return -SCREEN_WIDTH//2 + 20 < point.x < SCREEN_WIDTH//2 - 20 and \
               -SCREEN_HEIGHT//2 + 20 < point.y < SCREEN_HEIGHT//2 - 20
               
    def update_difficulty(self):
        new_level = self.score // DIFFICULTY_STEP + 1
        if new_level > self.difficulty_level and new_level <= MAX_DIFFICULTY_LEVEL:
            self.difficulty_level = new_level
            self.obstacle_speed *= DIFFICULTY_INCREASE_FACTOR
            self.obstacle_frequency = max(5, int(self.obstacle_frequency / DIFFICULTY_INCREASE_FACTOR))
            # Show difficulty increase message
            goto(0, 0)
            color(DIFFICULTY_COLOR)
            write(f"难度提升！Lv.{self.difficulty_level}", align='center', font=('Arial', 20, 'bold'))
            update()
            ontimer(lambda: clear(), 1000)
            
    def update_score(self):
        self.score += BASE_SCORE
        self.combo += 1
        if self.combo >= COMBO_THRESHOLD:
            self.score += COMBO_BONUS * (self.combo // COMBO_THRESHOLD)
        # Check for life bonus
        if self.score % LIFE_BONUS_SCORE == 0 and self.lives < MAX_LIVES:
            self.lives += 1
        
    def get_rating(self):
        score = self.score
        time_played = self.end_time - self.start_time
        if score >= 80 and time_played >= 60:
            return 'S'
        elif score >= 60 and time_played >= 45:
            return 'A'
        elif score >= 40 and time_played >= 30:
            return 'B'
        elif score >= 20 and time_played >= 15:
            return 'C'
        else:
            return 'D'
            
    def draw_menu(self):
        clear()
        goto(0, 150)
        color(self.text_color)
        write("Flappy Bird 2.0", align='center', font=('Arial', 24, 'bold'))
        
        # Difficulty options
        goto(0, 80)
        color('green')
        write("简单", align='center', font=('Arial', 18, 'normal'))
        
        goto(0, 10)
        color('yellow')
        write("中等", align='center', font=('Arial', 18, 'normal'))
        
        goto(0, -60)
        color('red')
        write("困难", align='center', font=('Arial', 18, 'normal'))
        
        goto(0, -120)
        color(self.text_color)
        write("点击选择难度开始游戏", align='center', font=('Arial', 14, 'italic'))
        
        update()
        
    def draw_game_over(self):
        clear()
        goto(0, 150)
        color(self.text_color)
        write("游戏结束", align='center', font=('Arial', 24, 'bold'))
        
        # Show stats
        goto(0, 100)
        write(f"得分: {self.score}", align='center', font=('Arial', 18, 'normal'))
        
        time_played = round(self.end_time - self.start_time, 1)
        goto(0, 70)
        write(f"时间: {time_played}s", align='center', font=('Arial', 18, 'normal'))
        
        rating = self.get_rating()
        goto(0, 40)
        write(f"评级: {rating}", align='center', font=('Arial', 18, 'bold'))
        
        # Options
        goto(0, -10)
        write("再玩一次", align='center', font=('Arial', 18, 'normal'))
        
        goto(0, -80)
        write("返回主菜单", align='center', font=('Arial', 18, 'normal'))
        
        update()
        
    def draw_game(self):
        clear()
        
        # Draw bird
        goto(self.bird.x, self.bird.y)
        dot(BIRD_SIZE, 'green')
        
        # Draw obstacles
        for obstacle in self.obstacles:
            goto(obstacle.x, obstacle.y)
            dot(self.obstacle_size, 'black')
            
        # Draw UI
        # Lives
        goto(-SCREEN_WIDTH//2 + 20, SCREEN_HEIGHT//2 - 20)
        color(LIFE_COLOR)
        write(f"生命: {self.lives}", align='left', font=('Arial', self.text_size, 'bold'))
        
        # Score
        goto(0, SCREEN_HEIGHT//2 - 20)
        color(self.text_color)
        write(f"得分: {self.score}", align='center', font=('Arial', self.text_size, 'bold'))
        
        # Combo
        if self.combo >= COMBO_THRESHOLD:
            goto(SCREEN_WIDTH//2 - 20, SCREEN_HEIGHT//2 - 20)
            color(COMBO_COLOR)
            write(f"连击: {self.combo}", align='right', font=('Arial', self.text_size, 'bold'))
            
        # Timer
        if self.state == 'playing':
            elapsed_time = round(time() - self.start_time, 1)
            goto(0, -SCREEN_HEIGHT//2 + 20)
            color(TIMER_COLOR)
            write(f"时间: {elapsed_time}s", align='center', font=('Arial', self.text_size, 'bold'))
            
        # Difficulty
        goto(-SCREEN_WIDTH//2 + 20, -SCREEN_HEIGHT//2 + 20)
        color(DIFFICULTY_COLOR)
        write(f"难度: {self.difficulty} Lv.{self.difficulty_level}", align='left', font=('Arial', self.text_size, 'bold'))
        
        update()
        
    def game_loop(self):
        if self.state != 'playing':
            if self.state == 'game_over':
                self.draw_game_over()
            return
            
        # Update bird
        self.bird.y += self.gravity
        self.update_jump_force()
        
        # Update obstacles
        for obstacle in self.obstacles:
            obstacle.x -= self.obstacle_speed
            
        # Generate new obstacles
        if randrange(self.obstacle_frequency) == 0:
            y = randrange(-SCREEN_HEIGHT//2 + 30, SCREEN_HEIGHT//2 - 30)
            obstacle = vector(SCREEN_WIDTH//2 - 20, y)
            self.obstacles.append(obstacle)
            
        # Remove off-screen obstacles and update score
        new_obstacles = []
        for obstacle in self.obstacles:
            if obstacle.x > -SCREEN_WIDTH//2 + 20:
                new_obstacles.append(obstacle)
            else:
                # Bird successfully passed obstacle
                self.update_score()
                self.update_difficulty()
        self.obstacles = new_obstacles
        
        # Check for collisions
        collision = False
        for obstacle in self.obstacles:
            if abs(obstacle - self.bird) < (BIRD_SIZE + self.obstacle_size) // 2:
                collision = True
                break
                
        if collision or not self.inside(self.bird):
            self.lives -= 1
            if self.lives <= 0:
                self.game_over()
            else:
                # Reset bird position
                self.bird = vector(0, 0)
                self.combo = 0
                
        self.draw_game()
        ontimer(self.game_loop, 50)