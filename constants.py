WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60

# --- Départ de la course ---
COUNTDOWN_FRAMES = 3 * FPS   # Durée du compte à rebours 3, 2, 1 (On compte en seconde).
GO_DISPLAY_FRAMES = FPS // 2  # Durée d'affichage de "GO !" : une demi-seconde.

TILE_SIZE = 64
GRID_COLS = 16
GRID_ROWS = 12

# --- Voiture ---
CAR_ACCELERATION = 0.05   # ajouté à la vitesse à chaque frame où l'on accélère
CAR_BRAKE = 0.1           # retiré à la vitesse à chaque frame où l'on freine
CAR_TURN_SPEED = 3.0      # degrés de rotation par frame
CAR_MAX_REVERSE = 2.0     # vitesse maximale en marche arrière
FALL_DURATION = 45        # Durée de la chute dans le vide, en frames.

# --- Collisions entre voitures ---
CAR_COLLISION_RADIUS = 20  # Taille d'une voiture pour les chocs, en pixels.
PUSH_STRENGTH = 1.2        # Force de la poussée lors d'un choc.
PUSH_DECAY = 0.88         # la poussée reçue lors d'un choc est multipliée par ce coefficient à chaque frame

AIR_FRICTION = 0.99       # Frottement de l'air : à chaque frame, la vitesse est multipliée par 0.99 donc elle perd 1 %, donc la voiture ralentit quand on n'accélère plus.

BOOST_ACCELERATION = 0.4  # ajouté à la vitesse à chaque frame passée sur un bloc de boost

CAR_WIDTH = 30
CAR_HEIGHT = 50


class GameState:
    """Les états de l'automate du jeu.

    MENU    --Entrée-------------------------------> RACING
    MENU    --Échap--------------------------------> quitter le jeu
    RACING  --Échap--------------------------------> MENU
    RACING  --un joueur termine tous ses tours-----> RESULTS
    RESULTS --Entrée (rejouer)---------------------> RACING
    RESULTS --Échap--------------------------------> MENU
    """

    MENU = "menu"
    RACING = "racing"
    RESULTS = "results"


# --- Couleurs UI ---
COLOR_BG = (15, 15, 25)
COLOR_GRID = (50, 54, 66)
COLOR_TEXT = (240, 240, 240)
COLOR_ACCENT = (255, 200, 0)
COLOR_PANEL = (30, 30, 50)
COLOR_PANEL_BORDER = (60, 60, 100)
