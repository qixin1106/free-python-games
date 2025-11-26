"""Flappy Bird 2.0 - Upgraded Version

Features:
- Difficulty selection and dynamic progression
- Lives system with bonus lives
- Enhanced scoring with combo rewards
- Precise timing and rating system
- Dual control mode (spacebar and mouse click)
- Jump height adjustment based on tap duration
- Complete game flow with menus
"""

from freegames.flappy.game import FlappyGame
from turtle import done

if __name__ == "__main__":
    game = FlappyGame()
    game.draw_menu()
    done()
