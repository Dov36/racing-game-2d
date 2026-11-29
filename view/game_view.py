import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE, CAR_WIDTH, CAR_HEIGHT,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    GO_DISPLAY_FRAMES, GameState
)
from model.game_model import GameModel
from model.tracks import TRACKS



# Couleur de la voiture de chaque joueur (indice 0 : joueur 1, indice 1 : joueur 2)
PLAYER_COLORS = [
    (230, 60, 60),    # joueur 1 : rouge
    (60, 120, 230),   # joueur 2 : bleu
]

# Traces de dérapage : nombre max de points gardés par voiture, et leur couleur
SKID_MARKS_MAX = 400
SKID_COLOR = (30, 30, 30)

# Couleur de fond de chaque terrain (le nom vient de tile.terrain)
TERRAIN_COLORS = {
    "road": (90, 90, 100),     # route : gris
    "grass": (70, 150, 70),    # herbe : vert
    "dirt": (150, 105, 60),    # terre : marron
    "ice": (170, 220, 245),    # glace : bleu clair
    "void": (10, 10, 18),      # vide : presque noir
}


# Aperçu du circuit dans le menu : taille d'une case en pixels (16 x 12 cases -> 384 x 288)
PREVIEW_TILE = 24

# Dans l'aperçu, les blocs ont une couleur unie (pas de damier ni de lettre, trop petit)
PREVIEW_BLOCK_COLORS = {
    "L": (240, 240, 240),   # ligne d'arrivée : blanc
    "C": (255, 200, 0),     # point de passage : jaune
    "B": (255, 140, 0),     # boost : orange
    "1": (230, 60, 60),     # départ du joueur 1 : rouge
    "2": (60, 120, 230),    # départ du joueur 2 : bleu
}


class GameView:
    """Vue du jeu (V de MVC) : dessine l'état du modèle avec pygame.

    La vue lit le modèle mais ne le modifie jamais.
    """

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.small_font = pygame.font.SysFont("Arial", 18)
        self.big_font = pygame.font.SysFont("Arial", 120, bold=True)   # compte à rebours
        # Traces de dérapage de chaque voiture -> liste de points (x, y)
        self.skid_marks: dict = {}

    def draw(self, model: GameModel) -> None:
        """Efface l'écran, dessine l'écran correspondant à l'état du jeu, puis l'affiche."""
        self.screen.fill(COLOR_BG)
        if model.state == GameState.MENU:
            self._draw_menu(model)
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        elif model.state == GameState.RESULTS:
            # On laisse la course figée en fond et on pose les résultats par-dessus
            self._draw_racing(model)
            self._draw_results(model)
        pygame.display.flip()

    def _draw_menu(self, model: GameModel) -> None:
        """Dessine le menu principal : le titre, le choix du circuit avec son aperçu,
        puis les boutons."""
        cx = WINDOW_WIDTH // 2

        title_surf = self.font.render("Jeu de course 2D", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 70)))

        # Aperçu du circuit choisi, centré sous le titre
        preview_rect = self._draw_preview(model.preview, cx, 270)

        # Nom du circuit entre deux flèches, puis son nombre de tours
        track = model.track
        name_surf = self.font.render(f"<   {track['name']}   >", True, COLOR_TEXT)
        self.screen.blit(name_surf, name_surf.get_rect(center=(cx, preview_rect.bottom + 35)))
        info = f"Circuit {model.track_index + 1} sur {len(TRACKS)}  -  {track['laps']} tours  -  ← → pour changer"
        info_surf = self.small_font.render(info, True, (160, 160, 180))
        self.screen.blit(info_surf, info_surf.get_rect(center=(cx, preview_rect.bottom + 70)))

        options = [("JOUER (Entrée)", GameState.RACING),
                   ("QUITTER (Échap)", None)]
        for i, (label, _) in enumerate(options):
            y = preview_rect.bottom + 140 + i * 70
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,
                             rect, 2, border_radius=8)
            text_surf = self.font.render(
                label, True, COLOR_ACCENT if i == 0 else COLOR_TEXT)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

    def _draw_preview(self, circuit, center_x: int, center_y: int) -> pygame.Rect:
        """Dessine le circuit en miniature (cases de PREVIEW_TILE pixels), centré
        sur (center_x, center_y), et renvoie le rectangle occupé.

        Même idée que pendant la course, mais en plus petit : la couleur du terrain,
        et une couleur à part pour les blocs (départ, arrivée, passage, boost).
        """
        width = circuit.cols * PREVIEW_TILE
        height = circuit.rows * PREVIEW_TILE
        area = pygame.Rect(0, 0, width, height)
        area.center = (center_x, center_y)
        for tile in circuit.tiles():
            color = PREVIEW_BLOCK_COLORS.get(tile.block,
                                             TERRAIN_COLORS.get(tile.terrain, COLOR_BG))
            rect = pygame.Rect(area.x + tile.col * PREVIEW_TILE,
                               area.y + tile.row * PREVIEW_TILE,
                               PREVIEW_TILE, PREVIEW_TILE)
            pygame.draw.rect(self.screen, color, rect)
        pygame.draw.rect(self.screen, COLOR_PANEL_BORDER, area.inflate(8, 8), 2, border_radius=4)
        return area

    def _draw_racing(self, model: GameModel) -> None:
            """Dessine la course : les cases du circuit, la voiture, puis les informations."""
            if model.circuit is None:
                return
    
            for tile in model.circuit.tiles():
                self._draw_tile(tile, model.circuit)
    
            for index, player in enumerate(model.players):
                self._draw_car(player.car, PLAYER_COLORS[index])
            self._draw_hud(model)
    

    def _draw_tile(self, tile, circuit=None) -> None:
            """Dessine une case du circuit avec la texture de son terrain.
            Les textures sont fabriquées une seule fois (4 variantes par terrain)
            puis gardées dans self._tile_textures, ce qui évite de les redessiner
            à chaque frame. Pour la route, la clé de cache contient aussi les
            côtés ouverts (voisin qui n'est pas de la route) : on y dessine une
            bordure. Sans le circuit, on ne dessine pas de bordures.
            Le bloc éventuel (arrivée, point de passage, boost, départ) est dessiné par-dessus.
            """
            import random
            size = TILE_SIZE
            terrain = getattr(tile, "terrain", "road")
            variant = (tile.col * 7 + tile.row * 13) % 4
    
            # Côtés ouverts de la route : haut, bas, gauche, droite
            open_sides = (False, False, False, False)
            if terrain == "road" and circuit is not None:
                sides = []
                for dc, dr in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                    neighbour = circuit.get_tile(tile.col + dc, tile.row + dr)
                    sides.append(neighbour is None
                                 or getattr(neighbour, "terrain", "road") != "road")
                open_sides = tuple(sides)
    
            cache = self.__dict__.setdefault("_tile_textures", {})
            key = (terrain, variant, open_sides)
            if key not in cache:
                colors = {"road": (82, 84, 96), "grass": (40, 170, 80),
                          "dirt": (139, 86, 40), "ice": (170, 220, 240),
                          "void": (20, 20, 35)}
                base = colors.get(terrain, (80, 80, 90))
                surface = pygame.Surface((size, size))
                surface.fill(base)
                rng = random.Random(f"{terrain}{variant}")
    
                if terrain == "road":
                    for _ in range(45):  # petits grains d'asphalte
                        shade = rng.choice((-12, 10))
                        color = tuple(max(0, min(255, c + shade)) for c in base)
                        surface.set_at((rng.randrange(size), rng.randrange(size)), color)
                elif terrain == "grass":
                    for _ in range(30):  # brins d'herbe, plus foncés ou plus clairs
                        x, y = rng.randrange(size), rng.randrange(size)
                        color = (25, 130, 60) if rng.random() < 0.5 else (90, 210, 100)
                        pygame.draw.line(surface, color, (x, y),
                                         (x + rng.randint(-2, 2), y - rng.randint(3, 7)))
                elif terrain == "dirt":
                    for _ in range(16):  # cailloux et mottes
                        color = (105, 62, 28) if rng.random() < 0.5 else (170, 115, 65)
                        pygame.draw.circle(surface, color,
                                           (rng.randrange(size), rng.randrange(size)),
                                           rng.randint(1, 3))
                elif terrain == "ice":
                    # reflet : un coin plus clair, puis des traits et des éclats
                    pygame.draw.polygon(surface, (205, 235, 250),
                                        [(0, 0), (int(size * 0.6), 0), (0, int(size * 0.6))])
                    for _ in range(4):
                        x, y = rng.randrange(size - 20), rng.randrange(size)
                        pygame.draw.line(surface, (240, 250, 255), (x, y),
                                         (x + rng.randint(8, 18), y + rng.randint(-5, 5)), 2)
                    for _ in range(3):
                        x, y = rng.randrange(6, size - 6), rng.randrange(6, size - 6)
                        pygame.draw.line(surface, (255, 255, 255), (x - 3, y), (x + 3, y))
                        pygame.draw.line(surface, (255, 255, 255), (x, y - 3), (x, y + 3))
                elif terrain == "void":
                    for _ in range(3):  # quelques points, comme un fond d'étoiles
                        surface.set_at((rng.randrange(size), rng.randrange(size)),
                                       (90, 90, 120))
    
                # Bordures de la route : trait sombre à l'extérieur, trait clair à l'intérieur
                dark, light = (40, 40, 50), (225, 225, 225)
                up, down, left, right = open_sides
                if up:
                    surface.fill(dark, (0, 0, size, 2))
                    surface.fill(light, (0, 2, size, 3))
                if down:
                    surface.fill(dark, (0, size - 2, size, 2))
                    surface.fill(light, (0, size - 5, size, 3))
                if left:
                    surface.fill(dark, (0, 0, 2, size))
                    surface.fill(light, (2, 0, 3, size))
                if right:
                    surface.fill(dark, (size - 2, 0, 2, size))
                    surface.fill(light, (size - 5, 0, 3, size))
                cache[key] = surface
    
            self.screen.blit(cache[key], (tile.col * size, tile.row * size))
    
            rect = pygame.Rect(tile.col * TILE_SIZE, tile.row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
    
            if tile.block == "L":                      # ligne d'arrivée : damier
                self._draw_checkered(rect)
            elif tile.block == "C":                    # point de passage : cadre jaune
                pygame.draw.rect(self.screen, COLOR_ACCENT, rect, 4)
            elif tile.block == "B":                    # boost : carré orange
                pygame.draw.rect(self.screen, (255, 140, 0), rect.inflate(-16, -16), border_radius=6)
            elif tile.block in ("1", "2"):             # départs : le numéro du joueur
                text = self.font.render(tile.block, True, COLOR_TEXT)
                self.screen.blit(text, text.get_rect(center=rect.center))
    
            if tile.terrain != "void":
                pygame.draw.rect(self.screen, (0, 0, 0), rect, 1)   # quadrillage
                
    def _draw_checkered(self, rect: pygame.Rect) -> None:
        """Dessine un damier noir et blanc dans la case (ligne d'arrivée)."""
        square = TILE_SIZE // 4
        for i in range(4):
            for j in range(4):
                color = (240, 240, 240) if (i + j) % 2 == 0 else (20, 20, 20)
                pygame.draw.rect(self.screen, color,
                                 (rect.x + i * square, rect.y + j * square, square, square))

    def _draw_car(self, car, color: tuple[int, int, int]) -> None:
        """Dessine les traces de dérapage puis la voiture, tournée de car.angle ;
        pendant une chute elle rétrécit"""
        # Nouvelle voiture à chaque course -> nouvelle liste, donc traces remises à 0
        marks = self.skid_marks.setdefault(car, [])
        if car.drifting and not car.is_falling():
            fx, fy = car.forward()
            # Milieu de l'essieu arrière, puis une roue de chaque côté
            back_x = car.x - fx * (CAR_HEIGHT / 2 - 10)
            back_y = car.y - fy * (CAR_HEIGHT / 2 - 10)
            side = CAR_WIDTH / 2 - 4
            marks.append((back_x - fy * side, back_y + fx * side))
            marks.append((back_x + fy * side, back_y - fx * side))
            # Trop de points -> on enlève les 2 plus vieux
            if len(marks) > SKID_MARKS_MAX:
                del marks[:2]
        for x, y in marks:
            pygame.draw.circle(self.screen, SKID_COLOR, (int(x), int(y)), 3)

        # Voiture dessinée vers la droite (angle 0), l'avant est à droite
        body = pygame.Surface((CAR_HEIGHT, CAR_WIDTH), pygame.SRCALPHA)
        # 4 roues qui dépassent un peu de la carrosserie
        for wheel_x in (6, CAR_HEIGHT - 18):
            for wheel_y in (0, CAR_WIDTH - 7):
                pygame.draw.rect(body, (25, 25, 25), (wheel_x, wheel_y, 12, 7), border_radius=2)
        # Carrosserie de la couleur du joueur, contour 2 fois plus foncé
        dark = tuple(c // 2 for c in color)
        car_rect = pygame.Rect(2, 4, CAR_HEIGHT - 4, CAR_WIDTH - 8)
        pygame.draw.rect(body, color, car_rect, border_radius=8)
        pygame.draw.rect(body, dark, car_rect, 2, border_radius=8)
        # Pare-brise devant, aileron derrière
        pygame.draw.rect(body, (170, 215, 245), (CAR_HEIGHT - 19, 8, 7, CAR_WIDTH - 16), border_radius=2)
        pygame.draw.rect(body, dark, (0, 3, 5, CAR_WIDTH - 6), border_radius=1)

        scale = 1.0
        if car.is_falling():
            # Rétrécit pendant la chute ; 0.05 -> jamais une taille de 0
            scale = max(1.0 - car.fall_progress(), 0.05)
        # rotozoom tourne de car.angle (sens trigo) et change la taille
        image = pygame.transform.rotozoom(body, car.angle, scale)
        self.screen.blit(image, image.get_rect(center=(int(car.x), int(car.y))))

    def _draw_hud(self, model: GameModel) -> None:
        """Affiche en bas de l'écran le tour et les portes de chaque joueur, le chrono
        et un rappel des touches.

        Le bandeau tient dans la dernière ligne de cases (TILE_SIZE pixels de haut).
        Cette ligne est du vide sur tous les circuits : le bandeau ne cache donc plus la piste.
        """
        race = model.race
        top = WINDOW_HEIGHT - TILE_SIZE
        panel = pygame.Surface((WINDOW_WIDTH, TILE_SIZE), pygame.SRCALPHA)
        panel.fill((*COLOR_PANEL, 220))   # 220 sur 255 : presque opaque
        self.screen.blit(panel, (0, top))

        # Ligne 1 : un morceau par joueur (dans sa couleur), puis le chrono, côte à côte
        x = 14
        for index, player in enumerate(model.players):
            # race.laps compte les tours FINIS : le tour en cours, c'est un de plus.
            # min(...) évite d'afficher "tour 4/3" quand le joueur vient de gagner.
            lap = min(race.laps[index] + 1, race.total_laps)
            text = (f"{player.display_name()} : tour {lap}/{race.total_laps}"
                    f"  portes {race.gates_passed(index)}/{len(race.gates)}")
            surf = self.small_font.render(text, True, PLAYER_COLORS[index])
            self.screen.blit(surf, (x, top + 8))
            x += surf.get_width() + 40
        chrono = self.small_font.render(f"Temps : {race.time_seconds():5.1f} s", True, COLOR_ACCENT)
        self.screen.blit(chrono, (x, top + 8))

        # Ligne 2 : rappel des touches
        keys = self.small_font.render("J1 : Z Q S D     J2 : flèches     Échap : menu", True, COLOR_TEXT)
        self.screen.blit(keys, (14, top + 36))

        self._draw_countdown(model)

    def _draw_countdown(self, model: GameModel) -> None:
        """Affiche en grand au centre de l'écran le compte à rebours (3, 2, 1),
        puis "GO !" pendant GO_DISPLAY_FRAMES frames après le départ."""
        if model.is_counting_down():
            text = str(model.countdown_number())
        elif model.race.frames < GO_DISPLAY_FRAMES:
            text = "GO !"
        else:
            return
        surf = self.big_font.render(text, True, COLOR_ACCENT)
        center = (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
        # Une ombre noire décalée de quelques pixels pour que le texte reste lisible sur la piste
        shadow = self.big_font.render(text, True, (0, 0, 0))
        self.screen.blit(shadow, shadow.get_rect(center=(center[0] + 4, center[1] + 4)))
        self.screen.blit(surf, surf.get_rect(center=center))

    def _draw_results(self, model: GameModel) -> None:
        """Dessine l'écran de fin : un panneau au milieu avec, pour chaque joueur,
        sa place, son temps (ou ses tours s'il n'a pas fini) et le temps de chacun de ses tours."""
        race = model.race
        cx, cy = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2

        # Un voile sombre sur tout l'écran pour que le panneau ressorte
        veil = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        veil.fill((0, 0, 0, 150))
        self.screen.blit(veil, (0, 0))

        rect = pygame.Rect(0, 0, 620, 330)
        rect.center = (cx, cy)
        pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=10)
        pygame.draw.rect(self.screen, COLOR_PANEL_BORDER, rect, 2, border_radius=10)

        title = self.font.render("Course terminée !", True, COLOR_ACCENT)
        self.screen.blit(title, title.get_rect(center=(cx, rect.top + 35)))

        # Le gagnant en premier, puis l'autre joueur
        order = [race.winner] + [i for i in range(len(model.players)) if i != race.winner]
        y = rect.top + 80
        for place, index in enumerate(order, start=1):
            player = model.players[index]
            if index == race.winner:
                result = f"{race.time_seconds():.1f} s"
            else:
                result = f"pas fini ({race.laps[index]}/{race.total_laps} tours)"
            line = self.font.render(f"{place}. {player.display_name()}  -  {result}",
                                    True, PLAYER_COLORS[index])
            self.screen.blit(line, (rect.left + 40, y))
            # Temps de chaque tour terminé, par exemple "Tours : 14.2 s | 13.8 s"
            laps = "  |  ".join(f"{t:.1f} s" for t in model.lap_times[index]) or "aucun tour terminé"
            detail = self.small_font.render(f"Tours : {laps}", True, COLOR_TEXT)
            self.screen.blit(detail, (rect.left + 70, y + 34))
            y += 85

        keys = self.small_font.render("Entrée : rejouer     Échap : menu", True, COLOR_TEXT)
        self.screen.blit(keys, keys.get_rect(center=(cx, rect.bottom - 30)))
