"""Contrôleur : boucle principale, événements clavier et changements d'écran."""

import sys

import pygame

from constants import FPS, WINDOW_HEIGHT, WINDOW_WIDTH, GameState
from controller.input_handler import ITEM_KEYS, RESPAWN_KEYS, InputHandler
from model.game_model import MENU_OPTIONS, GameModel
from view.game_view import GameView


class GameController:
    """Fait le lien entre le clavier, le modèle et la vue."""

    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handler = InputHandler()
        self.running = True

    def run(self) -> None:
        """Boucle principale : une itération = une frame."""
        while self.running:
            # dt = temps écoulé depuis la frame précédente, en secondes.
            # On le limite pour éviter un grand saut si la fenêtre a gelé.
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
            self.handle_events()
            self.update(dt)
            self.view.draw(self.model)

    def handle_events(self) -> None:
        """Traite les événements ponctuels (fermeture, appui sur une touche)."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)

    def handle_keydown(self, key: int) -> None:
        """Automate des écrans : la même touche n'a pas le même effet selon l'état."""
        state = self.model.state

        if state == GameState.MENU:
            if key in (pygame.K_UP, pygame.K_z, pygame.K_w):
                self.model.move_menu_cursor(-1)
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.model.move_menu_cursor(1)
            elif key in (pygame.K_RETURN, pygame.K_SPACE):
                self.select_menu_option()
            elif key == pygame.K_ESCAPE:
                self.quit()

        elif state == GameState.HELP:
            if key in (pygame.K_ESCAPE, pygame.K_RETURN):
                self.model.state = GameState.MENU

        elif state == GameState.CIRCUIT_SELECT:
            if key in (pygame.K_LEFT, pygame.K_UP, pygame.K_q, pygame.K_a):
                self.model.change_circuit(-1)
            elif key in (pygame.K_RIGHT, pygame.K_DOWN, pygame.K_d):
                self.model.change_circuit(1)
            elif key == pygame.K_RETURN:
                self.model.state = GameState.CAR_SELECT
            elif key == pygame.K_ESCAPE:
                self.model.state = GameState.MENU

        elif state == GameState.CAR_SELECT:
            if key in (pygame.K_q, pygame.K_a):
                self.model.change_car(1, -1)
            elif key == pygame.K_d:
                self.model.change_car(1, 1)
            elif key == pygame.K_LEFT:
                self.model.change_car(2, -1)
            elif key == pygame.K_RIGHT:
                self.model.change_car(2, 1)
            elif key == pygame.K_RETURN:
                self.model.start_race()
            elif key == pygame.K_ESCAPE:
                self.model.state = GameState.CIRCUIT_SELECT

        elif state == GameState.COUNTDOWN:
            if key == pygame.K_ESCAPE:
                self.model.state = GameState.MENU

        elif state == GameState.RACING:
            if key in ITEM_KEYS:
                self.model.use_item(ITEM_KEYS[key])
            elif key in RESPAWN_KEYS:
                self.model.manual_respawn(RESPAWN_KEYS[key])
            elif key in (pygame.K_ESCAPE, pygame.K_p):
                self.model.state = GameState.PAUSED

        elif state == GameState.PAUSED:
            if key in (pygame.K_ESCAPE, pygame.K_p):
                self.model.state = GameState.RACING
            elif key == pygame.K_m:
                self.model.state = GameState.MENU

        elif state == GameState.FINISHED:
            if key == pygame.K_RETURN:
                self.model.start_race()
            elif key == pygame.K_ESCAPE:
                self.model.state = GameState.MENU

    def select_menu_option(self) -> None:
        """Action de l'option sélectionnée dans le menu principal."""
        option = MENU_OPTIONS[self.model.menu_index]
        if option == "Jouer":
            self.model.state = GameState.CIRCUIT_SELECT
        elif option == "Commandes":
            self.model.state = GameState.HELP
        else:
            self.quit()

    def update(self, dt: float) -> None:
        """Envoie les touches maintenues aux voitures puis met à jour le modèle."""
        if self.model.state == GameState.RACING:
            inputs = self.input_handler.get_racing_inputs()
            for car in self.model.cars:
                car.set_controls(**inputs[car.player_id])
        self.model.update(dt)

    def quit(self) -> None:
        self.running = False
        pygame.quit()
        sys.exit()
