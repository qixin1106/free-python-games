# pylint: disable=argument-name-hint, attr-name-hint, class-attribute-name-hint, class-name-hint, const-name-hint, function-name-hint, inlinevar-name-hint, method-name-hint, module-name-hint, variable-name-hint, no-space-check
"""UI rendering for Connect Four with power-ups."""

from turtle import *

from freegames import line


class Render:
    def __init__(self, game_logic):
        self.game_logic = game_logic
        
        # Visual settings
        self.cell_size = 50
        self.board_width = self.game_logic.get_cols() * self.cell_size
        self.board_height = self.game_logic.get_rows() * self.cell_size
        self.bg_color = 'light blue'
        self.empty_color = 'white'
        self.powerup_colors = {'+1': 'white', 'R': 'white', 'block': 'gray'}
        self.win_line_color = 'blue'
        self.win_line_width = 3
        
        # Screen setup
        self.setup_screen()
        self.draw_grid()

    def setup_screen(self):
        """Set up the game window and initial state."""
        setup(420, 420, 370, 0)  # Match original window size
        hideturtle()
        tracer(False)

    def draw_grid(self):
        """Draw the Connect Four grid."""
        bgcolor(self.bg_color)
        
        # Draw vertical lines (match original connect.py)
        for x in range(-150, 200, 50):
            line(x, -200, x, 200)

        # Draw horizontal lines (match original connect.py)
        for y in range(-175, 200, 50):
            line(-175, y, 200, y)

    def draw_pieces(self):
        """Draw all the pieces on the board."""
        board = self.game_logic.get_board_state()
        
        for col in range(self.game_logic.get_cols()):
            for row in range(self.game_logic.get_rows()):
                if board[col][row] is not None:
                    self.draw_piece(col, row, board[col][row])

    def draw_piece(self, col, row, color):
        """Draw a game piece on the board."""
        # Convert to original coordinates
        x = col * self.cell_size - 150 + self.cell_size // 2
        y = (self.game_logic.get_rows() - 1 - row) * self.cell_size - 175 + self.cell_size // 2
        
        up()
        goto(x, y)
        dot(self.cell_size - 10, color)

    def draw_powerups(self):
        """Draw all the power-ups on the board."""
        powerups = self.game_logic.get_powerups()
        
        for (col, row), powerup_type in powerups.items():
            self.draw_powerup(col, row, powerup_type)

    def draw_powerup(self, col, row, powerup_type):
        """Draw a power-up on the board."""
        # Convert to original coordinates
        x = col * self.cell_size - 150 + self.cell_size // 2
        y = (self.game_logic.get_rows() - 1 - row) * self.cell_size - 175 + self.cell_size // 2
        
        if powerup_type == 'block':
            # Draw a gray block
            up()
            goto(x - self.cell_size // 2 + 2, y - self.cell_size // 2 + 2)
            fillcolor(self.powerup_colors[powerup_type])
            begin_fill()
            for _ in range(4):
                forward(self.cell_size - 4)
                left(90)
            end_fill()
        else:
            # Draw text power-ups (+1, R)
            up()
            goto(x, y)
            color(self.powerup_colors[powerup_type])
            write(powerup_type, align='center', font=('Arial', 16, 'bold'))

    def draw_win_line(self, win_positions):
        """Draw a line through the winning pieces."""
        # Convert positions to original coordinates
        points = []
        for col, row in win_positions:
            x = col * self.cell_size - 150 + self.cell_size // 2
            y = (self.game_logic.get_rows() - 1 - row) * self.cell_size - 175 + self.cell_size // 2
            points.append((x, y))
        
        # Draw the line
        up()
        goto(points[0])
        down()
        color(self.win_line_color)
        pensize(self.win_line_width)
        for point in points[1:]:
            goto(point)
        up()

    def show_win_message(self, winner):
        """Show the win message at the top center of the screen."""
        x = 0
        y = 170  # Original top position
        
        up()
        goto(x, y)
        color(winner)
        font_size = self.cell_size // 3
        write(f"{winner.capitalize()} Wins!", align='center', font=('Arial', font_size, 'bold'))

    def update_screen(self):
        """Update the screen with all changes."""
        update()

    def clear_screen(self):
        """Clear the screen."""
        clearscreen()

    def get_cell_size(self):
        """Return the cell size."""
        return self.cell_size
