import math

from constants import (GameState, TILE_SIZE, FPS, CAR_COLLISION_RADIUS, PUSH_STRENGTH,
                       COUNTDOWN_FRAMES)
from model.car import Car
from model.circuit import Circuit
from model.player import Player
from model.race import RaceManager
from model.tracks import TRACKS


class GameModel:
    """Modèle du jeu : à chaque frame, il fait avancer les voitures et gère les terrains, les boosts,
    les chutes, les collisions et les tours. (Cette classe ne touche pas à l'input_handler et la view)
    """

    def __init__(self):
        self.state: str = GameState.MENU             # Au lancement du jeu, on commence sur l'écran du menu.
        self.circuit: Circuit | None = None          # Pas de circuit tant que la partie n'est pas lancée.
        self.players: list[Player] = [Player("Joueur 1"), Player("Joueur 2")]
        self.race: RaceManager | None = None         # Initialement, aucune course n'est lancée
        self.track_index: int = 0                    # Circuit choisi : par défaut le premier (numéro 0).

        self.preview: Circuit = Circuit.from_text(self.track["text"])  # Aperçu du circuit choisi, affiché dans le menu
        self.countdown: int = 0                      # Compte à rebours du départ, en frames.
        self.lap_times: list[list[float]] = [[] for _ in self.players]  # Temps de chaque tour, pour chaque joueur.
        self._lap_start_frame: list[int] = [0 for _ in self.players]    # Moment où chaque joueur a commencé son tour.

    @property
    def track(self) -> dict:
        """Le circuit choisi : un dictionnaire {"name", "text", "laps", "start_angle"}."""
        return TRACKS[self.track_index]

    def select_next_track(self) -> None:
        """Passe au circuit suivant (flèche droite dans le menu)."""
        self._select_track(self.track_index + 1)

    def select_previous_track(self) -> None:
        """Revient au circuit précédent (flèche gauche dans le menu)."""
        self._select_track(self.track_index - 1)

    def _select_track(self, index: int) -> None:
        """Change le circuit sélectionné et met à jour sa miniature dans le menu."""
        self.track_index = index % len(TRACKS)       # Le % fait boucler la liste des circuits.
        self.preview = Circuit.from_text(self.track["text"])

    def start_race(self) -> None:
        """Lance une nouvelle course. Appelée par GameController quand on appuie sur Entrée."""
        self.load_circuit()                                 # Construit le circuit et place les voitures au départ.
        self.countdown = COUNTDOWN_FRAMES                   # Relance le compte à rebours 3, 2, 1.
        self.lap_times = [[] for _ in self.players]         # Efface les temps de la course d'avant.
        self._lap_start_frame = [0 for _ in self.players]   # Le chrono de chaque joueur repart de zéro.
        self.state = GameState.RACING                       # On passe à l'écran de course.

    def is_counting_down(self) -> bool:
        """Vrai pendant le compte à rebours du départ (les voitures ne bougent pas encore)."""
        return self.countdown > 0

    def countdown_number(self) -> int:
        """Donne le chiffre à afficher pendant le compte à rebours : 3, puis 2, puis 1."""
        return -(-self.countdown // FPS)   # Convertit les frames en secondes, arrondi au-dessus.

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
        """Fait avancer la course d'une frame : les voitures bougent, les tours sont comptés
        et on passe aux résultats quand un joueur a fini.
        """
        if self.state != GameState.RACING or self.circuit is None:   # Rien à faire hors de la course.
            return

        if self.is_counting_down():                   # Pendant le compte à rebours, les voitures attendent.
            self.countdown -= 1
            return

        for index, player in enumerate(self.players):
            self._update_car(player.car)                                       # La voiture avance.
            tile = self.circuit.get_tile_at_pixel(player.car.x, player.car.y)  # Case où se trouve la voiture.
            laps_before = self.race.laps[index]
            self.race.update_player(index, tile)                               # Vérifie les portes et la ligne d'arrivée.
            if self.race.laps[index] > laps_before:                            # Le joueur vient de finir un tour.
                self._record_lap(index)

        self._handle_collision(self.players[0].car, self.players[1].car)      # Gère le choc entre les deux voitures.

        self.race.tick()                              # Le chrono avance d'une frame.

        if self.race.is_finished():                   # Un joueur a fini tous ses tours.
            self.state = GameState.RESULTS

    def _record_lap(self, index: int) -> None:
        """Enregistre le temps du tour que le joueur vient de terminer."""
        lap_frames = self.race.frames - self._lap_start_frame[index]   # Durée du tour en frames.
        self.lap_times[index].append(lap_frames / FPS)                 # On la garde en secondes.
        self._lap_start_frame[index] = self.race.frames                # Le tour suivant commence maintenant.

    def _update_car(self, car: Car) -> None:
        """Fait avancer une voiture selon la case où elle se trouve : chute, point de passage,
        boost, puis déplacement sur le terrain de la case.
        """
        if car.is_falling():                          # Déjà en train de tomber : la chute continue.
            car.update_fall()
            return

        tile = self.circuit.get_tile_at_pixel(car.x, car.y)

        if tile is None or not tile.physics.is_drivable():   # Hors de la carte ou sur le vide.
            car.start_fall()
            return

        if tile.block == "C":                         # Point de passage : la voiture reviendra ici si elle tombe.
            car.set_respawn_point(tile.col * TILE_SIZE + TILE_SIZE // 2,
                                  tile.row * TILE_SIZE + TILE_SIZE // 2)
        elif tile.block == "B":                       # Case boost : la voiture accélère.
            car.boost()

        car.terrain = tile.physics                    # La voiture prend en compte le terrain de la case.
        car.update_physics()                          # La voiture se déplace.

    def _handle_collision(self, car1: Car, car2: Car) -> None:
        """Gère le choc entre les deux voitures : si elles sont trop proches, on les écarte,
        puis on les pousse chacune de leur côté.
        """
        if car1.is_falling() or car2.is_falling():   # Une voiture qui tombe ne peut pas être touchée.
            return

        dx = car2.x - car1.x
        dy = car2.y - car1.y
        distance = math.hypot(dx, dy)                 # Distance entre les centres des deux voitures.
        min_distance = 2 * CAR_COLLISION_RADIUS
        if distance >= min_distance:
            return                                    # Les voitures ne se touchent pas.

        if distance == 0:                             # Même position : on choisit une direction pour ne pas diviser par zéro.
            nx, ny = 1.0, 0.0
        else:
            nx, ny = dx / distance, dy / distance     # Direction de la voiture 1 vers la voiture 2.

        overlap = min_distance - distance             # De combien les voitures se chevauchent.
        car1.x -= nx * overlap / 2                    # Chaque voiture recule de la moitié.
        car1.y -= ny * overlap / 2
        car2.x += nx * overlap / 2
        car2.y += ny * overlap / 2

        closing_speed = (car1.vx - car2.vx) * nx + (car1.vy - car2.vy) * ny   # Vitesse à laquelle elles se rapprochent.
        if closing_speed <= 0:
            return                                    # Elles s'éloignent déjà : pas de poussée.

        push = PUSH_STRENGTH * closing_speed
        car1.receive_push(-nx * push, -ny * push)   # La voiture 1 part à l'opposé de la 2.
        car2.receive_push(nx * push, ny * push)     # La voiture 2 part à l'opposé de la 1.
