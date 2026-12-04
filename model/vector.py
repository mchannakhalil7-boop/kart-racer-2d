"""Vecteur 2D utilisé par le modèle (positions et vitesses)."""

import math


class Vec2:
    """Vecteur à deux composantes x et y.

    Le modèle utilise cette classe à la place de pygame.Vector2 pour ne pas
    dépendre de pygame (le modèle peut ainsi être testé sans fenêtre).
    """

    def __init__(self, x: float = 0.0, y: float = 0.0):
        self.x = x
        self.y = y

    def __add__(self, other: "Vec2") -> "Vec2":
        return Vec2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: "Vec2") -> "Vec2":
        return Vec2(self.x - other.x, self.y - other.y)

    def __mul__(self, k: float) -> "Vec2":
        return Vec2(self.x * k, self.y * k)

    def dot(self, other: "Vec2") -> float:
        """Produit scalaire."""
        return self.x * other.x + self.y * other.y

    def length(self) -> float:
        """Norme du vecteur."""
        return math.hypot(self.x, self.y)

    def copy(self) -> "Vec2":
        return Vec2(self.x, self.y)

    @staticmethod
    def from_angle(angle_deg: float) -> "Vec2":
        """Vecteur unitaire orienté selon angle_deg.

        Convention trigonométrique : 0° vers la droite, 90° vers le haut.
        Comme l'axe y de l'écran est dirigé vers le bas, on met un signe moins
        sur la composante y.
        """
        a = math.radians(angle_deg)
        return Vec2(math.cos(a), -math.sin(a))
