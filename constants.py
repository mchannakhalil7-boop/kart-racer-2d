"""Constantes générales du jeu (fenêtre, grille, couleurs, états)."""

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
FPS = 60

# Taille d'une case du circuit en pixels.
TILE_SIZE = 40

# Position du coin haut-gauche du circuit dans la fenêtre.
MAP_OFFSET_X = 16
MAP_OFFSET_Y = 64

# Couleurs de l'interface
COLOR_BG = (18, 20, 30)
COLOR_TEXT = (236, 239, 245)
COLOR_MUTED = (150, 158, 176)
COLOR_ACCENT = (255, 196, 60)
COLOR_PANEL = (30, 34, 50)
COLOR_PANEL_LIGHT = (44, 50, 72)
COLOR_BORDER = (78, 88, 120)


class GameState:
    """Les états de l'automate qui gère les écrans du jeu."""

    MENU = "menu"
    HELP = "help"
    CIRCUIT_SELECT = "circuit_select"
    CAR_SELECT = "car_select"
    COUNTDOWN = "countdown"
    RACING = "racing"
    PAUSED = "paused"
    FINISHED = "finished"
