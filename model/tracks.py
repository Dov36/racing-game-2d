"""Description des circuits sous forme de texte.

Un circuit est une liste de 12 chaînes de 16 caractères : un caractère par
case. Le dictionnaire TILE_CODES traduit chaque caractère en (terrain, bloc).

Terrains : R route, H herbe, T terre, G glace, . vide.
Blocs    : C point de passage, L ligne d'arrivée, 1 et 2 départs des joueurs, B boost.
"""

TILE_CODES = {
    ".": ("void", None),
    "R": ("road", None),
    "H": ("grass", None),
    "T": ("dirt", None),
    "G": ("ice", None),
    "C": ("road", "C"),
    "L": ("road", "L"),
    "1": ("road", "1"),
    "2": ("road", "2"),
    "B": ("road", "B"),
}

# Liste des circuits. Le premier (Anneau) est celui de départ : le menu
# commence dessus. start_angle est l'angle de départ des voitures (0 = vers
# la droite).
TRACKS = [
    #Circuit le plus basique des 3 ; mets en avant chque type de bloc (un thème par côté de l'anneau).
    #Il permet de découvrir chaque type de terrain et de se familiariser avec les commandes du jeu.
    {
        "name": "Anneau",
        "text": [
            "................",
            "...RR1RLRRBHH...",
            "..RRR2RLRRBRRR..",
            ".RR..........RR.",
            ".RR..........RR.",
            ".CC..........CC.",
            ".TT..........RR.",
            ".TT..........BB.",
            ".RR..........RR.",
            "..RRGGGRCRRBRR..",
            "...RGGGRCRRBR...",
            "................",
        ],
        "laps": 3,
        "start_angle": 0,
    },
    #Circuit le plus technique : Il met en avant le thème de la glace, il y a donc peu d'adhérence ce qui, 
    #combiné à des virages serrés le rend complexe.
    {
        "name": "Glacier",
        "text": [
            "................",
            "...RR1RLRB......",
            "..GRR2RLRBG.....",
            ".GG.......GG....",
            ".CC.......GGG...",
            ".GG.......GGGG..",
            "..GGGGG......BB.",
            "...GGGG......CC.",
            ".....GG......GG.",
            "......GGGCGGGG..",
            ".......GGCGGG...",
            "................",
        ],
        "laps": 3,
        "start_angle": 0,
    },
    #Circuit intermédiaire : Il met en avant le thème de la terre/herbe, il y a donc une adhérence modérée. 
    #Les boost avant les virages aisni que l'alternance de terre et d'herbe mettent en avant les différentes physique des blocs. 
    {
        "name": "Prairie",
        "text": [
            "................",
            "...RR1RLRHHBH...",
            "..RRR2RLRHHBHH..",
            ".BB..........HH.",
            ".TT..........CC.",
            ".TT..........TT.",
            ".CC....TTTCTTT..",
            ".TT....HHHCTT...",
            ".TT....TT.......",
            "..THTHTH........",
            "...HTHT.........",
            "................",
        ],
        "laps": 3,
        "start_angle": 0,
    },
]
