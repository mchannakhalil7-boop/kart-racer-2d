"""Règles de la course : checkpoints, tours, réapparition et vainqueur."""


class PlayerProgress:
    """Progression d'un joueur dans la course."""

    def __init__(self, respawn_position: tuple[float, float], respawn_angle: float):
        self.lap = 0  # nombre de tours terminés
        self.next_checkpoint = 0  # numéro du prochain checkpoint à passer
        self.respawn_position = respawn_position
        self.respawn_angle = respawn_angle


class RaceManager:
    """Gère l'état de la course (tours, checkpoints, vainqueur) pour les deux joueurs."""

    def __init__(self, circuit, cars):
        self.circuit = circuit
        self.cars = cars
        self.progress = {}
        for car in cars:
            self.progress[car.player_id] = PlayerProgress(
                circuit.start_position(car.player_id), circuit.start_angle
            )
        self.winner_id = None
        self.race_time = 0.0

    def pass_checkpoint(self, car, number: int, position: tuple[float, float]) -> bool:
        """Valide le checkpoint s'il est le prochain attendu. Retourne True si validé."""
        progress = self.progress[car.player_id]
        if number != progress.next_checkpoint:
            return False
        progress.next_checkpoint += 1
        progress.respawn_position = position
        progress.respawn_angle = car.angle
        return True

    def cross_finish_line(self, car) -> bool:
        """Compte un tour si tous les checkpoints ont été passés. Retourne True si oui."""
        progress = self.progress[car.player_id]
        if self.winner_id is not None or progress.next_checkpoint < self.circuit.checkpoint_count:
            return False
        progress.lap += 1
        progress.next_checkpoint = 0
        if progress.lap >= self.circuit.total_laps:
            self.winner_id = car.player_id
        return True

    def respawn(self, car) -> None:
        """Remet la voiture à son dernier checkpoint, avec une vitesse nulle."""
        progress = self.progress[car.player_id]
        car.teleport(progress.respawn_position, progress.respawn_angle)

    def leader(self):
        """Voiture en tête : celle qui a le plus de tours, puis le plus de checkpoints."""
        return max(
            self.cars,
            key=lambda car: (
                self.progress[car.player_id].lap,
                self.progress[car.player_id].next_checkpoint,
            ),
        )
