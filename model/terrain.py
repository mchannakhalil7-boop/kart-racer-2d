"""Les différents terrains du circuit et leurs coefficients physiques."""


class Terrain:
    """Classe parente de tous les terrains.

    Chaque sous-classe redéfinit les coefficients ci-dessous :
    - traction : multiplie l'accélération et le freinage (entre 0 et 1) ;
    - grip : accélération latérale maximale (px/s²) que les pneus peuvent
      encaisser. Au-delà, la voiture dérape. C'est donc le seuil de dérapage ;
    - drift_friction : frottement latéral (px/s²) quand la voiture dérape ;
    - rolling_resistance : ralentissement proportionnel à la vitesse (1/s),
      par exemple pour s'enliser dans le sable ;
    - solid : True si le terrain est infranchissable (collision).
    """

    name = "Terrain"
    color = (90, 90, 90)
    traction = 1.0
    grip = 900.0
    drift_friction = 700.0
    rolling_resistance = 0.2
    solid = False

    def on_car(self, model, car) -> None:
        """Effet spécial appliqué à chaque frame à une voiture sur ce terrain.

        Par défaut il n'y en a pas : seuls certains terrains (le vide)
        redéfinissent cette méthode.
        """


class Road(Terrain):
    """Route : bonne traction, dérapage difficile, gros frottement en dérapage."""

    name = "Route"
    color = (72, 74, 84)
    traction = 1.0
    grip = 950.0
    drift_friction = 800.0
    rolling_resistance = 0.15


class Grass(Terrain):
    """Herbe : traction moyenne, dérapage facile, frottement important."""

    name = "Herbe"
    color = (70, 150, 72)
    traction = 0.7
    grip = 560.0
    drift_friction = 520.0
    rolling_resistance = 0.6


class Dirt(Terrain):
    """Terre : traction moyenne, dérapage très facile, frottement intermédiaire."""

    name = "Terre"
    color = (150, 100, 56)
    traction = 0.6
    grip = 400.0
    drift_friction = 330.0
    rolling_resistance = 0.4


class Sand(Terrain):
    """Sable : la voiture s'enlise (forte résistance au roulement)."""

    name = "Sable"
    color = (222, 196, 128)
    traction = 0.5
    grip = 480.0
    drift_friction = 400.0
    rolling_resistance = 1.6


class Ice(Terrain):
    """Glace : très peu de traction, la voiture dérape presque tout le temps."""

    name = "Glace"
    color = (170, 222, 240)
    traction = 0.25
    grip = 60.0
    drift_friction = 30.0
    rolling_resistance = 0.05


class Void(Terrain):
    """Vide : la voiture tombe et repart de son dernier point de passage."""

    name = "Vide"
    color = (10, 10, 16)

    def on_car(self, model, car) -> None:
        model.race.respawn(car)


class Wall(Terrain):
    """Mur : terrain infranchissable, la voiture rebondit dessus."""

    name = "Mur"
    color = (96, 100, 112)
    solid = True


class Tree(Wall):
    """Arbre : obstacle infranchissable, comme un mur mais dessiné autrement."""

    name = "Arbre"
    color = (40, 110, 52)
