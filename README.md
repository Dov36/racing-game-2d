# Jeu de course 2D

Jeu de course de voitures en 2D, vu de dessus, pour **deux joueurs sur un même clavier**, inspiré de Mario Kart.
Projet de programmation orientée objet (Python, pygame) réalisé par Isaac, Timothé et Dov
dans le cadre de l'UE UM4RBT11.


## Fonctionnalités

- Menu pour choisir parmi **3 circuits**

- **2 joueurs** sur le même clavier, avec collisions entre les deux voitures

- Physique des voitures : accélération, freinage, marche arrière, virages, frottements de l'air

- **Dérapage automatique** qui dépend du terrain

- 4 terrains (plus le vide) : route, herbe, terre, glace avec chacun une traction, une adhérence et des frottements différents

- **Vide** et sortie de la carte : chute animée, puis retour au dernier point de passage

- Points de passage, ligne d'arrivée, comptage des tours, blocs de boost, chronomètre

- Écran de résultats avec le gagnant, le temps de chaque tour et le temps de course total

- Textures des terrains, voitures avec roues, traces de dérapage 


## Installation

Prérequis : **Python 3.10 ou plus récent**. Attention problème de compatibilité avec Python 3.14 et 3.15, pygame n'est pas officiellement compatible. Il est toutefois possible d'utiliser pygame-ce, une version non officielle entretenue par la communauté.

```bash
git clone https://github.com/Dov36/racing-game-2d.git
cd racing-game-2d
python -m venv .venv
```

Activer l'environnement virtuel :

```bash
source .venv/bin/activate      # Linux / macOS
.venv\Scripts\activate         # Windows
```

Puis installer les dépendances :

```bash
pip install -r requirements.txt
```

Le jeu utilise **pygame**. 

Pour les versions plus récentes de python utiliser pygame-ce :

```bash
pip install pygame-ce
```

> **Problème d'installation ?** Si vous aviez déjà installé `pygame`, désinstallez-le avant (les deux paquets
> sont en conflit) : `pip uninstall pygame`, puis relancez `pip install pygame-ce`.


## Lancement

```bash
python main.py
```

## Commandes

| Action | Joueur 1 | Joueur 2 |
|---|---|---|
| Accélérer | `Z` ou `W` | `↑` |
| Freiner / marche arrière | `S` | `↓` |
| Tourner à gauche | `Q` ou `A` | `←` |
| Tourner à droite | `D` | `→` |

| Écran | Touches |
|---|---|
| Menu | `←` `→` changer de circuit · `Entrée` jouer · `Échap` quitter |
| Course | `Échap` retour au menu |
| Résultats | `Entrée` rejouer · `Échap` retour au menu |

## Circuits

| Circuit | Tours | Terrains | Particularité |
|---|---|---|---|
| Anneau | 3 | route, herbe, terre, glace | boucle avec les quatre terrains : herbe en haut à droite, terre à gauche, glace en bas |
| Glacier | 3 | route, glace | presque entièrement sur la glace : les voitures glissent beaucoup |
| Prairie | 3 | route, herbe, terre | surtout de l'herbe et de la terre, la route ne couvre que le départ |


## Règles du jeu

- Chaque joueur part de son bloc de départ (`1` pour le joueur 1, `2` pour le joueur 2).

- **Points de passage** (cases à cadre jaune) : un tour ne compte que si le joueur est passé par *tous* les points de passage avant de retraverser la **ligne d'arrivée** (damier noir et blanc). Deux cases voisines forment un seul point de passage.

- Le **premier joueur** qui termine tous ses tours gagne la course.

- **Boost** (carré orange) : pousse la voiture vers l'avant.

- **Vide** ou sortie de la carte : la voiture tombe, puis réapparaît à vitesse nulle sur le dernier point de passage franchi (ou sur sa case de départ si elle n'en a franchi aucun).

- **Terrains** : la route offre la meilleure adhérence, l'herbe et la terre ralentissent et font déraper plus facilement, la glace n'accroche presque pas.

- **Collisions** : les deux voitures se repoussent quand elles se touchent.

## Architecture du code

Le projet suit le patron **MVC** (modèle - vue - contrôleur) :

```
main.py                      point d'entrée du jeu
constants.py                 constantes (tailles, physique) et états du jeu (menu, course, résultats)
model/                       MODÈLE : les données et les règles, sans dessin ni clavier
├── game_model.py            état du jeu, choix du circuit, mise à jour de chaque frame, collisions
├── car.py                   voiture : position, vitesse, dérapage, chute
├── terrain.py               terrains (classe abstraite Terrain, puis DrivableTerrain et HoleTerrain)
├── circuit.py               grille de cases construite à partir d'un texte
├── road_tile.py             une case du circuit
├── tracks.py                description des 3 circuits sous forme de texte
├── race.py                  RaceManager : points de passage, tours, chronomètre, vainqueur
└── player.py                un joueur et sa voiture
view/
└── game_view.py             VUE : dessine le menu, la course et les résultats avec pygame
controller/                  CONTRÔLEUR : lit le clavier et pilote le modèle
├── game_controller.py       boucle principale et gestion des touches selon l'état du jeu
└── input_handler.py         correspondance touches ↔ actions des deux joueurs
```

- Le **modèle** ne connaît ni la vue ni le clavier.
- La **vue** lit le modèle pour dessiner, sans jamais le modifier.
- Le **contrôleur** transforme les touches en actions sur le modèle, puis demande à la vue de dessiner.

**Héritage** : `Terrain` est une classe abstraite ; `DrivableTerrain` (route, herbe, terre, glace) et `HoleTerrain` (vide)
en héritent et chaque terrain fixe ses propres paramètres physiques (traction, adhérence, frottements).

**Ajouter un circuit** : ajouter un dictionnaire dans la liste `TRACKS` de `model/tracks.py`. Un circuit est une grille de
12 lignes de 16 caractères : `R` route, `H` herbe, `T` terre, `G` glace, `.` vide, `C` point de passage, `L` ligne
d'arrivée, `1` et `2` départs des joueurs, `B` boost. Il doit contenir un `1`, un `2`, au moins une ligne d'arrivée `L`
et au moins un point de passage `C`.

## Répartition du travail

| Membre | Domaine | Fichiers principaux | Réalisations |
|---|---|---|---|
| Isaac | Véhicules et physique | `model/car.py`, `model/terrain.py`, `model/player.py`, `controller/input_handler.py`, `_draw_car` dans `view/game_view.py` | Voiture (accélération, freinage, marche arrière, virages, frottements), dérapage automatique selon le terrain, hiérarchie des terrains (`Terrain`, `DrivableTerrain`, `HoleTerrain`), lecture du clavier des deux joueurs, dessin des voitures et des traces de dérapage |
| Timothé | Circuits et règles de course | `model/tracks.py`, `model/circuit.py`, `model/road_tile.py`, `model/race.py`, `_draw_tile` dans `view/game_view.py`, `README.md` | Description des 3 circuits en texte, construction du circuit avec `Circuit.from_text`, cases, points de passage, comptage des tours, chronomètre et vainqueur (`RaceManager`), textures des terrains et bordures de route, README |
| Dov | Moteur de jeu et interface | `model/game_model.py`, `controller/game_controller.py`, `view/game_view.py` (menus, HUD, résultats), `main.py`, `constants.py` | Boucle de jeu, états du jeu (menu, course, résultats), choix du circuit, collisions entre les voitures, retour au dernier point de passage après une chute, compte à rebours, HUD, écran de résultats, intégration et tests |

Chaque membre a travaillé sur le modèle, la vue et le contrôleur de son domaine, et relu les pull requests d'un autre membre (Isaac relit Timothé, Timothé relit Dov, Dov relit Isaac).


## Utilisation d'outils d'IA

Des outils d'IA, et plus particulièrement Claude, ont été utilisés tout au long de ce projet. 

Dans un premier temps l'ia nous a aidé à comprendre les enjeux du projet et nous répartir équitablement le travail. 

Les outils d'IA ont ensuite été utilisés à but pédagogique pour comprendre toutes les notions théoriques ainsi que la logique du code. 

Enfin Claude a été utilisé pour rédiger certaines parties de code et nous permettre de rendre un code propre, clair et rigoureux.

Ci-dessous une brève explication individuelle sur notre usage personnel de l'IA au niveau du code : 

- Timothé : 
	- Aide à la conception des textures afin d'obtenir des textures de meilleure qualité (autre qu'un bloc vert pour l'herbe ou gris pour l'asphalte par exemple).
	- Aide à la compréhension et à la structure de la méthode de classe "from_text" qui construit le circuit. 
	- Aide au débogage, expliquer ce qui ne marchait pas quand il y avait une erreur, comment le résoudre et comprendre pourquoi c'est arrivé.
	- Aide à la structure globale du code : comment organiser le code, nommer les constructeurs, méthodes et variables, faire des commentaires de code propres et synthétiques

- Isaac : 
	- Conception : comprendre la physique de la voiture et comment l'implémenter dans car.py et terrain.py (frottements, décomposition de la vitesse, virages)
	- Ecriture du code : ce qui concerne le dessin et la lecture du clavier avec la bibliothèque pygame dans game_view.py et input_handler.py
	- Débogage : essentiellement comprendre ce qui n'allait pas dans mon implémentation de la physique de la voiture dans car.py et terrain.py 

- Dov :
	- Conception : la boucle de jeu, l'automate des écrans (menu, course, résultats) et le découpage du travail en jalons.
	- Écriture du code : une grande partie de game_model.py, game_controller.py, constants.py et du menu, du bandeau d'informations et des résultats dans game_view.py.
	- Débogage et intégration : comprendre pourquoi le jeu plantait quand nos parties ne s'assemblaient pas, et résoudre les conflits de fusion.
	- Git : apprendre à utiliser les branches, les commits et les pull requests.


## Auteurs

Isaac Kohn, Timothé Croizet et Dov Costa.

