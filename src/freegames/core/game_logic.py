# pylint: disable=argument-name-hint, attr-name-hint, class-attribute-name-hint, class-name-hint, const-name-hint, function-name-hint, inlinevar-name-hint, method-name-hint, module-name-hint, variable-name-hint, no-space-check
"""Core game logic for Connect Four with power-ups."""

import random


class GameLogic:
    def __init__(self):
        # Game settings
        self.rows = 6
        self.cols = 7
        
        # Game state
        self.board = [[None for _ in range(self.rows)] for _ in range(self.cols)]  # [column][row]
        self.col_counts = [0] * self.cols  # Number of pieces in each column
        self.current_player = 'red'  # Red goes first
        self.game_over = False
        self.extra_turns = 0  # For +1 power-up
        
        # Power-up settings
        self.powerups = {}
        self.powerup_types = ['+1', 'R', 'block']  # +1 extra turn, R reset column, block

    def initialize_board(self):
        """Initialize the game board with random power-ups."""
        # Generate power-ups
        self.generate_powerups()

    def generate_powerups(self):
        """Generate random power-ups on the board."""
        # Generate 3-5 power-ups
        num_powerups = random.randint(3, 5)
        # Ensure at least one block
        powerup_list = ['block']
        powerup_list.extend(random.choices(['+1', 'R'], k=num_powerups-1))
        random.shuffle(powerup_list)
        
        # Generate valid positions (non-edge, empty)
        valid_positions = []
        for col in range(1, self.cols - 1):
            for row in range(1, self.rows - 1):
                valid_positions.append((col, row))
        random.shuffle(valid_positions)
        
        # Assign power-ups to positions
        for powerup_type, (col, row) in zip(powerup_list, valid_positions):
            self.powerups[(col, row)] = powerup_type

    def drop_piece(self, col):
        """Drop a piece in the specified column, handling power-ups."""
        if self.game_over:
            return False
            
        # Find the first available row (from bottom to top)
        row = self.rows - 1 - self.col_counts[col]
        if row < 0:
            return False  # Column is full
        
        # Check if the position is a block
        if (col, row) in self.powerups and self.powerups[(col, row)] == 'block':
            return False  # Position is blocked
        
        # Place the piece
        self.board[col][row] = self.current_player
        self.col_counts[col] += 1
        
        # Check for win
        win_positions = self.check_win(col, row, self.current_player)
        if win_positions:
            self.game_over = True
            return True
        
        # Check for power-up activation
        self.activate_powerup(col, row)
        
        # Handle turns
        if self.extra_turns > 0:
            self.extra_turns -= 1
        else:
            self.switch_player()
        
        return True

    def check_win(self, col, row, color):
        """Check if the current move resulted in a win."""
        # Check horizontal
        count = 0
        win_positions = []
        for c in range(self.cols):
            if self.board[c][row] == color:
                count += 1
                win_positions.append((c, row))
                if count == 4:
                    return win_positions
            else:
                count = 0
                win_positions = []
        
        # Check vertical
        count = 0
        win_positions = []
        for r in range(self.rows):
            if self.board[col][r] == color:
                count += 1
                win_positions.append((col, r))
                if count == 4:
                    return win_positions
            else:
                count = 0
                win_positions = []
        
        # Check diagonal (top-left to bottom-right)
        count = 0
        win_positions = []
        start_col = col - min(col, self.rows - 1 - row)
        start_row = self.rows - 1 - (min(col, self.rows - 1 - row))
        
        while start_col < self.cols and start_row >= 0:
            if self.board[start_col][start_row] == color:
                count += 1
                win_positions.append((start_col, start_row))
                if count == 4:
                    return win_positions
            else:
                count = 0
                win_positions = []
            start_col += 1
            start_row -= 1
        
        # Check diagonal (top-right to bottom-left)
        count = 0
        win_positions = []
        start_col = col + min(self.cols - 1 - col, self.rows - 1 - row)
        start_row = self.rows - 1 - (min(self.cols - 1 - col, self.rows - 1 - row))
        
        while start_col >= 0 and start_row >= 0:
            if self.board[start_col][start_row] == color:
                count += 1
                win_positions.append((start_col, start_row))
                if count == 4:
                    return win_positions
            else:
                count = 0
                win_positions = []
            start_col -= 1
            start_row -= 1
        
        return None

    def activate_powerup(self, col, row):
        """Activate a power-up if the piece landed on one."""
        if (col, row) in self.powerups:
            powerup_type = self.powerups.pop((col, row))
            
            # Activate powerup effect
            if powerup_type == '+1':
                self.extra_turns = min(self.extra_turns + 1, 2)
            elif powerup_type == 'R':
                self.reset_column(col)

    def reset_column(self, col):
        """Reset a column, removing all pieces."""
        # Clear the column from the board
        for row in range(self.rows):
            if (col, row) not in self.powerups:  # Don't remove blocks
                self.board[col][row] = None
        
        # Reset the column count
        self.col_counts[col] = 0  # Only pieces are counted, blocks are not

    def switch_player(self):
        """Switch to the other player."""
        self.current_player = 'yellow' if self.current_player == 'red' else 'red'

    def get_board_state(self):
        """Return the current board state."""
        return self.board

    def get_powerups(self):
        """Return the current powerups."""
        return self.powerups

    def get_game_over(self):
        """Return whether the game is over."""
        return self.game_over

    def get_current_player(self):
        """Return the current player."""
        return self.current_player

    def get_extra_turns(self):
        """Return the number of extra turns."""
        return self.extra_turns

    def get_rows(self):
        """Return the number of rows."""
        return self.rows

    def get_cols(self):
        """Return the number of columns."""
        return self.cols
