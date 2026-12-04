"""Point d'entrée du jeu : python main.py"""

import pygame

from controller.game_controller import GameController


def main() -> None:
    pygame.init()
    pygame.display.set_caption("Kart Racer 2D")
    controller = GameController()
    controller.run()


if __name__ == "__main__":
    main()
