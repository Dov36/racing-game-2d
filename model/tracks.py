"""Description des circuits sous forme de texte.

Un circuit est une liste de 12 chaînes de 16 caractères : un caractère par
case. Le dictionnaire TILE_CODES traduit chaque caractère en (terrain, bloc).

Terrains : R route, H herbe, T terre, G glace, . vide.
Blocs    : C point de passage, L ligne d'arrivée, 1 et 2 départs des joueurs,
B boost.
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
