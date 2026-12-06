import math

DUGUMLER = {
    "S": (0, 50),
    "A": (20, 80),
    "B": (20, 20),
    "C": (40, 55),
    "D": (45, 15),
    "E": (60, 85),
    "F": (65, 40),
    "H": (85, 70),
    "I": (80, 10),
    "G": (100, 45),
    "J": (100, 95),
}

KENARLAR = [
    ("S", "A", 37),
    ("S", "B", 37),
    ("S", "C", 42),
    ("A", "C", 33),
    ("A", "E", 41),
    ("B", "D", 26),
    ("C", "E", 38),
    ("C", "F", 65),
    ("D", "F", 33),
    ("D", "I", 36),
    ("E", "H", 30),
    ("F", "H", 37),
    ("F", "G", 36),
    ("H", "G", 30),
    ("I", "G", 41),
]

VARSAYILAN_BASLANGIC = "S"
VARSAYILAN_HEDEF = "G"

KOMSULAR = {d: [] for d in DUGUMLER}
for a, b, maliyet in KENARLAR:
    KOMSULAR[a].append((b, maliyet))
    KOMSULAR[b].append((a, maliyet))
for d in KOMSULAR:
    KOMSULAR[d].sort()


def kenar_maliyeti(a, b):
    for komsu, maliyet in KOMSULAR[a]:
        if komsu == b:
            return maliyet
    return None


def h(dugum, hedef):
    x1, y1 = DUGUMLER[dugum]
    x2, y2 = DUGUMLER[hedef]
    return int(math.hypot(x1 - x2, y1 - y2))


def yol_maliyeti(yol):
    toplam = 0
    for i in range(len(yol) - 1):
        toplam += kenar_maliyeti(yol[i], yol[i + 1])
    return toplam
