import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.interface.game_interface import Interface


def main():
    """
    The main entry point for the game.
    Creates an instance of the game interface and runs it.
    """
    
    game_interface = Interface()

    game_interface.run()

if __name__ == "__main__":
    main()