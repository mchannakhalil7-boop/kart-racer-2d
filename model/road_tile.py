"""Une case du circuit."""

from constants import TILE_SIZE


class RoadTile:
    """Case de la grille : un terrain et, éventuellement, un bloc."""

    def __init__(self, col: int, row: int, terrain, block=None):
        self.col = col
        self.row = row
        self.terrain = terrain
        self.block = block

    def center(self) -> tuple[float, float]:
        """Coordonnées (en pixels, dans le repère du circuit) du centre de la case."""
        return (
            self.col * TILE_SIZE + TILE_SIZE / 2,
            self.row * TILE_SIZE + TILE_SIZE / 2,
        )
