#!/usr/bin/env python3
"""Connect Four with power-ups.

Implements the following features:
1. Four-directional win detection
2. Random power-up generation
3. Power-up effects (+1 turn, reset column, block)
4. Win visualization
"""

from turtle import *

from freegames.core.game_logic import GameLogic
from freegames.ui.render import Render


class ConnectFour:
    def __init__(self):
        self.game_logic = GameLogic()
        self.render = Render(self.game_logic)
        self.win_positions = None

    def setup(self):
        """Set up the game."""
        self.game_logic.initialize_board()
        self.render.draw_grid()
        self.render.draw_powerups()
        self.render.update_screen()

    def handle_click(self, x, y):
        """Handle mouse clicks."""
        if self.game_logic.get_game_over():
            return
            
        # Convert x to column (match original connect.py)
        col = int((x + 175) // 50)
        if 0 <= col < self.game_logic.get_cols():
            success = self.game_logic.drop_piece(col)
            if success:
                # Draw only the new piece and updated power-ups
                self.render.draw_pieces()
                self.render.draw_powerups()
                
                # Check for win
                if self.game_logic.get_game_over():
                    winner = self.game_logic.get_current_player()
                    # Recheck win to get positions
                    board = self.game_logic.get_board_state()
                    # Find the last placed piece
                    win_positions = None
                    for c in range(self.game_logic.get_cols()):
                        for r in range(self.game_logic.get_rows()):
                            if board[c][r] == winner:
                                win_positions = self.game_logic.check_win(c, r, winner)
                                if win_positions:
                                    self.render.draw_win_line(win_positions)
                                    self.render.show_win_message(winner)
                                    break
                        if win_positions:
                            break
                
                self.render.update_screen()


def main():
    game = ConnectFour()
    game.setup()
    onscreenclick(game.handle_click)
    done()


if __name__ == '__main__':
    main()
