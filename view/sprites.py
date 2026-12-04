"""Fonctions de dessin des cases, des voitures et des icônes d'objets."""

import math
import random

import pygame

from model.blocks import (
    BoostBlock,
    CheckpointBlock,
    FinishBlock,
    ItemBlock,
    JumpBlock,
    StartBlock,
)
from model.terrain import Dirt, Grass, Ice, Sand, Tree, Void, Wall


def shade(color, amount: int):
    """Éclaircit (amount > 0) ou assombrit (amount < 0) une couleur."""
    return tuple(max(0, min(255, c + amount)) for c in color)


def draw_terrain(surface: pygame.Surface, tile, x: int, y: int, size: int) -> None:
    """Dessine le fond d'une case selon son terrain, avec un peu de texture."""
    terrain = tile.terrain
    rect = pygame.Rect(x, y, size, size)
    # Générateur aléatoire fixé par la position : la texture ne change pas d'une frame à l'autre.
    rng = random.Random(tile.col * 1000 + tile.row)

    if isinstance(terrain, Tree):
        pygame.draw.rect(surface, Grass.color, rect)
        center = (x + size // 2, y + size // 2)
        pygame.draw.circle(surface, (30, 70, 35), (center[0] + 3, center[1] + 3), size // 2 - 3)
        pygame.draw.circle(surface, terrain.color, center, size // 2 - 4)
        pygame.draw.circle(
            surface, shade(terrain.color, 35), (center[0] - 5, center[1] - 5), size // 5
        )
    elif isinstance(terrain, Wall):
        pygame.draw.rect(surface, terrain.color, rect)
        brick_h = size // 4
        for i in range(4):
            by = y + i * brick_h
            pygame.draw.line(surface, shade(terrain.color, -30), (x, by), (x + size, by))
            offset = (size // 2) * (i % 2)
            pygame.draw.line(
                surface, shade(terrain.color, -30), (x + offset, by), (x + offset, by + brick_h)
            )
    elif isinstance(terrain, Void):
        pygame.draw.rect(surface, terrain.color, rect)
        for _ in range(3):
            px, py = x + rng.randint(2, size - 3), y + rng.randint(2, size - 3)
            surface.set_at((px, py), (70, 70, 100))
    else:
        pygame.draw.rect(surface, terrain.color, rect)
        if isinstance(terrain, Ice):
            for _ in range(2):
                sx, sy = x + rng.randint(2, size - 14), y + rng.randint(4, size - 4)
                pygame.draw.line(surface, (235, 250, 255), (sx, sy), (sx + 10, sy - 4), 2)
        elif isinstance(terrain, (Grass, Dirt, Sand)):
            for _ in range(7):
                px, py = x + rng.randint(1, size - 2), y + rng.randint(1, size - 2)
                pygame.draw.circle(
                    surface, shade(terrain.color, rng.choice((-22, 18))), (px, py), 1
                )
        else:
            for _ in range(5):
                px, py = x + rng.randint(1, size - 2), y + rng.randint(1, size - 2)
                surface.set_at((px, py), shade(terrain.color, 14))


def draw_block(
    surface: pygame.Surface, tile, x: int, y: int, size: int, font: pygame.font.Font
) -> None:
    """Dessine le bloc d'une case (s'il y en a un) par-dessus le terrain."""
    block = tile.block
    if block is None:
        return
    rect = pygame.Rect(x, y, size, size)

    if isinstance(block, FinishBlock):
        square = size // 4
        for i in range(4):
            for j in range(4):
                color = (245, 245, 245) if (i + j) % 2 == 0 else (25, 25, 25)
                pygame.draw.rect(surface, color, (x + i * square, y + j * square, square, square))
    elif isinstance(block, CheckpointBlock):
        overlay = pygame.Surface((size, size), pygame.SRCALPHA)
        overlay.fill((*block.color, 70))
        surface.blit(overlay, rect)
        text = font.render(str(block.number + 1), True, block.color)
        surface.blit(text, text.get_rect(center=rect.center))
    elif isinstance(block, BoostBlock):
        pygame.draw.rect(surface, (30, 90, 120), rect.inflate(-6, -6), border_radius=6)
        for k in range(2):
            cx = x + 13 + k * 10
            points = [(cx, y + 11), (cx + 9, y + size // 2), (cx, y + size - 11)]
            pygame.draw.lines(surface, block.color, False, points, 3)
    elif isinstance(block, ItemBlock):
        box = rect.inflate(-10, -10)
        pygame.draw.rect(surface, (200, 130, 20), box.move(2, 2), border_radius=5)
        pygame.draw.rect(surface, block.color, box, border_radius=5)
        text = font.render("?", True, (90, 50, 0))
        surface.blit(text, text.get_rect(center=box.center))
    elif isinstance(block, JumpBlock):
        for k in range(4):
            stripe = pygame.Rect(x + 4, y + 4 + k * (size - 8) // 4, size - 8, (size - 8) // 8)
            pygame.draw.rect(surface, block.color, stripe)
        text = font.render("J", True, (60, 50, 10))
        surface.blit(text, text.get_rect(center=rect.center))
    elif isinstance(block, StartBlock):
        pygame.draw.rect(surface, block.color, rect.inflate(-8, -8), 2)
        text = font.render(block.symbol, True, block.color)
        surface.blit(text, text.get_rect(center=rect.center))
    else:
        # Blocs à effet spécial : un carré de couleur avec une lettre
        pygame.draw.rect(surface, shade(block.color, -90), rect.inflate(-6, -6), border_radius=6)
        pygame.draw.rect(surface, block.color, rect.inflate(-6, -6), 2, border_radius=6)
        text = font.render(block.symbol, True, block.color)
        surface.blit(text, text.get_rect(center=rect.center))


def build_circuit_surface(circuit, tile_size: int, font: pygame.font.Font) -> pygame.Surface:
    """Dessine tout le circuit une seule fois sur une surface (le circuit ne change pas)."""
    surface = pygame.Surface((circuit.cols * tile_size, circuit.rows * tile_size))
    for line in circuit.grid:
        for tile in line:
            x, y = tile.col * tile_size, tile.row * tile_size
            draw_terrain(surface, tile, x, y, tile_size)
            if tile_size >= 30:
                draw_block(surface, tile, x, y, tile_size, font)
            elif tile.block is not None:
                pygame.draw.rect(
                    surface, tile.block.color, (x + 2, y + 2, tile_size - 4, tile_size - 4)
                )
    return surface


def build_car_surface(spec, scale: float = 1.0) -> pygame.Surface:
    """Dessine la voiture vue de dessus, orientée vers la droite (angle 0).

    Chaque design (sport, formule, buggy, camion) a une forme différente.
    """
    w, h = 44, 26
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    body = spec.color
    dark = shade(body, -70)
    tire = (25, 25, 28)
    glass = (180, 220, 245)

    if spec.design == "formule":
        for wx in (6, 32):
            pygame.draw.rect(surf, tire, (wx, 1, 8, 6), border_radius=2)
            pygame.draw.rect(surf, tire, (wx, h - 7, 8, 6), border_radius=2)
        pygame.draw.rect(surf, dark, (40, 3, 4, h - 6))  # aileron avant
        pygame.draw.rect(surf, dark, (0, 2, 5, h - 4))  # aileron arrière
        pygame.draw.polygon(surf, body, [(4, 9), (30, 8), (42, 13), (30, 18), (4, 17)])
        pygame.draw.ellipse(surf, (20, 20, 24), (17, 9, 10, 8))  # pilote
    elif spec.design == "camion":
        for wx in (5, 30):
            pygame.draw.rect(surf, tire, (wx, 0, 9, 4))
            pygame.draw.rect(surf, tire, (wx, h - 4, 9, 4))
        pygame.draw.rect(surf, shade(body, -30), (1, 2, 28, h - 4), border_radius=2)  # benne
        pygame.draw.rect(surf, body, (30, 3, 13, h - 6), border_radius=4)  # cabine
        pygame.draw.rect(surf, glass, (37, 5, 4, h - 10))
        for k in range(3):
            pygame.draw.line(surf, dark, (5 + k * 8, 4), (5 + k * 8, h - 5), 2)
    elif spec.design == "buggy":
        for wx in (3, 30):
            pygame.draw.rect(surf, tire, (wx, 0, 11, 7), border_radius=3)
            pygame.draw.rect(surf, tire, (wx, h - 7, 11, 7), border_radius=3)
        pygame.draw.rect(surf, body, (6, 6, 34, h - 12), border_radius=6)
        pygame.draw.rect(surf, dark, (14, 4, 16, h - 8), 3, border_radius=3)  # arceau
        pygame.draw.circle(surf, (20, 20, 24), (22, h // 2), 4)
    else:  # sport
        for wx in (7, 30):
            pygame.draw.rect(surf, tire, (wx, 1, 8, 4))
            pygame.draw.rect(surf, tire, (wx, h - 5, 8, 4))
        pygame.draw.rect(surf, body, (2, 3, 41, h - 6), border_radius=8)
        pygame.draw.rect(surf, glass, (22, 6, 9, h - 12), border_radius=3)
        pygame.draw.rect(surf, dark, (0, 4, 5, h - 8))  # aileron
        pygame.draw.line(surf, shade(body, 60), (8, h // 2), (20, h // 2), 3)

    if scale != 1.0:
        surf = pygame.transform.smoothscale(surf, (int(w * scale), int(h * scale)))
    return surf


def draw_item_icon(
    surface: pygame.Surface, item_name: str, center: tuple[int, int], size: int
) -> None:
    """Petite icône de l'objet possédé, dessinée dans le HUD."""
    cx, cy = center
    r = size // 2
    if item_name == "Champignon":
        pygame.draw.rect(surface, (245, 230, 210), (cx - r // 3, cy, 2 * r // 3, r * 2 // 3))
        pygame.draw.ellipse(surface, (225, 50, 50), (cx - r, cy - r * 2 // 3, 2 * r, r * 4 // 3))
        pygame.draw.circle(surface, (255, 255, 255), (cx - r // 3, cy - r // 4), r // 5)
        pygame.draw.circle(surface, (255, 255, 255), (cx + r // 2, cy - r // 6), r // 6)
    elif item_name == "Banane":
        pygame.draw.arc(
            surface, (255, 220, 50), (cx - r, cy - r, 2 * r, 2 * r), math.pi, 2 * math.pi, r // 2
        )
    elif item_name == "Bombe":
        pygame.draw.circle(surface, (25, 25, 30), (cx, cy + 3), r - 3)
        pygame.draw.line(surface, (200, 160, 90), (cx + 4, cy - r + 6), (cx + 10, cy - r), 3)
        pygame.draw.circle(surface, (255, 140, 30), (cx + 11, cy - r), 3)
    elif item_name == "Inverseur":
        pygame.draw.circle(surface, (170, 80, 230), center, r - 2)
        pygame.draw.polygon(
            surface, (255, 255, 255), [(cx - 10, cy - 3), (cx - 2, cy - 9), (cx - 2, cy + 3)]
        )
        pygame.draw.polygon(
            surface, (255, 255, 255), [(cx + 10, cy + 3), (cx + 2, cy - 3), (cx + 2, cy + 9)]
        )
    elif item_name == "Étoile":
        points = []
        for k in range(10):
            radius = r if k % 2 == 0 else r * 0.45
            a = math.radians(-90 + k * 36)
            points.append((cx + radius * math.cos(a), cy + radius * math.sin(a)))
        pygame.draw.polygon(surface, (255, 215, 40), points)
    elif item_name == "Carapace bleue":
        pygame.draw.circle(surface, (50, 110, 240), center, r - 2)
        pygame.draw.circle(surface, (240, 240, 255), center, r // 3)
        for k in range(6):
            a = math.radians(k * 60)
            pygame.draw.circle(
                surface,
                (150, 190, 255),
                (cx + int(r * 0.6 * math.cos(a)), cy + int(r * 0.6 * math.sin(a))),
                3,
            )
