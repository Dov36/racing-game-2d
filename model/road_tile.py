"""Case de la grille d'un circuit."""


class RoadTile:
    """Une case du circuit.

    Elle ne contient que des données : 
        - Sa position (col, row), 
        - Le nom de son terrain,
        - Son bloc éventuel (C, L, B, 1, 2...),
        - L'objet Terrain (physics) que la voiture lit pour sa physique. 
    
    C'est la vue qui la dessine.
    """

    def __init__(self, col: int, row: int, terrain: str, block, physics):
        self.col = col
        self.row = row
        self.terrain = terrain
        self.block = block
        self.physics = physics
