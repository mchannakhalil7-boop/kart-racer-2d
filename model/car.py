"""Les voitures : caractéristiques (CarSpec) et dynamique (Car)."""

import math

from model.vector import Vec2

# Distance entre les essieux avant et arrière (px), utilisée pour le virage.
WHEELBASE = 28.0
# Vitesse à laquelle on tourne le volant (degrés de braquage par seconde).
STEER_SPEED = 160.0
# Décélération quand on freine en marche avant (px/s²).
BRAKE_POWER = 650.0
# La marche arrière accélère moins fort que la marche avant.
REVERSE_FACTOR = 0.3
# Accélération supplémentaire pendant un boost (px/s²).
BOOST_ACCELERATION = 650.0


class CarSpec:
    """Caractéristiques d'un modèle de voiture qu'on choisit dans le menu.

    - acceleration : accélération du moteur (px/s²) ;
    - handling : maniabilité = angle de braquage maximal (degrés) ;
    - aero_drag : coefficient de frottement de l'air (frottement en v²) ;
    - tire_grip : qualité des pneus, multiplie l'adhérence du terrain ;
    - design : forme de la voiture à l'écran ("sport", "formule", "buggy", "camion").
    """

    def __init__(self, name, color, design, acceleration, handling, aero_drag, tire_grip):
        self.name = name
        self.color = color
        self.design = design
        self.acceleration = acceleration
        self.handling = handling
        self.aero_drag = aero_drag
        self.tire_grip = tire_grip


CAR_SPECS = [
    CarSpec("Bolide", (230, 60, 70), "sport", 330.0, 26.0, 0.0030, 0.95),
    CarSpec("Flèche", (60, 130, 255), "formule", 290.0, 34.0, 0.0026, 1.00),
    CarSpec("Buggy", (90, 210, 110), "buggy", 280.0, 30.0, 0.0028, 0.80),
    CarSpec("Camion", (255, 180, 50), "camion", 250.0, 24.0, 0.0020, 1.25),
]


class Car:
    """Une voiture sur le circuit.

    La vitesse (velocity) est un vecteur qui n'est pas forcément aligné avec
    l'orientation de la voiture (angle). Quand les deux ne sont pas alignés,
    la voiture dérape.
    """

    def __init__(self, player_id: int, spec: CarSpec, position: tuple[float, float], angle: float):
        self.player_id = player_id
        self.spec = spec
        self.position = Vec2(position[0], position[1])
        self.velocity = Vec2(0.0, 0.0)
        self.angle = angle  # orientation de la voiture (degrés)
        self.steer_angle = 0.0  # angle de braquage des roues (degrés)
        self.is_drifting = False

        # Commandes du joueur pour la frame en cours
        self.accelerate_pressed = False
        self.brake_pressed = False
        self.left_pressed = False
        self.right_pressed = False

        self.item = None  # objet possédé (ou None)

        # Effets des blocs spéciaux (annulés par un checkpoint ou un bloc reset)
        self.steering_locked = False
        self.brakes_locked = False
        self.engine_off = False

        # Effets temporaires (temps restant en secondes)
        self.boost_time = 0.0
        self.star_time = 0.0
        self.stun_time = 0.0
        self.inverted_time = 0.0
        self.jump_time = 0.0

        # Dernière case visitée, pour ne déclencher un bloc qu'en entrant dessus
        self.last_tile = None

    def speed(self) -> float:
        """Norme de la vitesse (px/s)."""
        return self.velocity.length()

    def set_controls(self, accelerate: bool, brake: bool, left: bool, right: bool) -> None:
        """Enregistre les touches appuyées par le joueur."""
        self.accelerate_pressed = accelerate
        self.brake_pressed = brake
        self.left_pressed = left
        self.right_pressed = right

    def update(self, dt: float, terrain) -> None:
        """Met à jour la vitesse, l'orientation et la position pendant dt secondes."""
        self.update_timers(dt)

        if self.stun_time > 0:
            # Voiture assommée : elle ralentit et on ignore les commandes.
            self.velocity = self.velocity * math.exp(-8.0 * dt)
            self.position = self.position + self.velocity * dt
            return

        forward = Vec2.from_angle(self.angle)
        left = Vec2.from_angle(self.angle + 90.0)
        v_long = self.velocity.dot(forward)  # vitesse dans l'axe de la voiture
        v_lat = self.velocity.dot(left)  # vitesse sur le côté (dérapage)

        self.update_steering(dt)
        v_long = self.update_longitudinal_speed(dt, v_long, terrain)

        # Rotation de la voiture (modèle "bicyclette") : plus on braque et
        # plus on va vite, plus on tourne vite. En marche arrière v_long < 0,
        # donc le sens de rotation s'inverse automatiquement.
        turn_rate = v_long / WHEELBASE * math.tan(math.radians(self.steer_angle))
        self.velocity = forward * v_long + left * v_lat
        self.angle = (self.angle + math.degrees(turn_rate) * dt) % 360.0

        # La vitesse n'a pas tourné avec la voiture : on la décompose dans les
        # nouveaux axes, une partie est maintenant latérale.
        forward = Vec2.from_angle(self.angle)
        left = Vec2.from_angle(self.angle + 90.0)
        v_long = self.velocity.dot(forward)
        v_lat = self.velocity.dot(left)
        v_lat = self.update_lateral_speed(dt, v_lat, terrain)

        self.velocity = forward * v_long + left * v_lat
        self.position = self.position + self.velocity * dt

    def update_timers(self, dt: float) -> None:
        """Diminue la durée restante des effets temporaires."""
        self.boost_time = max(0.0, self.boost_time - dt)
        self.star_time = max(0.0, self.star_time - dt)
        self.stun_time = max(0.0, self.stun_time - dt)
        self.inverted_time = max(0.0, self.inverted_time - dt)
        self.jump_time = max(0.0, self.jump_time - dt)

    def update_steering(self, dt: float) -> None:
        """Met à jour l'angle de braquage selon les touches gauche/droite.

        Gauche augmente l'angle (convention trigonométrique), droite le diminue.
        Le braquage maximal diminue avec la vitesse pour garder la voiture
        contrôlable à haute vitesse.
        """
        direction = 0
        if not self.steering_locked:
            direction = int(self.left_pressed) - int(self.right_pressed)
            if self.inverted_time > 0:
                direction = -direction

        max_steer = self.spec.handling / (1.0 + self.speed() / 400.0)
        if direction != 0:
            self.steer_angle += direction * STEER_SPEED * dt
        elif self.steer_angle > 0:
            # Sans touche, les roues reviennent droites.
            self.steer_angle = max(0.0, self.steer_angle - 2 * STEER_SPEED * dt)
        else:
            self.steer_angle = min(0.0, self.steer_angle + 2 * STEER_SPEED * dt)
        self.steer_angle = max(-max_steer, min(max_steer, self.steer_angle))

    def update_longitudinal_speed(self, dt: float, v_long: float, terrain) -> float:
        """Accélération, freinage, boost et frottements dans l'axe de la voiture."""
        if self.jump_time > 0:
            return v_long  # en l'air : ni moteur ni frottement, la vitesse est conservée

        acceleration = 0.0
        if self.accelerate_pressed and not self.engine_off:
            acceleration = self.spec.acceleration
        elif self.brake_pressed and not self.brakes_locked:
            if v_long > 10.0:
                acceleration = -BRAKE_POWER  # freinage
            else:
                acceleration = -self.spec.acceleration * REVERSE_FACTOR  # marche arrière

        acceleration *= terrain.traction
        if self.boost_time > 0:
            acceleration += BOOST_ACCELERATION

        v_long += acceleration * dt
        # Frottement de l'air : proportionnel au carré de la vitesse.
        v_long -= self.spec.aero_drag * v_long * abs(v_long) * dt
        # Résistance du terrain : proportionnelle à la vitesse.
        v_long *= max(0.0, 1.0 - terrain.rolling_resistance * dt)
        return v_long

    def update_lateral_speed(self, dt: float, v_lat: float, terrain) -> float:
        """Adhérence ou dérapage selon la vitesse latérale et le terrain.

        Les pneus peuvent annuler au plus grip * dt de vitesse latérale par
        frame. Si la vitesse latérale est plus grande, la voiture dérape et
        seul le frottement de dérapage (plus faible) la ralentit.
        """
        if self.jump_time > 0:
            return v_lat

        grip = terrain.grip * self.spec.tire_grip
        if abs(v_lat) <= grip * dt:
            self.is_drifting = False
            return 0.0

        self.is_drifting = True
        reduction = terrain.drift_friction * dt
        if v_lat > 0:
            return max(0.0, v_lat - reduction)
        return min(0.0, v_lat + reduction)

    def boost(self, duration: float) -> None:
        """Active un boost pendant duration secondes."""
        self.boost_time = max(self.boost_time, duration)

    def jump(self, duration: float) -> None:
        """Fait sauter la voiture pendant duration secondes."""
        self.jump_time = max(self.jump_time, duration)

    def slow_down(self, factor: float) -> None:
        """Multiplie la vitesse par factor (sauf si la voiture a une étoile)."""
        if self.star_time == 0:
            self.velocity = self.velocity * factor

    def stun(self, duration: float) -> None:
        """Arrête la voiture pendant duration secondes (sauf avec une étoile)."""
        if self.star_time == 0:
            self.velocity = Vec2(0.0, 0.0)
            self.stun_time = max(self.stun_time, duration)

    def invert_controls(self, duration: float) -> None:
        """Inverse gauche et droite pendant duration secondes (sauf avec une étoile)."""
        if self.star_time == 0:
            self.inverted_time = max(self.inverted_time, duration)

    def clear_effects(self) -> None:
        """Annule les effets des blocs spéciaux (direction, freins, moteur)."""
        self.steering_locked = False
        self.brakes_locked = False
        self.engine_off = False

    def teleport(self, position: tuple[float, float], angle: float) -> None:
        """Place la voiture à une position avec une vitesse nulle."""
        self.position = Vec2(position[0], position[1])
        self.velocity = Vec2(0.0, 0.0)
        self.angle = angle
        self.steer_angle = 0.0
        self.is_drifting = False
        self.boost_time = 0.0
        self.jump_time = 0.0
        self.last_tile = None
