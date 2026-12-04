"""Objets que les joueurs ramassent sur les blocs « ? » et utilisent en course."""

import random
from abc import ABC, abstractmethod

from model.hazards import BananaPeel, Bomb
from model.vector import Vec2


class Item(ABC):
    """Classe abstraite d'un objet. Chaque objet implémente use()."""

    name = "Objet"
    rarity = "commun"

    @abstractmethod
    def use(self, model, owner) -> None:
        """Utilise l'objet ; owner est la voiture du joueur qui l'utilise."""


def position_behind(car, distance: float) -> Vec2:
    """Point situé derrière la voiture, pour y poser un piège."""
    return car.position - Vec2.from_angle(car.angle) * distance


class Mushroom(Item):
    """Champignon : boost de vitesse."""

    name = "Champignon"
    rarity = "commun"

    def use(self, model, owner) -> None:
        owner.boost(1.2)


class Banana(Item):
    """Banane : posée derrière la voiture, ralentit la prochaine voiture."""

    name = "Banane"
    rarity = "commun"

    def use(self, model, owner) -> None:
        model.hazards.append(BananaPeel(position_behind(owner, 30.0), owner.player_id))


class BombItem(Item):
    """Bombe : posée derrière la voiture, explose après 2 secondes."""

    name = "Bombe"
    rarity = "rare"

    def use(self, model, owner) -> None:
        model.hazards.append(Bomb(position_behind(owner, 30.0), owner.player_id, delay=2.0))


class Inverter(Item):
    """Inverseur : inverse la direction de l'adversaire pendant 4 secondes."""

    name = "Inverseur"
    rarity = "rare"

    def use(self, model, owner) -> None:
        model.opponent_of(owner).invert_controls(4.0)


class Star(Item):
    """Étoile : invulnérable pendant 10 secondes."""

    name = "Étoile"
    rarity = "épique"

    def use(self, model, owner) -> None:
        owner.star_time = 10.0


class BlueShell(Item):
    """Carapace bleue : une bombe tombe directement sur l'adversaire."""

    name = "Carapace bleue"
    rarity = "légendaire"

    def use(self, model, owner) -> None:
        target = model.opponent_of(owner)
        model.hazards.append(
            Bomb(target.position.copy(), owner.player_id, delay=1.0, target=target)
        )


class ItemFactory:
    """Tire un objet au hasard selon sa rareté.

    On tire d'abord une rareté avec les poids de RARITY_WEIGHTS, puis un
    objet au hasard parmi ceux de cette rareté.
    """

    RARITY_WEIGHTS = {"commun": 60, "rare": 25, "épique": 12, "légendaire": 3}
    ITEM_CLASSES = [Mushroom, Banana, BombItem, Inverter, Star, BlueShell]

    def __init__(self, rng: random.Random):
        self.rng = rng

    def random_item(self) -> Item:
        rarities = list(self.RARITY_WEIGHTS.keys())
        weights = list(self.RARITY_WEIGHTS.values())
        rarity = self.rng.choices(rarities, weights=weights)[0]
        candidates = [cls for cls in self.ITEM_CLASSES if cls.rarity == rarity]
        return self.rng.choice(candidates)()
