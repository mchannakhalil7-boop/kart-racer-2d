"""Modèle principal : contient tout l'état du jeu et les règles de mise à jour.

Le modèle ne lit pas le clavier et ne dessine rien (architecture MVC).
"""

import random

from constants import GameState
from model.car import CAR_SPECS, Car
from model.circuit import available_circuits
from model.items import ItemFactory
from model.race_manager import RaceManager
from model.terrain import Void
from model.vector import Vec2

# Rayon (px) utilisé pour les collisions des voitures avec les murs et entre elles.
CAR_RADIUS = 12.0
COUNTDOWN_DURATION = 3.0
MENU_OPTIONS = ["Jouer", "Commandes", "Quitter"]


class GameModel:
    """État complet du jeu : écran courant, circuit, voitures, course, pièges."""

    def __init__(self):
        self.state = GameState.MENU
        self.menu_index = 0
        self.circuits = available_circuits()
        self.selected_circuit_index = 0
        self.selected_cars = {1: 0, 2: 1}  # joueur -> indice dans CAR_SPECS

        self.circuit = None
        self.cars = []
        self.race = None
        self.hazards = []
        self.countdown = 0.0
        self.item_factory = ItemFactory(random.Random())

    # ----- Menus -----

    def move_menu_cursor(self, delta: int) -> None:
        self.menu_index = (self.menu_index + delta) % len(MENU_OPTIONS)

    def change_circuit(self, delta: int) -> None:
        self.selected_circuit_index = (self.selected_circuit_index + delta) % len(self.circuits)

    def change_car(self, player_id: int, delta: int) -> None:
        self.selected_cars[player_id] = (self.selected_cars[player_id] + delta) % len(CAR_SPECS)

    # ----- Course -----

    def start_race(self) -> None:
        """Crée les voitures et le RaceManager pour le circuit choisi, puis lance le décompte."""
        self.circuit = self.circuits[self.selected_circuit_index]
        self.cars = []
        for player_id in (1, 2):
            spec = CAR_SPECS[self.selected_cars[player_id]]
            position = self.circuit.start_position(player_id)
            self.cars.append(Car(player_id, spec, position, self.circuit.start_angle))
        self.race = RaceManager(self.circuit, self.cars)
        self.hazards = []
        self.countdown = COUNTDOWN_DURATION
        self.state = GameState.COUNTDOWN

    def update(self, dt: float) -> None:
        """Avance le jeu de dt secondes (appelé à chaque frame par le contrôleur)."""
        if self.state == GameState.COUNTDOWN:
            self.countdown -= dt
            if self.countdown <= 0:
                self.state = GameState.RACING
            return
        if self.state != GameState.RACING:
            return

        self.race.race_time += dt
        for car in self.cars:
            self.update_car(car, dt)
        self.handle_car_collision()

        for hazard in self.hazards:
            hazard.update(self, dt)
        self.hazards = [hazard for hazard in self.hazards if hazard.active]

        if self.race.winner_id is not None:
            self.state = GameState.FINISHED

    def update_car(self, car, dt: float) -> None:
        """Physique d'une voiture, puis effets du terrain et des blocs."""
        tile = self.circuit.get_tile_at(car.position.x, car.position.y)
        terrain = tile.terrain if tile is not None else Void()

        old_position = car.position.copy()
        car.update(dt, terrain)
        self.handle_walls(car, old_position)

        if car.jump_time > 0:
            return  # en l'air : pas de chute dans le vide, pas de bloc

        tile = self.circuit.get_tile_at(car.position.x, car.position.y)
        if tile is None:
            # L'extérieur de la carte est considéré comme du vide.
            self.race.respawn(car)
            return
        tile.terrain.on_car(self, car)

        # Le bloc ne s'active qu'au moment où la voiture entre sur la case.
        tile = self.circuit.get_tile_at(car.position.x, car.position.y)
        if (tile.col, tile.row) != car.last_tile:
            car.last_tile = (tile.col, tile.row)
            if tile.block is not None:
                tile.block.on_enter(self, car, tile)

    def is_solid(self, x: float, y: float) -> bool:
        """True si le point (x, y) est dans un terrain infranchissable."""
        tile = self.circuit.get_tile_at(x, y)
        return tile is not None and tile.terrain.solid

    def handle_walls(self, car, old_position: Vec2) -> None:
        """Empêche la voiture d'entrer dans un mur et la fait rebondir.

        On refait le déplacement axe par axe (d'abord x, puis y). Pour chaque
        axe, on regarde le point du bord de la voiture situé dans la direction
        du mouvement : s'il est dans un mur, on annule le déplacement sur cet
        axe et on inverse (en l'atténuant) la vitesse sur cet axe. Cela permet
        de glisser le long d'un mur au lieu de rester bloqué.
        """
        new_position = car.position
        x, y = old_position.x, old_position.y

        edge_x = CAR_RADIUS if new_position.x > x else -CAR_RADIUS
        if self.is_solid(new_position.x + edge_x, y):
            car.velocity.x *= -0.3
        else:
            x = new_position.x

        edge_y = CAR_RADIUS if new_position.y > y else -CAR_RADIUS
        if self.is_solid(x, new_position.y + edge_y):
            car.velocity.y *= -0.3
        else:
            y = new_position.y

        car.position = Vec2(x, y)

    def handle_car_collision(self) -> None:
        """Si les deux voitures se touchent, on les écarte et elles échangent leur vitesse."""
        car1, car2 = self.cars
        delta = car2.position - car1.position
        distance = delta.length()
        if distance == 0 or distance >= 2 * CAR_RADIUS:
            return
        normal = delta * (1.0 / distance)
        overlap = 2 * CAR_RADIUS - distance
        car1.position = car1.position - normal * (overlap / 2)
        car2.position = car2.position + normal * (overlap / 2)
        # Composantes des vitesses selon la ligne qui relie les deux voitures
        v1 = car1.velocity.dot(normal)
        v2 = car2.velocity.dot(normal)
        if v1 > v2:  # elles se rapprochent : on échange ces composantes
            car1.velocity = car1.velocity + normal * (v2 - v1)
            car2.velocity = car2.velocity + normal * (v1 - v2)

    def use_item(self, player_id: int) -> None:
        """Utilise l'objet du joueur, s'il en a un."""
        car = self.car_of(player_id)
        if car.item is not None and car.stun_time == 0:
            item = car.item
            car.item = None
            item.use(self, car)

    def manual_respawn(self, player_id: int) -> None:
        """Retour volontaire au dernier checkpoint (touche dédiée)."""
        self.race.respawn(self.car_of(player_id))

    def car_of(self, player_id: int):
        for car in self.cars:
            if car.player_id == player_id:
                return car
        raise ValueError(f"Pas de voiture pour le joueur {player_id}")

    def opponent_of(self, car):
        return self.car_of(2 if car.player_id == 1 else 1)
