"""Blocs posés sur certaines cases du circuit (départ, checkpoints, boosts...)."""

from abc import ABC, abstractmethod


class TrackBlock(ABC):
    """Classe abstraite d'un bloc.

    Un bloc a un effet quand une voiture entre sur sa case : chaque
    sous-classe doit donc implémenter on_enter().
    symbol et color servent uniquement à l'affichage.
    """

    symbol = ""
    color = (255, 255, 255)

    @abstractmethod
    def on_enter(self, model, car, tile) -> None:
        """Applique l'effet du bloc à la voiture qui vient d'entrer sur la case."""


class StartBlock(TrackBlock):
    """Position de départ d'un joueur (aucun effet pendant la course)."""

    color = (250, 250, 250)

    def __init__(self, player_id: int):
        self.player_id = player_id
        self.symbol = str(player_id)

    def on_enter(self, model, car, tile) -> None:
        pass


class CheckpointBlock(TrackBlock):
    """Point de passage. Les checkpoints doivent être passés dans l'ordre."""

    symbol = "C"
    color = (120, 220, 255)

    def __init__(self, number: int):
        self.number = number

    def on_enter(self, model, car, tile) -> None:
        # Un checkpoint annule aussi les effets des blocs spéciaux.
        car.clear_effects()
        model.race.pass_checkpoint(car, self.number, tile.center())


class FinishBlock(TrackBlock):
    """Ligne d'arrivée : valide un tour si tous les checkpoints ont été passés."""

    symbol = ""
    color = (255, 255, 255)

    def on_enter(self, model, car, tile) -> None:
        model.race.cross_finish_line(car)


class BoostBlock(TrackBlock):
    """Donne un bonus de vitesse vers l'avant."""

    symbol = "B"
    color = (80, 220, 255)

    def on_enter(self, model, car, tile) -> None:
        car.boost(200.0)


class ItemBlock(TrackBlock):
    """Donne un objet aléatoire si la voiture n'en a pas déjà un."""

    symbol = "?"
    color = (255, 200, 60)

    def on_enter(self, model, car, tile) -> None:
        if car.item is None:
            car.item = model.item_factory.random_item()


class SteeringLockBlock(TrackBlock):
    """Bloque la direction jusqu'au prochain checkpoint ou bloc reset."""

    symbol = "D"
    color = (255, 120, 120)

    def on_enter(self, model, car, tile) -> None:
        car.steering_locked = True


class BrakeLockBlock(TrackBlock):
    """Bloque les freins jusqu'au prochain checkpoint ou bloc reset."""

    symbol = "K"
    color = (255, 160, 90)

    def on_enter(self, model, car, tile) -> None:
        car.brakes_locked = True


class EngineOffBlock(TrackBlock):
    """Coupe le moteur jusqu'au prochain checkpoint ou bloc reset."""

    symbol = "M"
    color = (220, 110, 255)

    def on_enter(self, model, car, tile) -> None:
        car.engine_off = True


class ResetBlock(TrackBlock):
    """Annule tous les effets des blocs spéciaux."""

    symbol = "R"
    color = (110, 255, 170)

    def on_enter(self, model, car, tile) -> None:
        car.clear_effects()


class JumpBlock(TrackBlock):
    """Tremplin : la voiture saute et survole les cases pendant un court instant.

    Pendant le saut, la voiture ne tombe pas dans le vide et n'active
    aucun bloc. Cela permet par exemple de sauter par-dessus un trou.
    """

    symbol = "J"
    color = (255, 240, 120)

    def on_enter(self, model, car, tile) -> None:
        car.jump(0.8)
