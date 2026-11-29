import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE, CAR_WIDTH, CAR_HEIGHT,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    GameState
)
from model.game_model import GameModel


class GameView:
    """Vue du jeu (V de MVC) : dessine l'état du modèle avec pygame.

    La vue lit le modèle mais ne le modifie jamais.
    """

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.small_font = pygame.font.SysFont("Arial", 18)

    def draw(self, model: GameModel) -> None:
        """Efface l'écran, dessine l'écran correspondant à l'état du jeu, puis l'affiche."""
        self.screen.fill(COLOR_BG)
        if model.state == GameState.MENU:
            self._draw_menu(model)
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        pygame.display.flip()

    def _draw_menu(self, model: GameModel) -> None:
        """Dessine le menu principal : le titre et les deux boutons."""
        cx = WINDOW_WIDTH // 2

        title_surf = self.font.render(
            "Jeu de course 2D", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 160)))

        options = [("JOUER (Enter)", GameState.RACING),
                   ("QUITTER (Escape)", None)]
        for i, (label, _) in enumerate(options):
            y = 320 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,
                             rect, 2, border_radius=8)
            text_surf = self.font.render(
                label, True, COLOR_ACCENT if i == 0 else COLOR_TEXT)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

    def _draw_racing(self, model: GameModel) -> None:
        """Dessine la course : les cases du circuit, la voiture, puis les informations."""
        if model.circuit is None:
            return

        for row_idx, row in enumerate(model.circuit.grid):
            for row in model.circuit.grid:
                for tile in row:
                    self._draw_tile(tile, model.circuit)

        self._draw_car(model.car)
        self._draw_hud(model.car)

    def _draw_car(self, car) -> None:
        """Dessine la voiture : un rectangle rouge tourné selon son angle.

        Le rectangle est d'abord dessiné tourné vers la droite (angle 0),
        et la bande blanche (le pare-brise) indique l'avant de la voiture.
        """
        body = pygame.Surface((CAR_HEIGHT, CAR_WIDTH), pygame.SRCALPHA)
        pygame.draw.rect(body, (230, 60, 60), body.get_rect(), border_radius=6)
        pygame.draw.rect(body, (255, 255, 255), (CAR_HEIGHT - 16, 4, 8, CAR_WIDTH - 8), border_radius=2)
        rotated = pygame.transform.rotate(body, car.angle)   # rotate tourne dans le sens trigonométrique
        self.screen.blit(rotated, rotated.get_rect(center=(int(car.x), int(car.y))))

    def _draw_hud(self, car) -> None:
        """Affiche en bas de l'écran la vitesse et l'angle de la voiture, et un rappel des commandes.

        Le bandeau est semi-transparent pour laisser voir le circuit en dessous.
        """
        lines = [
            (f"Vitesse : {car.speed:5.2f} px/frame     Angle : {car.angle % 360:5.1f}°", COLOR_ACCENT),
            ("Z / ↑ : avancer   S / ↓ : freiner, reculer   Q D / ← → : tourner   Échap : menu", COLOR_TEXT),
        ]
        panel_height = 16 + len(lines) * 26
        panel = pygame.Surface((WINDOW_WIDTH, panel_height), pygame.SRCALPHA)
        panel.fill((*COLOR_PANEL, 200))   # 200 sur 255 : légèrement transparent
        top = WINDOW_HEIGHT - panel_height
        self.screen.blit(panel, (0, top))
        for i, (line, color) in enumerate(lines):
            text = self.small_font.render(line, True, color)
            self.screen.blit(text, (14, top + 8 + i * 26))
    
    
    def _draw_tile(self, tile, circuit=None) -> None:
        """Dessine une case du circuit avec la texture de son terrain.

        Les textures sont fabriquées une seule fois (4 variantes par terrain)
        puis gardées dans self._tile_textures, ce qui évite de les redessiner
        à chaque frame. Pour la route, la clé de cache contient aussi les
        côtés ouverts (voisin qui n'est pas de la route) : on y dessine une
        bordure. Sans le circuit, on ne dessine pas de bordures.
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