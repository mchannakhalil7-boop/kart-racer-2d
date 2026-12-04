"""Tests du modèle (sans fenêtre pygame). Lancer avec : python -m pytest"""

import random

from constants import TILE_SIZE, GameState
from model.car import CAR_SPECS, Car
from model.circuit import Circuit
from model.game_model import GameModel
from model.items import ItemFactory
from model.race_manager import RaceManager
from model.terrain import Dirt, Grass, Ice, Road

SMALL_TRACK = [
    "#######",
    "#1.a.F#",
    "#2.a.F#",
    "#VVVVV#",
    "#######",
]


def make_car():
    return Car(1, CAR_SPECS[0], (100.0, 100.0), 0.0)


def drive(car, terrain, seconds, accelerate=True, brake=False, left=False, right=False):
    for _ in range(int(seconds * 60)):
        car.set_controls(accelerate, brake, left, right)
        car.update(1 / 60, terrain)


def test_drift_threshold_order():
    # Il doit être plus facile de déraper sur la glace que sur la terre, etc.
    assert Ice.grip < Dirt.grip < Grass.grip < Road.grip
    assert Ice.drift_friction < Dirt.drift_friction < Grass.drift_friction < Road.drift_friction


def test_car_accelerates_forward():
    car = make_car()
    drive(car, Road(), 1.0)
    assert car.position.x > 100.0
    assert car.speed() > 100.0


def test_reverse():
    car = make_car()
    drive(car, Road(), 1.0, accelerate=False, brake=True)
    assert car.position.x < 100.0


def test_drift_on_ice_but_not_on_road():
    road_car = make_car()
    drive(road_car, Road(), 1.0)
    drive(road_car, Road(), 0.3, left=True)
    ice_car = make_car()
    drive(ice_car, Road(), 1.0)
    drive(ice_car, Ice(), 0.3, left=True)
    assert not road_car.is_drifting
    assert ice_car.is_drifting


def test_checkpoints_in_order_then_lap():
    circuit = Circuit("Test", SMALL_TRACK, total_laps=1)
    car = Car(1, CAR_SPECS[0], circuit.start_position(1), 0.0)
    race = RaceManager(circuit, [car])
    assert not race.cross_finish_line(car)  # checkpoint pas encore passé
    assert not race.pass_checkpoint(car, 1, (0, 0))  # mauvais numéro
    assert race.pass_checkpoint(car, 0, (0, 0))
    assert race.cross_finish_line(car)
    assert race.winner_id == 1


def test_void_respawns_at_last_checkpoint():
    model = GameModel()
    model.circuits = [Circuit("Test", SMALL_TRACK, total_laps=1)]
    model.start_race()
    model.update(3.1)
    assert model.state == GameState.RACING
    car = model.cars[0]
    car.position.y = 3.5 * TILE_SIZE  # on place la voiture dans le vide
    model.update(1 / 60)
    assert (car.position.x, car.position.y) == model.circuit.start_position(1)
    assert car.speed() == 0


def test_wall_blocks_car():
    model = GameModel()
    model.circuits = [Circuit("Test", SMALL_TRACK, total_laps=1)]
    model.start_race()
    model.update(3.1)
    car = model.cars[0]
    car.angle = 180.0  # face au mur de gauche
    for _ in range(120):
        car.set_controls(True, False, False, False)
        model.update(1 / 60)
    assert car.position.x > TILE_SIZE  # la voiture n'est pas entrée dans le mur


def test_item_factory_returns_items():
    factory = ItemFactory(random.Random(0))
    names = {factory.random_item().name for _ in range(300)}
    assert "Champignon" in names and "Banane" in names
