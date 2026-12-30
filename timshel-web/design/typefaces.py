"""Build Alder, Alder Italic and Blackthorn from vector outlines and seeded cuts.

Run from timshel-web with Python 3.12 and design/requirements.txt. Compare
the WOFF2 files in proofs/fonts with assets before updating the web edition.
"""

import random
import string
from math import hypot, radians, tan
from pathlib import Path

import shapely as sh
from shapely import box as b, union_all as u
from shapely.affinity import rotate, scale, skew, translate
from fontTools import agl
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

output = Path(__file__).resolve().parents[1] / "proofs" / "fonts"
output.mkdir(parents=True, exist_ok=True)


# The seven hand-drawn outlines in each series spell TIMSHEL. The two
# outer weights are the starting point for the rest of the alphabet.
def outline(s):
    it = iter(s.replace("C", "C ").split())
    pts = []
    for v in it:
        if v == "C":
            a, b = pts[-1]
            c, d, e, f, g, h = [float(next(it)) for _ in range(6)]
            for j in range(1, 21):
                t = j / 20
                u = 1 - t
                pts.append(
                    (
                        u**3 * a + 3 * t * u * u * c + 3 * t * t * u * e + t**3 * g,
                        u**3 * b + 3 * t * u * u * d + 3 * t * t * u * f + t**3 * h,
                    )
                )
        else:
            pts.append((float(v), float(next(it))))
    return sh.Polygon(pts).buffer(0)


series = [
    (
        "Alder",
        [12, 14, 12, 13, 14, 12],
        [
            "0 0 77 0 78 12 48 11 47 100 30 100 30 11 0 12",
            "0 0 17 0 16 100 0 100",
            "0 100 1 0 18 0 50 73 80 0 97 0 98 100 81 100 80 23 47 101 43 101 10 24 10 100",
            "58 4 57 18 C47 10 41 8 31 8 C12 8 9 25 23 34 46 47 C61 55 66 64 64 77 C60 101 29 108 1 96 0 80 C12 90 21 93 31 92 C50 91 54 73 37 63 16 51 C-12 34 0 0 29 -1 C39 -2 48 0 58 4",
            "0 0 17 0 17 43 61 43 61 0 78 0 78 100 61 100 61 54 17 54 17 100 0 100",
            "0 0 57 0 58 11 17 10 17 43 51 43 51 54 17 53 17 90 60 89 58 100 0 100",
            "0 0 17 0 17 90 57 88 55 100 0 100",
        ],
    ),
    (
        "Ironwood",
        [5, 6, 5, 5, 6, 6],
        [
            "0 0 56 0 56 18 39 18 39 100 17 100 17 18 0 18",
            "0 0 22 0 22 100 0 100",
            "0 100 0 0 27 0 38 55 49 0 75 0 75 100 55 100 56 37 44 100 30 100 17 37 18 100",
            "51 3 51 22 C32 13 21 16 22 25 C23 31 30 36 39 43 C51 53 56 62 55 76 C54 98 35 107 2 98 2 77 C23 89 35 84 33 75 C33 70 27 65 15 55 C4 46 0 37 0 25 C0 2 19 -6 51 3",
            "0 0 22 0 22 39 36 39 36 0 58 0 58 100 36 100 36 57 22 57 22 100 0 100",
            "0 0 47 0 47 18 22 18 22 40 43 40 43 57 22 57 22 82 48 82 48 100 0 100",
            "0 0 22 0 22 82 45 82 45 100 0 100",
        ],
    ),
    (
        "Blackthorn",
        [8, 10, 8, 8, 10, 9],
        [
            "0 0 74 0 72 15 48 15 48 100 26 100 26 15 0 15",
            "0 0 22 0 22 100 0 100",
            "0 100 0 0 22 0 45 51 68 0 89 0 89 100 68 100 68 37 45 82 42 82 18 37 18 100",
            "61 4 59 21 43 15 30 15 22 21 22 28 27 34 52 49 62 59 65 71 62 85 49 97 33 102 13 100 0 95 2 77 20 85 33 85 42 80 43 72 36 65 12 50 3 40 0 27 4 14 16 3 33 -2 48 0",
            "0 0 22 0 22 42 53 42 53 0 75 0 75 100 53 100 53 58 22 58 22 100 0 100",
            "0 0 59 0 57 15 22 15 22 42 53 42 51 57 22 57 22 85 61 85 59 100 0 100",
            "0 0 22 0 22 85 57 85 55 100 0 100",
        ],
    ),
]


def wear(g, n):
    rng = random
    pts = []
    for a, b in zip(list(g.exterior.coords), list(g.exterior.coords)[1:]):
        steps = max(1, round(hypot(a[0] - b[0], a[1] - b[1]) / 2))
        for j in range(steps):
            pts.append(
                tuple(
                    x + (y - x) * j / steps + rng.uniform(-1, 1) * [0.17, 0.24, 0.38][n]
                    for x, y in zip(a, b)
                )
            )
    g = sh.Polygon(pts).buffer(0)
    width = g.bounds[2]
    cuts = []
    for i in range(round([35, 55, 72][n] * min(1, width / 58))):
        x = rng.uniform(0, width)
        y = rng.uniform(0, 100)
        if i % 3 == 0:
            y = rng.choice([0, 100])
        r = rng.uniform(0.06, 0.34)
        h = rng.uniform(0.4, 6 if i % 3 else 11)
        if y > 50:
            h = -h
        cuts.append(
            sh.Polygon(
                [(x - r, y), (x + r, y - 0.25 * h), (x + rng.uniform(-0.5, 0.5), y + h)]
            )
        )
    return g.difference(sh.union_all(cuts))


families = {}


def oval(x, y, w, h):
    p = scale(sh.Point(x + w / 2, y + h / 2).buffer(1, quad_segs=20), w / 2, h / 2)
    return p.simplify(min(w, h) * 0.014) if i else p


def rough(g):
    def edge(r):
        return wear(sh.Polygon(r), i)

    return edge(g.exterior).difference(u([sh.Polygon(r) for r in g.interiors]))


for i in [0, 2]:
    name, gaps, forms = series[i]
    random.seed(i + 80)
    f = {c: wear(outline(a), i) for c, a in zip("TIMSHEL", forms)}
    t = 22 if i else 17
    v = 16 if i else 10

    def ring(x, y, w, h, stroke=t):
        return oval(x, y, w, h) - oval(x + stroke, y + v, w - 2 * stroke, h - 2 * v)

    def bowl(y, w, h):
        return (oval(0, y, w, h) | b(0, y, w / 2, y + h)) - (
            oval(t, y + v, w - 2 * t, h - 2 * v) | b(t, y + v, w / 2, y + h - v)
        )

    bar = b(0, 0, t, 100)
    p = bowl(0, 70, 59) | bar
    o = ring(0, -2, 90, 104)
    c = o - outline("76 12 95 -5 95 106 76 88 48 75 48 26")
    d = {}

    def alt(a, z):
        return outline(z if i else a)

    d["A"] = alt(
        "0 100 39 0 50 0 90 100 71 100 60 71 23 71 12 100",
        "0 100 34 0 56 0 90 100 67 100 60 76 28 76 20 100",
    ) - alt("27 61 42 22 56 61", "32 60 44 23 55 60")
    d["B"] = bowl(0, 65, 54) | bowl(43, 71, 57)
    d["C"] = c
    d["D"] = bowl(0, 85, 100)
    d["F"] = outline(
        f"0 0 59 0 58 {v} {t} {v} {t} 43 51 43 50 {43 + v} {t} {43 + v} {t} 100 0 100"
    )
    d["G"] = c | b(46, 48, 80, 48 + v) | b(80 - t, 49, 80, 91)
    d["J"] = alt(
        "34 0 51 0 51 71 C51 99 29 108 0 98 0 85 C22 98 34 90 34 71",
        "32 0 54 0 54 74 50 88 40 98 24 102 0 99 1 81 20 85 30 80 32 72",
    )
    d["K"] = bar | alt(
        "10 55 58 0 73 0 33 45 79 100 57 100 21 56 11 67",
        "10 53 54 0 77 0 39 46 80 100 53 100 25 60 13 72",
    )
    d["N"] = alt(
        "0 100 0 0 14 0 67 73 67 0 78 0 78 100 67 100 11 23 11 100",
        "0 100 0 0 20 0 58 64 58 0 77 0 77 100 58 100 19 36 19 100",
    )
    d["O"] = o
    d["P"] = p
    d["Q"] = o | alt("45 77 59 77 92 115 72 115", "43 73 63 73 91 114 67 114")
    d["R"] = p | alt("26 54 44 54 77 100 56 100", "24 52 48 52 77 100 51 100")
    d["U"] = alt(
        "0 0 17 0 17 64 C17 100 66 101 66 65 66 0 78 0 78 65 C78 115 0 115 0 66",
        "0 0 22 0 22 66 25 79 34 85 45 85 54 79 57 66 57 0 78 0 78 67 74 84 61 97 40 102 19 98 5 86 0 70",
    )
    d["V"] = alt(
        "0 0 19 0 46 76 74 0 86 0 47 101 38 101",
        "0 0 24 0 44 72 66 0 87 0 53 101 33 101",
    )
    d["W"] = alt(
        "0 0 18 0 40 75 64 0 74 0 99 75 120 0 132 0 102 101 90 101 66 30 43 101 30 101",
        "0 0 23 0 39 69 57 0 74 0 92 69 108 0 128 0 101 101 81 101 64 40 48 101 27 101",
    )
    d["X"] = alt("0 0 20 0 83 100 62 100", "0 0 25 0 84 100 59 100") | outline(
        f"0 100 {82 - v - 3} 0 82 0 {v + 3} 100"
    )
    d["Y"] = alt(
        "0 0 20 0 46 45 73 0 86 0 52 56 52 100 35 100 35 57",
        "0 0 25 0 44 41 65 0 88 0 55 58 55 100 33 100 33 59",
    )
    d["Z"] = outline(
        f"2 0 75 0 75 6 {t + 2} {100 - v} 76 {100 - v} 74 100 0 100 0 94 {75 - t - 2} {v} 2 {v}"
    )
    d["0"] = ring(0, -2, 73, 104)
    d["1"] = outline(f"0 18 31 0 {19 + t} 0 {19 + t} 100 19 100 19 {v + 6} 0 {v + 16}")
    d["2"] = alt(
        "1 8 C34 -14 77 1 61 37 C55 49 36 66 18 89 65 89 64 100 0 100 0 92 C17 70 48 39 46 25 C45 6 23 4 1 22",
        "1 6 21 -1 42 0 56 7 64 19 63 35 55 49 26 83 65 83 64 100 0 100 0 87 35 44 42 30 39 20 26 16 1 23",
    )
    d["3"] = alt(
        "3 0 62 0 62 6 36 41 C82 40 76 118 0 98 0 85 C62 110 66 37 15 53 14 47 44 11 3 11",
        "2 0 63 0 63 12 40 39 55 44 65 57 66 76 57 92 39 101 17 102 0 98 1 81 24 85 38 82 44 73 43 63 35 56 13 56 13 45 36 17 2 17",
    )
    d["4"] = outline(
        f"0 65 46 0 60 0 60 63 73 63 73 {63 + v} 60 {63 + v} 60 100 {60 - t} 100 {60 - t} {63 + v} 0 {63 + v}"
    ) - outline(f"{60 - t} 23 {60 - t} 63 14 63")
    d["5"] = alt(
        "5 0 61 0 60 12 16 12 15 38 C81 25 85 119 1 98 1 85 C58 111 63 32 4 50",
        "5 0 62 0 60 17 22 17 21 36 41 36 57 43 66 58 66 75 59 90 44 99 24 102 1 98 1 80 23 85 37 82 44 74 44 63 38 55 25 51 3 52",
    )
    d["6"] = ring(0, 38, 68, 64) | alt(
        "0 70 C0 27 19 1 61 -2 61 8 C35 11 16 29 17 70",
        "0 70 3 44 13 22 33 6 62 -2 62 14 43 20 28 35 21 53 21 70",
    )
    d["7"] = outline(
        f"0 0 69 0 69 9 {34 if i else 30} 100 {12 if i else 13} 100 50 {v + 1} 0 {v + 1}"
    )
    d["8"] = ring(2, -2, 64, 56) | ring(0, 42, 68, 60)
    d["9"] = scale(d["6"], -1, -1, origin=(34, 50))
    for ch, g in d.items():
        f[ch] = rough(g)
    # Lowercase, ascenders 0, x-height 70, baseline 100.
    t -= 2
    v -= 1
    o = ring(0, 29, 66, 72)
    stem = b(0, 30, t, 100)

    def mirror(g):
        return scale(g, -1, 1, origin="center")

    def down(g):
        return scale(g, 1, -1, origin=(0, 65))

    n = stem | b(60 - t, 56, 60, 100) | (ring(1, 29, 59, 54, t) - b(0, 56, 65, 92))
    n = n | b(0, 48, t, 78)
    belly = ring(3, 29, 65, 72) | stem
    lc = {
        "b": belly | b(0, 0, t, 50),
        "o": o,
        "n": n,
        "h": n | b(0, 0, t, 45),
        "m": n | translate(n, 60 - t, 0),
        "l": b(0, 0, t, 100),
        "i": stem | oval(-1, -1, t + 2, t + 2),
        "p": belly | b(0, 80, t, 128),
        "u": down(mirror(n)),
    }
    lc["d"] = mirror(lc["b"])
    lc["q"] = mirror(lc["p"])
    lc["a"] = mirror(belly)
    lc["c"] = o - outline("58 35 80 10 80 120 58 95 38 84 38 46")
    lc["e"] = ((o - b(32, 68, 69, 90)) | b(9, 67 - v, 64, 68)) - b(55, 68, 70, 95)
    lc["g"] = (
        lc["a"]
        | b(68 - t, 66, 68, 103)
        | ((ring(4, 75, 64, 55) - b(0, 69, 70, 102)) - b(0, 98, 16, 112))
    )
    lc["r"] = stem | ((ring(1, 29, 62, 63) - b(37, 20, 80, 100)) - b(0, 63, 80, 101))
    lc["j"] = (
        lc["i"]
        | b(0, 90, t, 110)
        | ((ring(t - 46, 85, 46, 45) - b(-55, 76, 30, 108)) - b(-50, 101, -19, 140))
    )
    lc["k"] = b(0, 0, t, 100) | outline(
        f"6 66 {47 if i else 48} 30 {64 if i else 61} 30 32 59 67 100 {44 if i else 48} 100 20 68 6 84"
    )
    lc["f"] = (
        stem
        | b(0, 20, t, 44)
        | b(-9, 30, 39, 30 + v)
        | (ring(0, -1, 52, 48) - b(0, 22, 60, 60) - b(38, -10, 60, 70))
    )
    lc["t"] = (
        b(0, 12, t, 80)
        | b(-9, 30, 39, 30 + v)
        | (ring(0, 54, 54, 47) - b(-1, 50, 60, 78) - b(39, 50, 70, 110))
    )
    for ch in "svwxz":
        lc[ch] = translate(
            scale(
                outline(forms[3]) if ch == "s" else d[ch.upper()],
                0.79,
                0.70,
                origin=(0, 0),
            ),
            0,
            30,
        )
    lc["y"] = lc["v"] | outline("31 98 43 94 27 127 11 127")
    for ch, g in lc.items():
        f[ch] = u(
            [rough(part) for part in sh.get_parts(g.buffer(0)) if part.area > 0.2]
        )

    def lineart(points, w=8):
        return sh.LineString(points).buffer(w / 2, cap_style=2, join_style=2)

    period = oval(0, 83, 17, 17)
    comma = period | outline("9 91 17 91 6 114 0 114")
    colon = period | translate(period, 0, -51)
    quote = outline("0 0 15 0 11 29 3 29")
    slash = lineart([(0, 110), (46, -3)], 9)
    left = outline("29 -6 40 -6 C9 31 9 80 40 116 29 116 C-7 83 -7 30 29 -6")
    bracket = b(0, -5, 11, 116) | b(0, -5, 30, 4) | b(0, 107, 30, 116)
    angle = lineart([(55, 24), (2, 54), (55, 84)], 10)
    plus = b(0, 48, 66, 59) | b(27, 21, 38, 86)
    star = u([rotate(b(22, 0, 30, 50), a, origin=(26, 25)) for a in [0, 60, 120]])
    hash = u(
        [lineart([(x, 97), (x + 12, 4)]) for x in [10, 40]]
        + [b(0, 30, 66, 38), b(0, 62, 66, 70)]
    )
    brace = lineart(
        [(32, -5), (14, 0), (14, 41), (0, 54), (14, 65), (14, 107), (32, 113)], 10
    )
    f.update(
        {
            ".": period,
            ",": comma,
            ":": colon,
            ";": comma | translate(period, 0, -51),
            "!": period | outline("0 0 17 0 13 69 4 69"),
            "?": period
            | outline(
                "-15 6 C24 -16 55 14 24 45 14 55 13 69 3 69 3 50 C28 23 20 3 -15 21"
            ),
            "'": quote,
            '"': quote | translate(quote, 23, 0),
            "-": b(0, 55, 33, 66),
            "–": b(0, 55, 72, 65),
            "—": b(0, 55, 110, 65),
            "_": b(0, 106, 75, 115),
            "/": slash,
            "\\": mirror(slash),
            "(": left,
            ")": mirror(left),
            "[": bracket,
            "]": mirror(bracket),
            "{": brace,
            "}": mirror(brace),
            "<": angle,
            ">": mirror(angle),
            "=": b(0, 33, 62, 43) | b(0, 62, 62, 72),
            "+": plus,
            "×": rotate(plus, 45),
            "*": star,
            "#": hash,
            "|": b(0, -5, 10, 114),
            "^": lineart([(0, 41), (28, 2), (56, 41)]),
            "~": lineart([(0, 62), (19, 49), (49, 61), (68, 48)]),
            "%": ring(0, 0, 34, 42, 9)
            | ring(47, 58, 34, 42, 9)
            | lineart([(9, 100), (71, 0)], 8),
            "$": f["S"] | b(28, -10, 35, 111),
            "&": outline(
                "76 100 60 100 11 38 C-16 -12 76 -16 53 27 C46 42 12 55 15 74 C18 103 60 93 65 48 78 48 C64 126 -20 110 3 62 C13 43 55 23 41 10 C28 0 15 19 27 34"
            ),
            "@": ring(0, -1, 105, 104, 10) - b(59, 62, 113, 86)
            | ring(24, 24, 52, 54, 11)
            | b(65, 25, 76, 76)
            | b(73, 66, 97, 76)
            | b(92, 47, 105, 71),
            "•": oval(0, 40, 21, 21),
            "→": b(0, 49, 85, 59) | lineart([(51, 21), (85, 54), (51, 87)], 10),
        }
    )
    f["`"] = outline("0 0 16 0 26 20 16 20")
    f["’"] = translate(comma, 0, -83)
    f["‘"] = rotate(f["’"], 180)
    for key, ch in [("“", "‘"), ("”", "’")]:
        f[key] = f[ch] | translate(f[ch], 24, 0)
    f["…"] = u([translate(period, j * 26, 0) for j in range(3)])
    assert not set(string.printable[:-6]) - set(f)
    families[name] = {c: translate(g, -g.bounds[0], 0) for c, g in f.items()}
kern = {"fi": 4, "fl": 3, "ff": 4, "ft": 4, "fj": 4}
for a, z, k in [
    ("A", "TVWY", -10),
    ("TVWY", "A", -10),
    ("TVWY", "aeou", -8),
    ("T", "rswcy", -7),
    ("F", "Aao", -5),
    ("L", "TVWY", -9),
    ("P", "A", -7),
    ("Avw", "y", -3),
    ("VY", "i", -2),
    ("AC", "OG", -3),
    ("O", "ATV", -3),
    ("r", "ao", -3),
    ("vwy", "aoe", -2),
    ("T", "O", -3),
    ("Y", "O", -5),
    ("LT", "y", -5),
    ("A", "vwt", -4),
    ("D", "A", -3),
]:
    for l in a:
        for r in z:
            kern[l + r] = k


def gid(c):
    return agl.UV2AGL.get(ord(c), "uni%04X" % ord(c))


def gap(c, name):
    return 5 if name == "Blackthorn" else 6


ITALIC_ANGLE = 12


def alder_italic(regular):
    """Cut a companion for short links at paragraph sizes."""
    random.seed(172)
    letters = regular.copy()

    def cut(points):
        return wear(outline(points), 0)

    # Diamond dots, rising entry strokes and turned feet.
    dot = cut("-1 8 10 -3 21 8 9 19")
    letters["i"] = dot | cut(
        "-5 35 11 29 17 30 17 84 C17 96 23 93 29 86 32 90 C20 106 1 106 1 87 1 40 -5 40"
    )
    letters["j"] = (regular["j"] - b(-1, -6, 45, 20)) | translate(dot, 17, 0)
    letters["l"] = cut("-5 3 16 -2 16 83 C16 95 22 94 30 86 32 91 C20 106 0 106 0 86 0 10 -5 9")
    letters["t"] = cut(
        "11 18 26 9 25 31 51 30 49 40 25 40 25 80 C25 93 32 97 48 85 49 92 "
        "C31 107 9 105 9 82 9 40 0 41 0 33 10 31"
    )
    letters["r"] = cut(
        "-5 34 13 29 14 43 C23 27 35 24 45 34 39 48 30 43 C23 41 15 52 15 65 15 100 -1 100 0 39 -5 39"
    )
    letters["y"] = cut(
        "1 30 18 30 38 81 55 30 68 30 39 101 C28 130 14 135 -1 128 3 116 C14 121 23 120 29 101"
    )
    letters["k"] = cut(
        "-5 3 15 -2 15 67 49 30 65 30 36 58 53 85 C57 92 61 95 68 91 69 96 "
        "C56 105 45 102 39 91 25 68 15 77 15 100 0 100 0 10 -5 9"
    )
    letters["v"] = cut("0 30 18 30 37 85 C46 70 57 48 51 31 64 28 C76 47 55 79 37 101 28 101")
    for c in "aduhnm":
        x = round(regular[c].bounds[2])
        foot = cut("0 78 15 79 15 84 C15 94 20 94 25 87 28 91 C19 104 1 105 0 88")
        letters[c] = (letters[c] - b(x - 15, 83, x + 5, 108)) | translate(foot, x - 15, 0)
    for c in "bhd":
        head = cut("-5 3 15 -2 15 13 0 10 -5 9")
        letters[c] |= translate(head, 53 if c == "d" else 0, 0)

    # Keep the middle of the lowercase steady and allow ink to spread
    # slightly to hold the fine crossbars at small sizes.
    return {
        c: skew(g.buffer(0.95, join_style="mitre", mitre_limit=1.2),
                xs=-ITALIC_ANGLE, origin=(0, 65))
        for c, g in letters.items()
    }


families["AlderItalic"] = alder_italic(families["Alder"])
for name, f in families.items():
    italic = name == "AlderItalic"
    fb = FontBuilder(1000, isTTF=True)
    cmap = {ord(c): gid(c) for c in f}
    cmap[32] = cmap[160] = "space"
    order = [".notdef", "space"] + list(map(gid, f))
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    glyphs = {"space": TTGlyphPen(None).glyph()}
    metrics = {"space": (310, 0)}
    for c, g in list(f.items()) + [("", b(0, 0, 65, 100) - b(8, 8, 57, 92))]:
        pen = TTGlyphPen(None)
        lsb = gap(c, name) * 7
        obj = sh.set_precision(scale(g, 7, -7, origin=(0, 0)), 1)
        for part in sh.get_parts(sh.orient_polygons(obj, exterior_cw=True)):
            if part.area < 2:
                continue
            for loop in [part.exterior, *part.interiors]:
                pts = [
                    (round(x) + lsb, round(y) + 700) for x, y in list(loop.coords)[:-1]
                ]
                pen.moveTo(pts[0])
                for pt in pts[1:]:
                    pen.lineTo(pt)
                pen.closePath()
        key = gid(c) if c else ".notdef"
        glyphs[key] = pen.glyph()
        if italic and c:
            # Measure the advance on the upright stem. The sloping strokes
            # can overhang it, so take the bearing from the actual outline.
            extra = 10 if c in "ilr" else 7 if c in "aduhnm" else 0
            width = round((families["Alder"][c].bounds[2] + extra) * 7) + 2 * lsb
            metrics[key] = (width, glyphs[key].coordinates.calcIntBounds()[0])
        else:
            metrics[key] = (round(g.bounds[2] * 7) + 2 * lsb, lsb)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=850, descent=-260)
    fam = "Timshel Alder" if italic else "Timshel " + name
    full = fam + " Italic" if italic else fam
    fb.setupNameTable(
        dict(
            familyName=fam,
            styleName="Italic" if italic else "Regular",
            uniqueFontIdentifier=full + " 0.100",
            fullName=full,
            psName="TimshelAlder-Italic" if italic else "Timshel" + name + "-Regular",
            version="Version 0.100",
        )
    )
    fb.setupOS2(
        sTypoAscender=850,
        sTypoDescender=-260,
        usWinAscent=850,
        usWinDescent=260,
        sCapHeight=700,
        sxHeight=490,
    )
    fb.setupPost()
    fb.setupMaxp()
    if italic:
        fb.font["head"].macStyle = 2
        fb.font["OS/2"].fsSelection = 1
        fb.font["post"].italicAngle = -ITALIC_ANGLE
        fb.font["hhea"].caretSlopeRise = 1000
        fb.font["hhea"].caretSlopeRun = round(1000 * tan(radians(ITALIC_ANGLE)))
    addOpenTypeFeaturesFromString(
        fb.font,
        "feature kern { "
        + " ".join(
            "pos " + gid(p[0]) + " " + gid(p[1]) + " " + str(7 * k) + ";"
            for p, k in kern.items()
        )
        + " } kern;",
    )
    # Keep the original OpenType timestamps so a rebuild is byte stable.
    fb.font.recalcTimestamp = False
    fb.font["head"].created = fb.font["head"].modified = 3881427517 + (
        name == "Blackthorn"
    )
    fb.font["head"].fontRevision = 0.1
    for fmt in ["ttf", "woff2"]:
        fb.font.flavor = None if fmt == "ttf" else fmt
        fb.save(output / ("Timshel" + name + "." + fmt))
