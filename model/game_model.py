import math

from constants import (GameState, TILE_SIZE, FPS, CAR_COLLISION_RADIUS, PUSH_STRENGTH,
                       COUNTDOWN_FRAMES)
from model.car import Car
from model.circuit import Circuit
from model.player import Player
from model.race import RaceManager
from model.tracks import TRACKS


class GameModel:
    """Modèle du jeu (M de MVC) : l'état courant du jeu, le circuit et les deux joueurs.

    Le modèle ne lit pas le clavier et ne dessine rien.
    """

    def __init__(self):
        self.state: str = GameState.MENU      # état courant de l'automate du jeu
        self.circuit: Circuit | None = None   # construit au lancement de la course
        # Indice 0 : joueur 1, indice 1 : joueur 2 (comme dans InputHandler)
        self.players: list[Player] = [Player("Joueur 1"), Player("Joueur 2")]
        # Le RaceManager de Timothée : c'est lui qui compte les tours et le temps.
        # On en recrée un neuf à chaque course, sinon on garderait les tours d'avant.
        self.race: RaceManager | None = None
        # Le circuit choisi dans le menu : un indice dans la liste TRACKS de Timothée
        self.track_index: int = 0
        # Aperçu du circuit choisi, affiché en miniature dans le menu
        self.preview: Circuit = Circuit.from_text(self.track["text"])
        # Compte à rebours du départ, en frames : tant qu'il est > 0, personne ne bouge
        self.countdown: int = 0
        # Temps de chaque tour de chaque joueur, en secondes : lap_times[0] pour le joueur 1, etc.
        self.lap_times: list[list[float]] = [[] for _ in self.players]
        # Frame (du chrono du RaceManager) où chaque joueur a commencé son tour en cours
        self._lap_start_frame: list[int] = [0 for _ in self.players]

    @property
    def track(self) -> dict:
        """Le circuit choisi : un dictionnaire {"name", "text", "laps", "start_angle"}."""
        return TRACKS[self.track_index]

    def select_next_track(self) -> None:
        """Passe au circuit suivant de la liste (après le dernier, on revient au premier)."""
        self._select_track(self.track_index + 1)

    def select_previous_track(self) -> None:
        """Passe au circuit précédent de la liste (avant le premier, on va au dernier)."""
        self._select_track(self.track_index - 1)

    def _select_track(self, index: int) -> None:
        """Choisit le circuit numéro index et prépare son aperçu.

        Le modulo (%) fait boucler la liste : -1 devient le dernier circuit,
        et len(TRACKS) redevient 0.
        """
        self.track_index = index % len(TRACKS)
        self.preview = Circuit.from_text(self.track["text"])

    def start_race(self) -> None:
        """Lance une nouvelle course depuis le début.

        Sert à la fois quand on appuie sur Entrée dans le menu et quand on
        rejoue depuis l'écran des résultats : tout repart de zéro.
        La course commence par un compte à rebours de COUNTDOWN_FRAMES frames.
        """
        self.load_circuit()
        self.countdown = COUNTDOWN_FRAMES
        self.lap_times = [[] for _ in self.players]
        self._lap_start_frame = [0 for _ in self.players]
        self.state = GameState.RACING

    def is_counting_down(self) -> bool:
        """Vrai pendant le compte à rebours du départ (les voitures ne bougent pas encore)."""
        return self.countdown > 0

    def countdown_number(self) -> int:
        """Le chiffre à afficher pendant le compte à rebours : 3, puis 2, puis 1.

        countdown est en frames : on le convertit en secondes en arrondissant
        vers le haut (par exemple 150 frames -> 2,5 s -> 3).
        """
        return -(-self.countdown // FPS)   # division entière arrondie vers le haut

    def load_circuit(self) -> None:
        """Construit le circuit choisi, place les deux voitures au départ
        et crée le RaceManager avec le nombre de tours de ce circuit."""
        self.circuit = Circuit.from_text(self.track["text"])
        self.spawn_cars()
        self.race = RaceManager(self.circuit, self.track["laps"], len(self.players))

    def spawn_cars(self) -> None:
        """Crée une voiture par joueur, sur sa case de départ : bloc "1" pour le
        joueur 1, bloc "2" pour le joueur 2."""
        for index, player in enumerate(self.players):
            start = self.circuit.find_block(str(index + 1))[0]
            player.car = Car(start.col, start.row, self.track["start_angle"])

    def update(self) -> None:
        """Fait avancer le jeu d'une frame.

        Chaque voiture bouge, puis on dit au RaceManager sur quelle case elle
        est arrivée (c'est comme ça qu'il voit les portes et la ligne d'arrivée).
        Ensuite on gère le choc éventuel entre les deux voitures.
        Dès qu'un joueur a fini tous ses tours, on passe à l'écran des résultats.
        """
        if self.state != GameState.RACING or self.circuit is None:
            return

        # Pendant le compte à rebours, seul le compte à rebours avance (pas les voitures, pas le chrono)
        if self.is_counting_down():
            self.countdown -= 1
            return

        for index, player in enumerate(self.players):
            self._update_car(player.car)
            tile = self.circuit.get_tile_at_pixel(player.car.x, player.car.y)
            laps_before = self.race.laps[index]
            self.race.update_player(index, tile)
            if self.race.laps[index] > laps_before:   # le joueur vient de finir un tour
                self._record_lap(index)

        self._handle_collision(self.players[0].car, self.players[1].car)

        self.race.tick()   # le chrono avance d'une frame

        if self.race.is_finished():
            self.state = GameState.RESULTS

    def _record_lap(self, index: int) -> None:
        """Enregistre le temps du tour que le joueur index vient de terminer.

        Le temps du tour = frames écoulées depuis le début de ce tour, divisées par FPS.
        """
        lap_frames = self.race.frames - self._lap_start_frame[index]
        self.lap_times[index].append(lap_frames / FPS)
        self._lap_start_frame[index] = self.race.frames

    def _update_car(self, car: Car) -> None:
        """Applique à une voiture les effets de la case où elle se trouve.

        - si elle est déjà en train de tomber : la chute avance d'une frame, et c'est tout
          (à la fin de la chute, la voiture réapparaît d'elle-même au dernier point de passage) ;
        - hors de la carte ou sur le vide : elle commence à tomber ;
        - sur un point de passage (C) : il devient son point de réapparition ;
        - sur un boost (B) : elle est poussée vers l'avant ;
        puis elle lit le terrain de la case et se déplace.
        """
        if car.is_falling():
            car.update_fall()
            return

        tile = self.circuit.get_tile_at_pixel(car.x, car.y)

        if tile is None or not tile.physics.is_drivable():
            car.start_fall()
            return

        if tile.block == "C":
            # On réapparaîtra au centre de cette case
            car.set_respawn_point(tile.col * TILE_SIZE + TILE_SIZE // 2,
                                  tile.row * TILE_SIZE + TILE_SIZE // 2)
        elif tile.block == "B":
            car.boost()

        car.terrain = tile.physics
        car.update_physics()

    def _handle_collision(self, car1: Car, car2: Car) -> None:
        """Gère le choc entre deux voitures, vues comme deux cercles de rayon CAR_COLLISION_RADIUS.

        Si les cercles se chevauchent :
        1. on écarte les deux voitures pour qu'elles ne restent pas l'une dans l'autre ;
        2. si elles se rapprochaient, chacune reçoit une poussée (receive_push, la méthode
           d'Isaac) qui l'éloigne de l'autre. Plus le choc est rapide, plus la poussée est forte.
        Une voiture qui tombe dans le vide n'est pas concernée.
        """
        if car1.is_falling() or car2.is_falling():
            return

        dx = car2.x - car1.x
        dy = car2.y - car1.y
        distance = math.hypot(dx, dy)
        min_distance = 2 * CAR_COLLISION_RADIUS
        if distance >= min_distance:
            return   # les voitures ne se touchent pas

        # Direction du choc : vecteur de longueur 1 qui va de la voiture 1 vers la voiture 2.
        # Si les voitures sont exactement au même endroit, on choisit une direction au hasard
        # (ici vers la droite) pour ne pas diviser par zéro.
        if distance == 0:
            nx, ny = 1.0, 0.0
        else:
            nx, ny = dx / distance, dy / distance

        # 1. On les écarte : chacune recule de la moitié du chevauchement
        overlap = min_distance - distance
        car1.x -= nx * overlap / 2
        car1.y -= ny * overlap / 2
        car2.x += nx * overlap / 2
        car2.y += ny * overlap / 2

        # 2. Vitesse de rapprochement : la vitesse de la voiture 1 par rapport à la 2,
        #    projetée sur la direction du choc (produit scalaire). Positive = elles se rapprochent.
        closing_speed = (car1.vx - car2.vx) * nx + (car1.vy - car2.vy) * ny
        if closing_speed <= 0:
            return   # elles s'éloignent déjà : pas de poussée

        push = PUSH_STRENGTH * closing_speed
        car1.receive_push(-nx * push, -ny * push)   # la voiture 1 part à l'opposé de la 2
        car2.receive_push(nx * push, ny * push)     # la voiture 2 part à l'opposé de la 1
