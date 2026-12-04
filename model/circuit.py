"""Le circuit : une grille de cases construite à partir d'une carte texte."""

from constants import TILE_SIZE
from model.blocks import (
    BoostBlock,
    BrakeLockBlock,
    CheckpointBlock,
    EngineOffBlock,
    FinishBlock,
    ItemBlock,
    JumpBlock,
    ResetBlock,
    StartBlock,
    SteeringLockBlock,
)
from model.road_tile import RoadTile
from model.terrain import Dirt, Grass, Ice, Road, Sand, Tree, Void, Wall

# Caractère de la carte -> classe du terrain
TERRAIN_CHARS = {
    ".": Road,
    "G": Grass,
    "D": Dirt,
    "S": Sand,
    "I": Ice,
    "V": Void,
    "#": Wall,
    "T": Tree,
}

# Caractère de la carte -> classe du bloc (ces blocs sont posés sur de la route).
# Les checkpoints sont notés a, b, c... dans l'ordre où il faut les passer.
BLOCK_CHARS = {
    "F": FinishBlock,
    "B": BoostBlock,
    "?": ItemBlock,
    "L": SteeringLockBlock,
    "K": BrakeLockBlock,
    "M": EngineOffBlock,
    "R": ResetBlock,
    "J": JumpBlock,
}


class Circuit:
    """Grille de cases (RoadTile) avec un nom et un nombre de tours."""

    def __init__(self, name: str, layout: list[str], total_laps: int, start_angle: float = 0.0):
        self.name = name
        self.total_laps = total_laps
        self.start_angle = start_angle
        self.grid = self.build_grid(layout)
        self.rows = len(self.grid)
        self.cols = len(self.grid[0])
        self.checkpoint_count = self.count_checkpoints()

    def build_grid(self, layout: list[str]) -> list[list[RoadTile]]:
        """Transforme la carte texte en une liste de lignes de RoadTile."""
        grid = []
        for row, line in enumerate(layout):
            if len(line) != len(layout[0]):
                raise ValueError(f"Ligne {row} du circuit {self.name} de mauvaise longueur")
            tiles = []
            for col, char in enumerate(line):
                tiles.append(self.make_tile(col, row, char))
            grid.append(tiles)
        return grid

    def make_tile(self, col: int, row: int, char: str) -> RoadTile:
        """Crée la case correspondant à un caractère de la carte."""
        if char in TERRAIN_CHARS:
            return RoadTile(col, row, TERRAIN_CHARS[char]())
        if char in ("1", "2"):
            block = StartBlock(int(char))
        elif "a" <= char <= "z":
            block = CheckpointBlock(ord(char) - ord("a"))
        elif char in BLOCK_CHARS:
            block = BLOCK_CHARS[char]()
        else:
            raise ValueError(f"Caractère inconnu dans le circuit : {char!r}")
        return RoadTile(col, row, Road(), block)

    def count_checkpoints(self) -> int:
        """Nombre de checkpoints différents (une ligne de 'a' compte pour un seul)."""
        numbers = set()
        for line in self.grid:
            for tile in line:
                if isinstance(tile.block, CheckpointBlock):
                    numbers.add(tile.block.number)
        return len(numbers)

    def get_tile(self, col: int, row: int) -> RoadTile | None:
        """Case à la colonne/ligne donnée, ou None en dehors de la grille."""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None

    def get_tile_at(self, x: float, y: float) -> RoadTile | None:
        """Case qui contient le point (x, y) exprimé en pixels."""
        if x < 0 or y < 0:
            return None
        return self.get_tile(int(x // TILE_SIZE), int(y // TILE_SIZE))

    def start_position(self, player_id: int) -> tuple[float, float]:
        """Centre de la case de départ du joueur."""
        for line in self.grid:
            for tile in line:
                if isinstance(tile.block, StartBlock) and tile.block.player_id == player_id:
                    return tile.center()
        raise ValueError(f"Pas de case de départ pour le joueur {player_id}")


PLAINE = [
    "########################",
    "#GGGGGGGGGGGGGGGGGGGGGG#",
    "#G.....1.F............G#",
    "#T.......F....B.?.....T#",
    "#G.....2.F............G#",
    "#G...GTTTTTTTTTTTTG...G#",
    "#T...GTVVVVVVVVVVTG...T#",
    "#GcccGTVVVVVVVVVVTGaaaG#",
    "#G...GTVVVVVVVVVVTG...G#",
    "#T...GTVVVVVVVVVVTG.B.T#",
    "#G...GTTTTTTTTTTTTG...G#",
    "#G..........b...DD....G#",
    "#T.....??...b...DD....T#",
    "#G..........b...DD....G#",
    "#GGGGGGGGGGGGGGGGGGGGGG#",
    "########################",
]

GLACIER = [
    "########################",
    "#SSSSSSSSSSSSSSSSSSSSSS#",
    "#S..1.F....IIIIIII....S#",
    "#S....F..B.IIIIIII.?..S#",
    "#S..2.F....IIIIIII....S#",
    "#ScccVVVVVVVVVVVVVVaaaS#",
    "#S...VVVVVVVVVVVVVVIIIS#",
    "#S...VVVVVVVVVVVVVVIIIS#",
    "#S...VVVVVVVVVVVVVVIIIS#",
    "#S...VVVVVVVVVVVVVVIIIS#",
    "#S...VVVVVVVVVVVVVV...S#",
    "#S...IIIRII.M..b......S#",
    "#S...IIIRII..L.b.?....S#",
    "#S...IIIRII.K..b......S#",
    "#SSSSSSSSSSSSSSSSSSSSSS#",
    "########################",
]

CANYON = [
    "########################",
    "#DDDDDDDDDDDDDDDDDDDDDD#",
    "#D..1.F....JVVV..?....D#",
    "#D..2.F....JVVV.......D#",
    "#D..SSSSSSSSSSSSSSSS..D#",
    "#D..SSSSSSSSSSSSSSSS..D#",
    "#D..SSSSTTTTTTTTSSSS..D#",
    "#DccSSSSTTTTTTTTSSSSaaD#",
    "#D..SSSSTTTTTTTTSSSS..D#",
    "#D..SSSSTTTTTTTTSSSS..D#",
    "#D..SSSSSSSSSSSSSSSS.BD#",
    "#D..SSSSSSSSSSSSSSSS..D#",
    "#D....?.......b.......D#",
    "#D.......VV...b.......D#",
    "#DDDDDDDDDDDDDDDDDDDDDD#",
    "########################",
]


def available_circuits() -> list[Circuit]:
    """Liste des circuits proposés dans le menu."""
    return [
        Circuit("Plaine", PLAINE, total_laps=3),
        Circuit("Glacier", GLACIER, total_laps=2),
        Circuit("Canyon", CANYON, total_laps=2),
    ]
