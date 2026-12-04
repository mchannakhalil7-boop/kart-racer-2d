"""Pièges posés sur la piste par les objets (banane, bombe)."""

from abc import ABC, abstractmethod

from model.vector import Vec2


class Hazard(ABC):
    """Classe abstraite d'un piège présent sur la piste.

    active passe à False quand le piège a fini son effet : le modèle le
    supprime alors de sa liste.
    """

    def __init__(self, position: Vec2, owner_id: int, radius: float):
        self.position = position
        self.owner_id = owner_id
        self.radius = radius
        self.active = True

    def touches(self, car) -> bool:
        """True si la voiture est dans le rayon du piège."""
        return (car.position - self.position).length() <= self.radius

    @abstractmethod
    def update(self, model, dt: float) -> None:
        """Fait évoluer le piège et applique son effet aux voitures."""


class BananaPeel(Hazard):
    """Banane : la première voiture qui roule dessus est fortement ralentie."""

    def __init__(self, position: Vec2, owner_id: int):
        super().__init__(position, owner_id, radius=18.0)
        # Pendant ce délai, la banane ne touche pas celui qui l'a posée.
        self.safe_time = 1.0

    def update(self, model, dt: float) -> None:
        self.safe_time = max(0.0, self.safe_time - dt)
        for car in model.cars:
            if car.player_id == self.owner_id and self.safe_time > 0:
                continue
            if self.touches(car):
                car.slow_down(0.2)
                self.active = False
                return


class Bomb(Hazard):
    """Bombe : explose après un délai et arrête toutes les voitures proches.

    Si target est une voiture, la bombe suit cette voiture jusqu'à
    l'explosion (c'est ce que fait la carapace bleue).
    """

    EXPLOSION_DISPLAY_TIME = 0.4

    def __init__(self, position: Vec2, owner_id: int, delay: float, target=None):
        super().__init__(position, owner_id, radius=90.0)
        self.timer = delay
        self.target = target
        self.exploded = False
        self.explosion_time = 0.0

    def update(self, model, dt: float) -> None:
        if self.exploded:
            # On garde la bombe un court instant pour afficher l'explosion.
            self.explosion_time -= dt
            if self.explosion_time <= 0:
                self.active = False
            return

        if self.target is not None:
            self.position = self.target.position.copy()

        self.timer -= dt
        if self.timer <= 0:
            self.explode(model)

    def explode(self, model) -> None:
        """Arrête toutes les voitures dans le rayon de l'explosion."""
        self.exploded = True
        self.explosion_time = self.EXPLOSION_DISPLAY_TIME
        for car in model.cars:
            if self.touches(car):
                car.stun(1.5)
