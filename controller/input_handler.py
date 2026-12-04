"""Lecture des touches maintenues pendant la course."""

import pygame

# Pour chaque joueur et chaque action : les touches qui la déclenchent.
RACING_KEYS = {
    1: {
        "accelerate": [pygame.K_z, pygame.K_w],
        "brake": [pygame.K_s],
        "left": [pygame.K_q, pygame.K_a],
        "right": [pygame.K_d],
    },
    2: {
        "accelerate": [pygame.K_UP],
        "brake": [pygame.K_DOWN],
        "left": [pygame.K_LEFT],
        "right": [pygame.K_RIGHT],
    },
}

# Touches ponctuelles pendant la course (traitées comme des événements)
ITEM_KEYS = {pygame.K_SPACE: 1, pygame.K_RETURN: 2, pygame.K_KP_ENTER: 2}
RESPAWN_KEYS = {pygame.K_r: 1, pygame.K_RSHIFT: 2}


class InputHandler:
    """Traduit l'état du clavier en actions pour chaque joueur."""

    def get_racing_inputs(self) -> dict[int, dict[str, bool]]:
        """Retourne, pour chaque joueur, quelles actions sont en cours.

        Exemple : {1: {"accelerate": True, "brake": False, ...}, 2: {...}}
        """
        pressed = pygame.key.get_pressed()
        inputs = {}
        for player_id, actions in RACING_KEYS.items():
            inputs[player_id] = {}
            for action, keys in actions.items():
                inputs[player_id][action] = any(pressed[key] for key in keys)
        return inputs
