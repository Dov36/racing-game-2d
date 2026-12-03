import pygame
import sys
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS,
    GameState
)
from model.game_model import GameModel
from view.game_view import GameView
from controller.input_handler import InputHandler


class GameController:
    """Contrôleur du jeu.

    Il fait tourner la boucle principale, lit les événements du clavier,
    les traduit en actions sur le modèle, puis demande à la vue de dessiner.
    Le comportement des touches dépend de l'état du jeu (menu ou course).
    """

    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))        # Ouvre l'ecran du jeu aux dimensions Largeur*Longueur.
        self.clock = pygame.time.Clock()         
        self.model = GameModel()                                                    # Création du modèle.
        self.view = GameView(self.screen)                                           # Création de la vue.
        self.input_handler = InputHandler()                                         # Création de l'objet qui lit le clavier
        self.running = True                                                         # Tant que running est True, le jeu continue.

    def run(self) -> None:
        """Boucle principale : une itération correspond à une frame.

        À chaque frame : on traite les événements, on met à jour le modèle,
        on dessine, puis on attend pour garder une vitesse constante.
        """
        while self.running:
            self.handle_events()    # Lit les touches du clavier
            self.update()           
            self.render()           
            self.clock.tick(FPS)    # Calcule le temps que prend chaque tour de boucle puis rajoute le temps manquant pour arriver à 1/60 seconde. Le but est d'etre toujours à 60 FPS.

    def handle_events(self) -> None:
        """Traite les événements ponctuels : fermeture de la fenêtre et appuis sur une touche."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()

            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)

    def handle_keydown(self, key: int) -> None:
        """Envoie la touche appuyée au traitement correspondant à l'état courant du jeu."""
        state = self.model.state

        if state == GameState.MENU:
            self.handle_menu_key(key)
        elif state == GameState.RACING:
            self.handle_racing_key(key)
        elif state == GameState.RESULTS:
            self.handle_results_key(key)

    def handle_menu_key(self, key: int) -> None:
        """Dans le menu : ← et → changent de circuit, Entrée lance la course,
        Échap quitte le jeu."""
        if key == pygame.K_LEFT:
            self.model.select_previous_track()
        elif key == pygame.K_RIGHT:
            self.model.select_next_track()
        elif key == pygame.K_RETURN:
            self.model.start_race()
        elif key == pygame.K_ESCAPE:
            self.quit()

    def handle_racing_key(self, key: int) -> None:
        """Pendant la course : Échap ramène au menu principal."""
        if key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU

    def handle_results_key(self, key: int) -> None:
        """Sur l'écran des résultats : Entrée relance une course, Échap ramène au menu."""
        if key == pygame.K_RETURN:
            self.model.start_race()   # nouvelle course, tours et chrono remis à zéro
        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU

    def update(self) -> None:
        """Pendant la course, lit les touches maintenues et met à jour le modèle.

        Chaque joueur conduit sa propre voiture : le joueur 1 avec Z Q S D,
        le joueur 2 avec les flèches. Une voiture qui tombe dans le vide
        ne répond plus aux touches jusqu'à sa réapparition.
        """
        if self.model.state != GameState.RACING:    # Lorsque l'on n'est plus dans la course..
            return                                  # ..on quitte la méthode sans rien faire

    
    
        if self.model.is_counting_down():           # Si le compte à rebour est en cours..
            self.model.update()                     # ..on met à jour le modèle pour faire avancer le compte à rebours.
            return

        
        for index, player in enumerate(self.model.players):      # Parcourt les joueurs en récupérant leur index (0 ou 1) et leur objet
            if player.car.is_falling():                          # Si la voiture tombe, on ignore ce joueur pour cette frame 
                continue                                         # Passe directement au joueur suivant, sans lire ses touches
    
            player_input = self.input_handler.get_inputs(index)            # Récupère les touches correspondant au joueur (ZQSD ou flèches)
            self.apply_input(player.car, player_input)                     # Transmet les commandes à la voiture du joueur
        self.model.update()                                        

    def apply_input(self, car, player_input: dict) -> None:
        """Gère les actions de la voiture selon les touches du joueur."""
        
        if player_input.get('accelerate', False):
            car.accelerate()
        if player_input.get('brake', False):
            car.brake()
        if player_input.get('turn_left', False):
            car.turn_left()
        if player_input.get('turn_right', False):
            car.turn_right()

    def render(self) -> None:
        """Demande à la vue de dessiner l'état actuel du modèle."""
        self.view.draw(self.model)

    def quit(self) -> None:
        """Ferme pygame et arrête le programme."""
        self.running = False
        pygame.quit()
        sys.exit()
