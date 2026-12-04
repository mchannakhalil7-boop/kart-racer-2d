"""Vue : dessine l'état du modèle avec pygame. La vue ne modifie jamais le modèle."""

import math

import pygame

from constants import (
    COLOR_ACCENT,
    COLOR_BG,
    COLOR_BORDER,
    COLOR_MUTED,
    COLOR_PANEL,
    COLOR_PANEL_LIGHT,
    COLOR_TEXT,
    MAP_OFFSET_X,
    MAP_OFFSET_Y,
    TILE_SIZE,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
    GameState,
)
from model.car import CAR_SPECS
from model.game_model import MENU_OPTIONS
from model.hazards import BananaPeel, Bomb
from view.sprites import build_car_surface, build_circuit_surface, draw_item_icon

# Nombre maximum de traces de pneus gardées à l'écran pour chaque voiture
MAX_SKID_MARKS = 160


class GameView:
    """Dessine les menus, le circuit, les voitures, les pièges et le HUD."""

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font_big = pygame.font.Font(None, 96)
        self.font_title = pygame.font.Font(None, 56)
        self.font = pygame.font.Font(None, 30)
        self.font_small = pygame.font.Font(None, 22)
        # Images mises en cache pour ne pas tout redessiner à chaque frame
        self.circuit_cache = {}
        self.car_cache = {}
        # Traces de dérapage : uniquement visuelles, donc gardées dans la vue
        self.skid_marks = {1: [], 2: []}
        self.time = 0.0

    def draw(self, model) -> None:
        """Dessine l'écran correspondant à l'état courant du jeu."""
        self.time += 1 / 60
        self.screen.fill(COLOR_BG)
        state = model.state

        if state == GameState.MENU:
            self.draw_menu(model)
        elif state == GameState.HELP:
            self.draw_help()
        elif state == GameState.CIRCUIT_SELECT:
            self.draw_circuit_select(model)
        elif state == GameState.CAR_SELECT:
            self.draw_car_select(model)
        else:
            self.draw_race(model)
            if state == GameState.COUNTDOWN:
                self.draw_countdown(model)
            elif state == GameState.PAUSED:
                self.draw_overlay("PAUSE", "Echap : reprendre     M : menu principal")
            elif state == GameState.FINISHED:
                winner = model.car_of(model.race.winner_id)
                self.draw_overlay(
                    f"JOUEUR {winner.player_id} GAGNE !",
                    "Entree : rejouer     Echap : menu principal",
                    winner.spec.color,
                )
        pygame.display.flip()

    # ---------- Menus ----------

    def draw_menu(self, model) -> None:
        self.draw_title_background()
        self.text_center("KART RACER 2D", 130, self.font_big, COLOR_ACCENT)
        self.text_center("Course a deux joueurs sur un seul clavier", 195, self.font, COLOR_MUTED)
        for i, option in enumerate(MENU_OPTIONS):
            self.button(option, 270 + i * 75, i == model.menu_index)
        self.text_center(
            "Haut / Bas : choisir      Entree : valider", 690, self.font_small, COLOR_MUTED
        )

    def draw_title_background(self) -> None:
        """Décor du menu : une piste en perspective et deux voitures qui défilent."""
        pygame.draw.rect(self.screen, (40, 42, 52), (0, 540, WINDOW_WIDTH, 120))
        for i in range(0, WINDOW_WIDTH, 80):
            x = (i - self.time * 300) % WINDOW_WIDTH
            pygame.draw.rect(self.screen, (230, 230, 230), (x, 597, 40, 6))
        for i, spec in enumerate(CAR_SPECS):
            x = (self.time * (180 + 40 * i) + i * 330) % (WINDOW_WIDTH + 200) - 100
            car = self.car_image(spec, 1.5)
            self.screen.blit(car, car.get_rect(center=(x, 565 if i % 2 == 0 else 630)))

    def draw_help(self) -> None:
        self.text_center("COMMANDES", 80, self.font_title, COLOR_ACCENT)
        rows = [
            ("Action", "Joueur 1", "Joueur 2"),
            ("Accelerer", "Z ou W", "Fleche haut"),
            ("Freiner / reculer", "S", "Fleche bas"),
            ("Tourner a gauche", "Q ou A", "Fleche gauche"),
            ("Tourner a droite", "D", "Fleche droite"),
            ("Utiliser l'objet", "Espace", "Entree"),
            ("Retour au checkpoint", "R", "Shift droit"),
        ]
        for i, (action, p1, p2) in enumerate(rows):
            y = 160 + i * 44
            color = COLOR_ACCENT if i == 0 else COLOR_TEXT
            self.text(action, 260, y, self.font, color)
            self.text(p1, 620, y, self.font, color)
            self.text(p2, 860, y, self.font, color)
        blocks = (
            "Blocs : C = checkpoint, B = boost, ? = objet, D = direction bloquee, "
            "K = freins bloques, M = moteur coupe, R = reset, J = tremplin"
        )
        self.text_center(blocks, 500, self.font_small, COLOR_MUTED)
        self.text_center("Echap / P : pause pendant la course", 535, self.font_small, COLOR_MUTED)
        self.text_center("Entree ou Echap : retour", 640, self.font_small, COLOR_MUTED)

    def draw_circuit_select(self, model) -> None:
        self.text_center("CHOIX DU CIRCUIT", 60, self.font_title, COLOR_ACCENT)
        for i, circuit in enumerate(model.circuits):
            rect = pygame.Rect(80, 150 + i * 80, 300, 60)
            selected = i == model.selected_circuit_index
            pygame.draw.rect(
                self.screen, COLOR_PANEL_LIGHT if selected else COLOR_PANEL, rect, border_radius=10
            )
            pygame.draw.rect(
                self.screen, COLOR_ACCENT if selected else COLOR_BORDER, rect, 2, border_radius=10
            )
            self.text(
                circuit.name,
                rect.x + 20,
                rect.y + 12,
                self.font,
                COLOR_ACCENT if selected else COLOR_TEXT,
            )
            self.text(
                f"{circuit.total_laps} tours",
                rect.x + 20,
                rect.y + 38,
                self.font_small,
                COLOR_MUTED,
            )

        circuit = model.circuits[model.selected_circuit_index]
        preview = self.circuit_image(circuit, 30)
        x = 450
        y = 130
        self.screen.blit(preview, (x, y))
        pygame.draw.rect(
            self.screen, COLOR_BORDER, (x, y, preview.get_width(), preview.get_height()), 2
        )
        self.text_center(
            "Gauche / Droite : changer     Entree : valider     Echap : retour",
            660,
            self.font_small,
            COLOR_MUTED,
        )

    def draw_car_select(self, model) -> None:
        self.text_center("CHOIX DES VOITURES", 60, self.font_title, COLOR_ACCENT)
        max_values = {
            "acceleration": max(spec.acceleration for spec in CAR_SPECS),
            "handling": max(spec.handling for spec in CAR_SPECS),
            "top_speed": max(self.top_speed(spec) for spec in CAR_SPECS),
            "tire_grip": max(spec.tire_grip for spec in CAR_SPECS),
        }
        for player_id, keys in ((1, "Q / D"), (2, "Gauche / Droite")):
            spec = CAR_SPECS[model.selected_cars[player_id]]
            cx = 340 if player_id == 1 else 940
            panel = pygame.Rect(cx - 250, 120, 500, 480)
            pygame.draw.rect(self.screen, COLOR_PANEL, panel, border_radius=16)
            pygame.draw.rect(self.screen, spec.color, panel, 2, border_radius=16)
            self.text_at(f"Joueur {player_id}", cx, 155, self.font_title, COLOR_TEXT)

            car = pygame.transform.rotate(self.car_image(spec, 3.5), 90)
            self.screen.blit(car, car.get_rect(center=(cx, 290)))
            self.text_at(f"< {spec.name} >", cx, 420, self.font, spec.color)

            stats = [
                ("Acceleration", spec.acceleration / max_values["acceleration"]),
                ("Maniabilite", spec.handling / max_values["handling"]),
                ("Vitesse max", self.top_speed(spec) / max_values["top_speed"]),
                ("Adherence", spec.tire_grip / max_values["tire_grip"]),
            ]
            for i, (label, ratio) in enumerate(stats):
                y = 455 + i * 28
                self.text(label, cx - 200, y, self.font_small, COLOR_MUTED)
                pygame.draw.rect(
                    self.screen, COLOR_PANEL_LIGHT, (cx - 50, y + 2, 230, 12), border_radius=6
                )
                pygame.draw.rect(
                    self.screen, spec.color, (cx - 50, y + 2, int(230 * ratio), 12), border_radius=6
                )
            self.text_at(keys, cx, 580, self.font_small, COLOR_TEXT)
        self.text_center(
            "Entree : lancer la course     Echap : retour", 660, self.font_small, COLOR_MUTED
        )

    @staticmethod
    def top_speed(spec) -> float:
        """Vitesse max théorique sur route : accélération = frottement de l'air."""
        return math.sqrt(spec.acceleration / spec.aero_drag)

    # ---------- Course ----------

    def draw_race(self, model) -> None:
        circuit = model.circuit
        self.screen.blit(self.circuit_image(circuit, TILE_SIZE), (MAP_OFFSET_X, MAP_OFFSET_Y))
        self.draw_skid_marks(model)
        for hazard in model.hazards:
            self.draw_hazard(hazard)
        for car in model.cars:
            self.draw_car(car)
        self.draw_top_bar(model)
        self.draw_hud(model)

    def draw_skid_marks(self, model) -> None:
        """Mémorise et dessine les traces laissées par les voitures qui dérapent."""
        for car in model.cars:
            marks = self.skid_marks[car.player_id]
            if model.state == GameState.RACING and car.is_drifting and car.jump_time == 0:
                marks.append((car.position.x, car.position.y))
                if len(marks) > MAX_SKID_MARKS:
                    marks.pop(0)
            if model.state == GameState.COUNTDOWN:
                marks.clear()
            for x, y in marks:
                pygame.draw.circle(
                    self.screen, (35, 35, 38), (int(MAP_OFFSET_X + x), int(MAP_OFFSET_Y + y)), 3
                )

    def draw_car(self, car) -> None:
        """Dessine une voiture tournée selon son angle, avec ses effets visuels."""
        x = MAP_OFFSET_X + car.position.x
        y = MAP_OFFSET_Y + car.position.y
        scale = 1.0 + 0.5 * math.sin(math.pi * car.jump_time / 0.8) if car.jump_time > 0 else 1.0

        image = pygame.transform.rotate(self.car_image(car.spec, scale), car.angle)
        if car.jump_time > 0:
            # Ombre au sol pendant le saut
            shadow = pygame.Surface((30, 18), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow, (0, 0, 0, 90), shadow.get_rect())
            self.screen.blit(shadow, shadow.get_rect(center=(x + 8, y + 10)))
        if car.star_time > 0:
            hue = int(self.time * 600) % 360
            glow = pygame.Color(0)
            glow.hsva = (hue, 80, 100, 100)
            pygame.draw.circle(self.screen, glow, (int(x), int(y)), 26, 4)
        self.screen.blit(image, image.get_rect(center=(x, y)))

        if car.stun_time > 0:
            for k in range(3):
                a = self.time * 6 + k * 2.1
                pygame.draw.circle(
                    self.screen,
                    (255, 230, 80),
                    (int(x + 16 * math.cos(a)), int(y - 22 + 5 * math.sin(a))),
                    3,
                )
        label = self.font_small.render(f"J{car.player_id}", True, car.spec.color)
        self.screen.blit(label, label.get_rect(center=(x, y - 26)))

    def draw_hazard(self, hazard) -> None:
        x = int(MAP_OFFSET_X + hazard.position.x)
        y = int(MAP_OFFSET_Y + hazard.position.y)
        if isinstance(hazard, BananaPeel):
            pygame.draw.arc(
                self.screen, (255, 220, 50), (x - 11, y - 11, 22, 22), math.pi, 2 * math.pi, 6
            )
            pygame.draw.circle(self.screen, (120, 90, 20), (x - 10, y), 2)
        elif isinstance(hazard, Bomb):
            if hazard.exploded:
                ratio = 1 - hazard.explosion_time / Bomb.EXPLOSION_DISPLAY_TIME
                radius = int(hazard.radius * (0.4 + 0.6 * ratio))
                pygame.draw.circle(self.screen, (255, 150, 40), (x, y), radius)
                pygame.draw.circle(self.screen, (255, 240, 150), (x, y), radius // 2)
            elif hazard.target is not None:
                # Carapace bleue : cible qui se resserre au-dessus de l'adversaire
                pygame.draw.circle(self.screen, (60, 120, 255), (x, y), int(hazard.radius), 2)
                pygame.draw.circle(
                    self.screen, (60, 120, 255), (x, y), int(20 + 40 * hazard.timer), 3
                )
            else:
                pygame.draw.circle(self.screen, (255, 80, 60), (x, y), int(hazard.radius), 1)
                pygame.draw.circle(self.screen, (25, 25, 30), (x, y), 10)
                blink = (255, 60, 40) if int(self.time * 8) % 2 else (255, 220, 120)
                pygame.draw.circle(self.screen, blink, (x + 6, y - 9), 3)

    def draw_top_bar(self, model) -> None:
        self.text(f"{model.circuit.name}", MAP_OFFSET_X, 18, self.font_title, COLOR_ACCENT)
        minutes = int(model.race.race_time // 60)
        seconds = model.race.race_time % 60
        self.text(f"Temps {minutes:02d}:{seconds:05.2f}", 420, 26, self.font, COLOR_TEXT)

    def draw_hud(self, model) -> None:
        """Panneau à droite : tour, checkpoints, vitesse, objet et effets de chaque joueur."""
        x = MAP_OFFSET_X + model.circuit.cols * TILE_SIZE + 14
        width = WINDOW_WIDTH - x - 14
        leader = model.race.leader()
        for i, car in enumerate(model.cars):
            progress = model.race.progress[car.player_id]
            y = MAP_OFFSET_Y + i * 300
            panel = pygame.Rect(x, y, width, 288)
            pygame.draw.rect(self.screen, COLOR_PANEL, panel, border_radius=12)
            pygame.draw.rect(self.screen, car.spec.color, panel, 2, border_radius=12)

            title = f"Joueur {car.player_id}"
            if leader is car and progress.lap + progress.next_checkpoint > 0:
                title += "  (1er)"
            self.text(title, x + 14, y + 12, self.font, car.spec.color)
            self.text(car.spec.name, x + 14, y + 40, self.font_small, COLOR_MUTED)

            lap = min(progress.lap + 1, model.circuit.total_laps)
            self.text(
                f"Tour {lap}/{model.circuit.total_laps}", x + 14, y + 66, self.font, COLOR_TEXT
            )
            self.text(
                f"Checkpoint {progress.next_checkpoint}/{model.circuit.checkpoint_count}",
                x + 14,
                y + 94,
                self.font_small,
                COLOR_TEXT,
            )

            # Barre de vitesse
            speed_ratio = min(1.0, car.speed() / 450.0)
            pygame.draw.rect(
                self.screen, COLOR_PANEL_LIGHT, (x + 14, y + 120, 150, 10), border_radius=5
            )
            pygame.draw.rect(
                self.screen,
                COLOR_ACCENT,
                (x + 14, y + 120, int(150 * speed_ratio), 10),
                border_radius=5,
            )
            self.text(f"{car.speed():.0f}", x + 172, y + 116, self.font_small, COLOR_MUTED)

            tile = model.circuit.get_tile_at(car.position.x, car.position.y)
            terrain_name = tile.terrain.name if tile is not None else "Vide"
            self.text(f"Terrain : {terrain_name}", x + 14, y + 140, self.font_small, COLOR_TEXT)

            # Case de l'objet
            box = pygame.Rect(x + width - 76, y + 60, 60, 60)
            pygame.draw.rect(self.screen, COLOR_PANEL_LIGHT, box, border_radius=10)
            pygame.draw.rect(self.screen, COLOR_BORDER, box, 2, border_radius=10)
            if car.item is not None:
                draw_item_icon(self.screen, car.item.name, box.center, 40)
                self.text_at(
                    car.item.name, box.centerx, box.bottom + 12, self.font_small, COLOR_TEXT
                )

            effects = self.effects_of(car)
            self.text("Effets :", x + 14, y + 168, self.font_small, COLOR_MUTED)
            for k, (label, color) in enumerate(effects[:5]):
                self.text(label, x + 24, y + 190 + k * 19, self.font_small, color)

        self.text("Echap : pause", x, WINDOW_HEIGHT - 30, self.font_small, COLOR_MUTED)

    @staticmethod
    def effects_of(car) -> list[tuple[str, tuple]]:
        """Liste des effets actifs d'une voiture, avec une couleur pour chacun."""
        effects = []
        if car.is_drifting:
            effects.append(("Derapage", (200, 200, 200)))
        if car.boost_time > 0:
            effects.append(("Boost", (80, 220, 255)))
        if car.star_time > 0:
            effects.append((f"Etoile {car.star_time:.1f}s", (255, 215, 40)))
        if car.stun_time > 0:
            effects.append(("Assomme", (255, 120, 80)))
        if car.inverted_time > 0:
            effects.append((f"Commandes inversees {car.inverted_time:.1f}s", (190, 110, 255)))
        if car.jump_time > 0:
            effects.append(("Saut", (255, 240, 120)))
        if car.steering_locked:
            effects.append(("Direction bloquee", (255, 120, 120)))
        if car.brakes_locked:
            effects.append(("Freins bloques", (255, 160, 90)))
        if car.engine_off:
            effects.append(("Moteur coupe", (220, 110, 255)))
        if not effects:
            effects.append(("-", COLOR_MUTED))
        return effects

    def draw_countdown(self, model) -> None:
        number = math.ceil(model.countdown)
        size = 1.0 + (number - model.countdown) * 0.6
        font = pygame.font.Font(None, int(160 * size))
        self.text_center(str(number), WINDOW_HEIGHT // 2 - 20, font, COLOR_ACCENT)

    def draw_overlay(self, title: str, subtitle: str, color=COLOR_ACCENT) -> None:
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((8, 10, 18, 190))
        self.screen.blit(overlay, (0, 0))
        self.text_center(title, 300, self.font_big, color)
        self.text_center(subtitle, 390, self.font, COLOR_TEXT)

    # ---------- Outils ----------

    def circuit_image(self, circuit, tile_size: int) -> pygame.Surface:
        key = (circuit.name, tile_size)
        if key not in self.circuit_cache:
            self.circuit_cache[key] = build_circuit_surface(circuit, tile_size, self.font)
        return self.circuit_cache[key]

    def car_image(self, spec, scale: float) -> pygame.Surface:
        key = (spec.name, round(scale, 2))
        if key not in self.car_cache:
            self.car_cache[key] = build_car_surface(spec, scale)
        return self.car_cache[key]

    def button(self, label: str, y: int, selected: bool) -> None:
        rect = pygame.Rect(WINDOW_WIDTH // 2 - 170, y, 340, 56)
        pygame.draw.rect(
            self.screen, COLOR_PANEL_LIGHT if selected else COLOR_PANEL, rect, border_radius=12
        )
        pygame.draw.rect(
            self.screen, COLOR_ACCENT if selected else COLOR_BORDER, rect, 2, border_radius=12
        )
        self.text_at(
            label, rect.centerx, rect.centery, self.font, COLOR_ACCENT if selected else COLOR_TEXT
        )

    def text(self, text: str, x: int, y: int, font, color) -> None:
        self.screen.blit(font.render(text, True, color), (x, y))

    def text_at(self, text: str, cx: int, cy: int, font, color) -> None:
        surface = font.render(text, True, color)
        self.screen.blit(surface, surface.get_rect(center=(cx, cy)))

    def text_center(self, text: str, cy: int, font, color) -> None:
        self.text_at(text, WINDOW_WIDTH // 2, cy, font, color)
