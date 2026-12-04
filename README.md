# Kart Racer 2D

Projet de POO : jeu de course de voitures en 2D pour deux joueurs sur un seul clavier,
inspiré de Mario Kart et de Trackmania. Écrit en Python avec pygame, organisé selon
l'architecture Modèle-Vue-Contrôleur.

Groupe : Rafik AMIRI, Mchanna Khalil

## Installation et lancement

Python 3.10 ou plus récent est nécessaire.

```bash
git clone <url-du-depot>
cd <nom-du-depot>
python -m venv .venv
# Windows : .venv\Scripts\activate      Linux / macOS : source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Tests du modèle (facultatif, sans fenêtre) :

```bash
pip install pytest
python -m pytest
```

## Commandes

| Action                | Joueur 1 | Joueur 2      |
|-----------------------|----------|---------------|
| Accélérer             | Z ou W   | Flèche haut   |
| Freiner / reculer     | S        | Flèche bas    |
| Tourner à gauche      | Q ou A   | Flèche gauche |
| Tourner à droite      | D        | Flèche droite |
| Utiliser l'objet      | Espace   | Entrée        |
| Retour au checkpoint  | R        | Shift droit   |

Échap ou P met la course en pause. Dans les menus : flèches pour choisir, Entrée pour valider,
Échap pour revenir en arrière. Au choix des voitures, le joueur 1 change de voiture avec Q / D
et le joueur 2 avec les flèches gauche / droite.

## Fonctionnalités

**Dynamique des voitures** (`model/car.py`)
- Accélération, freinage, marche arrière (le virage s'inverse en marche arrière).
- Braquage progressif : gauche augmente l'angle de braquage, droite le diminue. L'angle
  maximal diminue avec la vitesse.
- Dérapage automatique : la vitesse est décomposée en une partie dans l'axe de la voiture et
  une partie latérale. Les pneus peuvent annuler au plus `grip × dt` de vitesse latérale par
  frame ; au-delà la voiture dérape et seul le frottement de dérapage la ralentit.
- Frottement de l'air (en v²) et résistance du terrain.

**Terrains** (`model/terrain.py`) : route, herbe, terre, glace, sable (la voiture s'enlise),
vide (retour au dernier checkpoint, l'extérieur de la carte compte comme du vide),
murs et arbres infranchissables avec collisions.

**Blocs** (`model/blocks.py`) : départ, checkpoints (à passer dans l'ordre), ligne d'arrivée,
boost, bloc d'objet, direction bloquée, freins bloqués, moteur coupé, reset des effets,
tremplin (la voiture saute et peut passer au-dessus du vide).

**Objets** (`model/items.py`) tirés selon leur rareté
(commun 60 %, rare 25 %, épique 12 %, légendaire 3 %) : champignon, banane, bombe,
inverseur (inverse la direction de l'adversaire pendant 4 s), étoile, carapace bleue.

**Voitures** : 4 voitures avec un design différent et des valeurs différentes d'accélération,
de maniabilité, d'aérodynamisme et d'adhérence des pneus.

**Interface** : menu principal, écran des commandes, choix du circuit (aperçu), choix des
voitures, compte à rebours, HUD (tour, checkpoints, vitesse, terrain, objet, effets),
pause, écran de victoire. 3 circuits : Plaine, Glacier, Canyon.

## Architecture

```
main.py                     point d'entrée
constants.py                tailles, couleurs, états du jeu
model/                      données et règles du jeu (n'utilise pas pygame)
    game_model.py           GameModel : état global, mise à jour à chaque frame
    car.py                  CarSpec, Car : caractéristiques et physique des voitures
    terrain.py              Terrain et ses sous-classes
    blocks.py               TrackBlock (abstraite) et ses sous-classes
    road_tile.py            RoadTile : une case (terrain + bloc)
    circuit.py              Circuit : grille construite à partir d'une carte texte
    race_manager.py         RaceManager, PlayerProgress : tours, checkpoints, vainqueur
    items.py                Item (abstraite), objets, ItemFactory
    hazards.py              Hazard (abstraite), BananaPeel, Bomb
    vector.py               Vec2 : vecteur 2D
view/
    game_view.py            GameView : dessine chaque écran
    sprites.py              dessin des cases, des voitures et des icônes
controller/
    game_controller.py      GameController : boucle principale et automate des écrans
    input_handler.py        InputHandler : touches maintenues des deux joueurs
tests/test_model.py         tests du modèle
docs/                       diagramme de classes UML
```

Le diagramme de classes est dans `docs/diagramme_classes.png`
(source : `docs/diagramme_classes.dot`).

Héritage : `Terrain`, `TrackBlock`, `Item` et `Hazard` sont des classes parentes.
`TrackBlock`, `Item` et `Hazard` sont abstraites.

### Automate des écrans

```mermaid
stateDiagram-v2
    [*] --> MENU
    MENU --> CIRCUIT_SELECT : Entrée sur "Jouer"
    MENU --> HELP : Entrée sur "Commandes"
    HELP --> MENU : Entrée / Échap
    CIRCUIT_SELECT --> CAR_SELECT : Entrée
    CIRCUIT_SELECT --> MENU : Échap
    CAR_SELECT --> COUNTDOWN : Entrée
    CAR_SELECT --> CIRCUIT_SELECT : Échap
    COUNTDOWN --> RACING : fin du décompte
    COUNTDOWN --> MENU : Échap
    RACING --> PAUSED : Échap / P
    PAUSED --> RACING : Échap / P
    PAUSED --> MENU : M
    RACING --> FINISHED : un joueur a fini tous ses tours
    FINISHED --> COUNTDOWN : Entrée (rejouer)
    FINISHED --> MENU : Échap
```

## Créer un circuit

Un circuit est une liste de chaînes de caractères (voir `model/circuit.py`) :

| Caractère | Case | Caractère | Case |
|---|---|---|---|
| `.` | route | `1`, `2` | départ joueur 1 / 2 |
| `G` | herbe | `a`, `b`, `c`... | checkpoints, dans l'ordre |
| `D` | terre | `F` | ligne d'arrivée |
| `S` | sable | `B` | boost |
| `I` | glace | `?` | bloc d'objet |
| `V` | vide | `L` / `K` / `M` | direction bloquée / freins bloqués / moteur coupé |
| `#` | mur | `R` | reset des effets |
| `T` | arbre | `J` | tremplin |

Plusieurs cases avec la même lettre forment un seul checkpoint (une ligne en travers de la piste).
Il suffit ensuite d'ajouter `Circuit("Nom", CARTE, total_laps=2)` dans `available_circuits()`.

## Déclaration d'utilisation de l'IA

<!-- À relire par le groupe : chaque ligne doit correspondre à ce que vous avez réellement fait. -->

Nous avons utilisé un assistant d'IA (LLM) :
- pour expliquer certaines parties du sujet : oui ;
- pour la conception (choix des classes) : oui, pour proposer et discuter une organisation ;
- pour écrire du code : oui, une partie du code a été générée puis relue, testée et modifiée ;
- pour le débogage : oui ;
- pour les commentaires et docstrings : oui, relus et reformulés ;
- pour le diagramme de classes UML : oui, pour générer le fichier Graphviz à partir du code.

Nous avons relu l'ensemble du code et nous sommes capables d'expliquer chaque partie.
