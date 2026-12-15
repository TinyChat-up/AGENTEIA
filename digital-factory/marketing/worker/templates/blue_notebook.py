"""Plantilla «blue_notebook»: reto escrito a bolígrafo blanco en un cuaderno azul.

Cumple BLUE_NOTEBOOK_STYLE.md: plano cenital fijo, papel azul mate con lomo y
borde, bolígrafo marfil cuya punta coincide con el extremo de la tinta, y trazos
revelados por distancia recorrida. Nada aparece por opacidad: lo que no se
escribe en cámara ya estaba en la hoja cuando esta se descubre.

Guion admitido (el mismo JSON que quiz_reel): gancho, pregunta con opciones,
cuenta atrás, explicación «a + b = s» / «s × 2 = p» y respuesta, para el
perímetro de un rectángulo. Otra geometría necesita su propio guion de escenas.

Uso:  python3 blue_notebook.py ../../queue/OPO-REEL-002.json salida.mp4
"""
from __future__ import annotations

import base64
import bisect
import hashlib
import json
import math
import random
import re
import sys
import tempfile
import wave
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cairocffi as cairo  # noqa: E402
import numpy as np  # noqa: E402
import reelkit as rk  # noqa: E402
from quiz_reel import check_math, parse_job  # noqa: E402,F401  (check_math lo usa run_queue)
from reelkit import H, W  # noqa: E402

ASSETS = Path(__file__).resolve().parents[2] / "assets" / "blue_ink_assets.zlib.b64"
ASSETS_SHA = "cecf09ca5cedde163258bb187e84e7ff2a6cad429dde951fad720217cdc91031"
INK = rk.hex_rgb("#fffdf5")
PAPER = rk.hex_rgb("#234985")
PX0, PY0, PX1, PY1 = 84, 92, 1034, 1806  # hoja derecha del cuaderno


# ================================================================ letra propia
# Altura de mayúscula = 100, altura de x = 62, línea base y = 0 (y hacia abajo).
# Cada trazo es una lista de puntos; «C» marca una esquina (no se suaviza).
C = "c"
GLYPHS = {
    "a": (62, [[(47, -48), (32, -62), (10, -50), (4, -24), (16, -1), (34, -9), (46, -36), (48, -60, C), (47, -22), (52, -3), (60, -6)]]),
    "c": (50, [[(46, -50), (32, -62), (12, -52), (4, -28), (14, -4), (32, 0), (48, -11)]]),
    "d": (62, [[(46, -46), (30, -60), (10, -50), (4, -24), (16, -1), (34, -9), (46, -38), (50, -104, C), (47, -24), (52, -3), (60, -5)]]),
    "e": (50, [[(6, -31), (28, -35), (43, -44), (38, -58), (24, -62), (8, -48), (4, -24), (16, -3), (32, 0), (48, -11)]]),
    "g": (54, [[(46, -48), (30, -62), (10, -50), (4, -26), (16, -5), (34, -12), (46, -38), (48, -60, C), (47, 0), (38, 26), (18, 32), (4, 22)]]),
    "i": (20, [[(8, -60), (7, -18), (11, -2), (19, -5)], [(9, -85), (10, -82)]]),
    "l": (22, [[(8, -104), (7, -18), (11, -2), (20, -6)]]),
    "m": (74, [[(6, -60), (7, 0)], [(7, -38), (18, -58), (30, -58), (34, -42), (34, 0)], [(34, -38), (46, -58), (58, -57), (62, -42), (62, -14), (66, -1), (73, -3)]]),
    "n": (54, [[(6, -60), (7, 0)], [(7, -36), (20, -58), (36, -58), (42, -42), (42, -14), (46, -1), (53, -4)]]),
    "o": (54, [[(28, -62), (10, -52), (4, -28), (14, -4), (30, 0), (46, -14), (50, -38), (40, -57), (25, -62)]]),
    "p": (54, [[(6, -60), (7, 34)], [(7, -38), (18, -58), (36, -60), (48, -42), (44, -14), (28, -1), (8, -10)]]),
    "r": (38, [[(6, -60), (7, 0)], [(7, -34), (16, -54), (28, -62), (38, -56)]]),
    "s": (42, [[(38, -53), (25, -62), (10, -54), (12, -40), (30, -28), (38, -14), (26, -1), (4, -7)]]),
    "t": (38, [[(18, -92), (16, -20), (22, -2), (37, -6)], [(2, -60), (36, -62)]]),
    "u": (58, [[(6, -60), (5, -22), (14, -2), (30, -4), (42, -24), (44, -60, C), (44, -18), (49, -2), (57, -5)]]),
    "C": (68, [[(66, -84), (48, -100), (22, -88), (6, -50), (14, -14), (38, 0), (66, -14)]]),
    "G": (72, [[(68, -84), (48, -100), (22, -88), (6, -50), (14, -14), (38, 0), (62, -10), (66, -44, C), (42, -44)]]),
    "O": (80, [[(42, -101), (18, -90), (5, -52), (14, -12), (38, 0), (64, -14), (76, -54), (64, -90), (38, -101)]]),
    "P": (62, [[(8, -98), (8, 0)], [(8, -92), (36, -102), (61, -82), (52, -54), (10, -46)]]),
    "R": (64, [[(8, -98), (8, 0)], [(8, -92), (36, -102), (60, -82), (50, -56), (10, -47, C), (36, -30), (63, 0)]]),
    "S": (60, [[(56, -86), (38, -101), (12, -90), (12, -66), (36, -52), (56, -32), (48, -8), (26, 1), (4, -12)]]),
    "¿": (46, [[(27, -84), (28, -81)], [(27, -58), (25, -42), (8, -24), (4, -2), (18, 12), (42, 2)]]),
    "?": (50, [[(6, -82), (20, -100), (42, -96), (47, -74), (28, -54), (24, -30)], [(24, -5), (25, -2)]]),
    "8": (56, [[(45, -84), (28, -101), (9, -88), (14, -66), (38, -48), (48, -24), (29, 0), (8, -14), (12, -38), (38, -60), (46, -84)]]),
    "0": (58, [[(34, -100), (14, -86), (5, -48), (14, -10), (32, 0), (48, -16), (54, -54), (46, -88), (30, -101)]]),
    "5": (56, [[(16, -98), (11, -56, C), (30, -63), (47, -48), (48, -20), (30, 0), (5, -9)], [(16, -98), (48, -100)]]),
    "6": (56, [[(42, -100), (22, -78), (8, -44), (8, -16), (24, 0), (42, -6), (50, -26), (40, -46), (22, -44), (9, -24)]]),
    "+": (54, [[(4, -42), (50, -43)], [(27, -66), (27, -18)]]),
    "×": (48, [[(5, -62), (43, -20)], [(43, -62), (5, -20)]]),
    "=": (54, [[(4, -54), (50, -55)], [(4, -29), (50, -30)]]),
    "…": (70, [[(8, -4), (9, -2)], [(33, -4), (34, -2)], [(58, -4), (59, -2)]]),
    "·": (20, [[(9, -42), (10, -40)]]),
    ")": (26, [[(4, -108), (20, -78), (22, -30), (4, 12)]]),
}
ACCENTS = {"á": ("a", (26, -78, 40, -99)), "é": ("e", (22, -78, 36, -99)), "í": ("i", (9, -78, 22, -99)),
           "ó": ("o", (26, -78, 40, -99)), "ú": ("u", (24, -78, 38, -99))}
# Caracteres tomados de la escritura del propietario (nombre en la biblioteca).
# El 0, el 5, el 6, el 8 y la C de la muestra perdieron forma al extraerse de la foto y se
# confunden a tamaño móvil («26» parecía «25»): esos se dibujan arriba con trazo propio.
OWNER = {"1": "countdown_1", "2": "countdown_2", "3": "countdown_3", "4": "4",
         "7": "7", "A": "A", "B": "B"}


def load_assets():
    raw = zlib.decompress(base64.b64decode(ASSETS.read_text().strip()))
    if hashlib.sha256(raw).hexdigest() != ASSETS_SHA:
        raise ValueError("La biblioteca de trazos no coincide con el SHA-256 esperado")
    return json.loads(raw)["assets"]


# ================================================================ geometría
def catmull(points, step=0.09):
    """Curva suave por los puntos, respetando las esquinas marcadas."""
    runs, cur = [], []
    for p in points:
        cur.append((float(p[0]), float(p[1])))
        if len(p) > 2 and len(cur) > 1:
            runs.append(cur)
            cur = [cur[-1]]
    if len(cur) > 1:
        runs.append(cur)
    out = []
    for r in runs:
        P = [r[0]] + r + [r[-1]]
        for i in range(1, len(P) - 2):
            p0, p1, p2, p3 = P[i - 1:i + 3]
            for k in range(int(1 / step)):
                u = k * step
                out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * u
                                        + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u
                                        + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in (0, 1)))
        out.append(r[-1])
    return out


def chain(paths, tol=1.5):
    """Une trazos de la biblioteca que comparten extremo, para no levantar el boli sin motivo."""
    left = [list(map(tuple, p)) for p in paths]
    # se empieza por el extremo más alto, como al escribir
    left.sort(key=lambda p: min(p[0][1], p[-1][1]))
    out = []
    while left:
        cur = left.pop(0)
        degree = lambda q: sum(math.dist(q, e) <= tol for p in left for e in (p[0], p[-1]))  # noqa: E731
        if degree(cur[-1]) == 0 and (degree(cur[0]) > 0 or cur[-1][1] < cur[0][1] - 2):
            cur.reverse()
        go = True
        while go:
            go = False
            for k, p in enumerate(left):
                if math.dist(cur[-1], p[0]) <= tol or math.dist(cur[-1], p[-1]) <= tol:
                    q = left.pop(k)
                    if math.dist(cur[-1], q[0]) > tol:
                        q.reverse()
                    cur += q[1:]
                    go = True
                    break
        out.append(cur)
    return out


def iron(path, size, sigma=0.05):
    """Quita el escalonado de píxel de un trazo de la biblioteca sin cambiar su forma.
    sigma es relativo al tamaño del carácter; los extremos no se mueven."""
    cum = [0.0]
    for a, b in zip(path, path[1:]):
        cum.append(cum[-1] + math.dist(a, b))
    if cum[-1] < 0.12 * size:
        return path
    n = max(8, int(cum[-1] / size * 40))
    u = np.linspace(0, cum[-1], n)
    P = np.stack([np.interp(u, cum, [q[k] for q in path]) for k in (0, 1)], 1)
    pad = n - 1
    Q = np.concatenate([2 * P[0] - P[1:][::-1], P, 2 * P[-1] - P[:-1][::-1]])  # reflejo que fija los extremos
    s = sigma * size / (cum[-1] / (n - 1))
    k = np.exp(-.5 * (np.arange(-pad, pad + 1) / s) ** 2)
    k /= k.sum()
    Q = np.stack([np.convolve(Q[:, j], k, "same")[pad:pad + n] for j in (0, 1)], 1)
    return [tuple(q) for q in Q]


class Hand:
    """Compone texto manuscrito como lista de trazos (polilíneas en píxeles)."""

    def __init__(self):
        self.A = load_assets()
        self.rng = random.Random(2)
        self.used_owner, self.used_own = set(), set()

    def _parts(self, name):
        """Trazos encadenados, sin las espuelas mínimas que deja la esqueletización."""
        a = self.A[name]
        size = a["h"]
        keep = [p for p in a["paths"] if sum(math.dist(u, v) for u, v in zip(p, p[1:])) > 0.09 * size
                or min(sum(math.dist(e, f) <= 1.5 for q in a["paths"] if q is not p for f in (q[0], q[-1]))
                       for e in (p[0], p[-1])) > 0]
        return chain(keep)

    def asset(self, name, x, y, h, animate=True):
        """Dibujo de la biblioteca con altura h y esquina superior izquierda (x, y)."""
        a = self.A[name]
        pts = [q for p in a["paths"] for q in p]
        x0, y0 = min(q[0] for q in pts), min(q[1] for q in pts)
        k = h / (max(q[1] for q in pts) - y0)
        self.used_owner.add(name)
        paths = [iron(p, a["h"]) for p in self._parts(name)] if animate else a["paths"]
        return [catmull([(x + (q[0] - x0) * k, y + (q[1] - y0) * k) for q in p]) for p in paths]

    def glyph(self, ch):
        if ch in OWNER:
            a = self.A[OWNER[ch]]
            pts = [q for p in a["paths"] for q in p]
            x0, y1 = min(q[0] for q in pts), max(q[1] for q in pts)
            k = 100 / (y1 - min(q[1] for q in pts))
            self.used_owner.add(OWNER[ch])
            st = [[((q[0] - x0) * k + 4, (q[1] - y1) * k) for q in iron(p, a["h"])] for p in self._parts(OWNER[ch])]
            return (max(q[0] for q in pts) - x0) * k + 8, st, 0.0
        accent = None
        if ch in ACCENTS:
            ch, accent = ACCENTS[ch]
        adv, st = GLYPHS[ch]
        st = [list(s) for s in st]
        if accent:
            if ch == "i":
                st = st[:1]
            st.append([accent[:2], accent[2:]])
        self.used_own.add(ch)
        return adv, st, 0.12

    def width(self, text, cap):
        k, x = cap / 100, 0
        for ch in text:
            x += 40 if ch == " " else self.glyph(ch)[0] + 11
        return (x - 11) * k

    def text(self, text, x, base, cap, align="left", jitter=1.0):
        k, R = cap / 100, self.rng
        if align == "center":
            x -= self.width(text, cap) / 2
        out, cx = [], 0.0
        for ch in text:
            if ch == " ":
                cx += 40
                continue
            adv, strokes, slant = self.glyph(ch)
            rot, dy, sc = R.uniform(-.025, .025) * jitter, R.uniform(-2.2, 2.2) * jitter, 1 + R.uniform(-.03, .03) * jitter
            for s in strokes:
                pts = []
                for q in s:
                    gx, gy = q[0] * sc - q[1] * slant, q[1] * sc
                    gx, gy = gx - gy * rot, gy + gx * rot + dy
                    pts.append((x + (cx + gx) * k, base + gy * k, *q[2:]))
                out.append(catmull(pts))
            cx += adv + 11
        return out

    def line(self, x0, y0, x1, y1, wob=2.0):
        """Recta a mano alzada: casi recta, con un temblor mínimo."""
        R, n = self.rng, 5
        L = math.dist((x0, y0), (x1, y1))
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        pts = []
        for i in range(n):
            f, d = i / (n - 1), 0 if i in (0, n - 1) else R.uniform(-wob, wob)
            pts.append((x0 + (x1 - x0) * f + nx * d, y0 + (y1 - y0) * f + ny * d))
        return catmull(pts)

    def ring(self, cx, cy, rx, ry):
        """Óvalo rápido que se cierra pasándose un poco, como al rodear una respuesta."""
        pts = []
        for i in range(25):
            a = -2.2 + i * (2 * math.pi + 0.45) / 24
            g = 1 + 0.035 * (i / 24) + self.rng.uniform(-.005, .005)
            q = [math.copysign(abs(v) ** .72, v) for v in (math.cos(a), math.sin(a))]  # algo rectangular: no pisa el texto
            pts.append((cx + rx * g * q[0], cy + ry * g * q[1]))
        return catmull(pts)


# ================================================================ línea de tiempo
class Stroke:
    def __init__(self, pts, width, page):
        self.pts, self.w, self.page = pts, width, page
        self.cum = [0.0]
        cost = [0.0]
        for i in range(1, len(pts)):
            d = math.dist(pts[i - 1], pts[i])
            turn = 0.0
            if 1 < i:
                a = math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0])
                b = math.atan2(pts[i - 1][1] - pts[i - 2][1], pts[i - 1][0] - pts[i - 2][0])
                turn = abs((a - b + math.pi) % (2 * math.pi) - math.pi)
            self.cum.append(self.cum[-1] + d)
            cost.append(cost[-1] + d * (1 + min(1.2, 1.6 * turn)))  # más lento en las curvas
        self.len = self.cum[-1]
        self.cost, self.total = cost, cost[-1] or 1e-6
        self.t0 = self.t1 = 0.0

    def dist_at(self, t):
        u = rk.clamp((t - self.t0) / (self.t1 - self.t0))
        u = 0.55 * u + 0.45 * u * u * (3 - 2 * u)  # arranque y frenada suaves
        c = u * self.total
        i = min(len(self.cost) - 1, max(1, bisect.bisect_left(self.cost, c)))
        d = self.cost[i] - self.cost[i - 1]
        f = (c - self.cost[i - 1]) / d if d else 1
        return self.cum[i - 1] + f * (self.cum[i] - self.cum[i - 1])

    def upto(self, dist):
        """Puntos visibles hasta una distancia; el último es la posición exacta de la punta."""
        i = min(len(self.cum) - 1, max(1, bisect.bisect_left(self.cum, dist)))
        d = self.cum[i] - self.cum[i - 1]
        f = (dist - self.cum[i - 1]) / d if d else 1
        a, b = self.pts[i - 1], self.pts[i]
        return self.pts[:i] + [(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)]


def trace(ctx, pts, width):
    ctx.set_source_rgb(*INK)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_width(width)
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def np_surface(rgb):
    """rgb float [0,1] (h, w, 3) → superficie cairo opaca."""
    h, w = rgb.shape[:2]
    a = np.empty((h, w, 4), np.uint8)
    a[..., :3] = (np.clip(rgb[..., ::-1], 0, 1) * 255 + 0.5).astype(np.uint8)
    a[..., 3] = 255
    return cairo.ImageSurface.create_for_data(bytearray(a.tobytes()), cairo.FORMAT_ARGB32, w, h, w * 4)


def smooth_noise(h, w, cell, rng, cell_x=None):
    """Ruido de baja frecuencia por interpolación bilineal."""
    cell_x = cell_x or cell
    g = rng.standard_normal((h // cell + 2, w // cell_x + 2))
    y, x = np.arange(h) / cell, np.arange(w) / cell_x
    yi, xi = y.astype(int), x.astype(int)
    fy, fx = (y - yi)[:, None], (x - xi)[None]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a, b = g[yi][:, xi], g[yi][:, xi + 1]
    c, d = g[yi + 1][:, xi], g[yi + 1][:, xi + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


class NotebookReel:
    LEN = 25.0
    FLIPS = ((2.35, 0.65), (17.75, 0.65))  # (inicio, duración) de cada paso de hoja

    def __init__(self, job):
        self.job = job
        base = parse_job(job)
        self.base = base
        R = base["roles"]
        m = re.search(r"(\d+)\s*cm\s*por\s*(\d+)\s*cm", R["question"]["text"])
        eq = [ln.strip() for ln in R["explain"]["text"].split("\n") if ln.strip()]
        if not m or len(eq) != 2:
            raise ValueError("blue_notebook solo cubre el perímetro de un rectángulo «A cm por B cm» con dos pasos")
        self.a, self.b = int(m.group(1)), int(m.group(2))
        if f"{2 * (self.a + self.b)} cm" != base["value"]:
            raise ValueError("La respuesta del guion no es 2 × (largo + ancho)")
        self.eq = eq
        self.hand = Hand()
        self.strokes: list[Stroke] = []
        self.pre = {0: [], 1: [], 2: []}
        self.ticks = []
        self._write_script()
        self.strokes.sort(key=lambda s: s.t0)
        for p, q in zip(self.strokes, self.strokes[1:]):
            if q.t0 < p.t1 - 1e-6:
                raise ValueError("Dos trazos se solapan en el tiempo")
        self._make_scene()
        self._reset()
        f1, f2 = self.FLIPS
        cd = self.ticks
        self.P = {**base, "duration": self.LEN, "scenes": [
            {"name": "gancho", "start": 0, "end": f1[0]},
            {"name": "pregunta", "start": f1[0], "end": cd[0]},
            {"name": "cuenta atrás", "start": cd[0], "end": cd[0] + 3},
            {"name": "explicación", "start": cd[0] + 3, "end": f2[0]},
            {"name": "respuesta", "start": f2[0], "end": self.LEN}]}
        self.review_times = [0.0, 1.0, 2.1, 2.7, 3.6, 5.6, 7.6, 10.4, 12.2, 13.4, 14.6, 17.5, 19.0, 21.4, 22.8, 24.8]
        self.meta = {
            "rights": "Original: papel, bolígrafo y rótulos generados por código; trazos manuscritos de la biblioteca "
                      "aportada por el propietario (assets/blue_ink_assets.zlib.b64). Sin tipografías, fotografías ni "
                      "música de terceros.",
            "audio": "Roce de escritura, paso de hoja y tic de cuenta atrás sintetizados por código, a bajo volumen "
                     "(sin música ni voz). Se entiende sin sonido.",
            "ink_sources": {"propietario": sorted(self.hand.used_owner),
                            "aproximados_por_codigo": sorted(self.hand.used_own)},
        }
        self.extra_checks = {"ink_inside_safe_zones": self._safe(), "strokes_do_not_overlap_in_time": True}

    # ------------------------------------------------------------ guion escrito
    def write(self, strokes, t0, t1, width, page):
        """Reparte [t0, t1] entre trazos y saltos según la distancia de cada uno."""
        S = [Stroke(p, width, page) for p in strokes]
        gaps = [math.dist(a.pts[-1], b.pts[0]) for a, b in zip(S, S[1:])] + [0]
        cost = sum(s.total + 26 for s in S) + sum(0.45 * g + 14 for g in gaps[:-1])
        k, t = (t1 - t0) / cost, t0
        for s, g in zip(S, gaps):
            s.t0, s.t1 = t, t + k * (s.total + 26)
            t = s.t1 + k * (0.45 * g + 14)
        self.strokes += S
        return S

    def _write_script(self):
        T, R = self.hand, self.base["roles"]
        sig = "OpoCulter · " + self.job.get("series_label", "Reto")
        # ---- hoja 1: gancho
        words = R["hook"]["text"].split()
        k = next(i for i, w in enumerate(words) if w == "o")
        l1, l2 = " ".join(words[:k]), words[k + 1]
        self.pre[0] += [(p, 9) for p in T.asset("reto_de_hoy", 222, 372, 88, animate=False)]
        sub = self.job.get("hook_chip", "").upper().replace("RETO ", "").title()
        self.pre[0] += [(p, 7) for p in T.text(sub, 540, 548, 60, "center")]
        cap = 150
        while T.width(l1, cap) > 830:
            cap -= 2
        self.pre[0] += [(p, 15) for p in T.text(l1, 545, 830, cap, "center")]
        # la segunda línea se escribe en cámara desde el primer fotograma
        full = T.text("o " + l2, 545, 1070, cap, "center")
        self.pre[0] += [(full[0], 15)]
        self.write(full[1:], -0.25, 1.2, 15, 0)
        wl = T.width("o " + l2, cap)
        self.write([T.line(545 - wl / 2 + 10, 1142, 545 + wl / 2, 1126, 3)], 1.35, 1.65, 13, 0)
        # ---- hoja 2: enunciado, cuenta atrás y explicación
        self.pre[1] += [(p, 5) for p in T.text(sig, 540, 204, 42, "center")]
        x0, y0, x1, y1 = 320, 322, 760, 597  # 440 × 275 px = proporción 8:5
        assert abs((x1 - x0) / (y1 - y0) - self.a / self.b) < 1e-6, "El dibujo debe estar a escala"
        top, right = T.line(x0, y0, x1, y0), T.line(x1, y0, x1, y1)
        bottom, left = T.line(x1, y1, x0, y1), T.line(x0, y1, x0, y0)
        la, lb = f"{self.a} cm", f"{self.b} cm"
        self.write([top, right, bottom, left], 3.05, 3.85, 9, 1)
        self.write(T.text(la, 540, 300, 62, "center"), 3.95, 4.35, 9, 1)
        self.write(T.text(lb, 786, 490, 66), 4.45, 4.85, 9, 1)
        q = re.split(r"(?<=\.)\s+", R["question"]["text"])[-1].split()
        self.write(T.text(" ".join(q[:2]), 540, 780, 88, "center"), 5.0, 5.7, 11, 1)
        self.write(T.text(" ".join(q[2:]), 540, 886, 88, "center"), 5.86, 6.6, 11, 1)
        ch = R["question"]["choices"]
        cap = 62
        ws = [T.width(x, cap) for x in ch]
        gap = (810 - sum(ws)) / (len(ws) - 1)
        xs = [140 + sum(ws[:i]) + gap * i for i in range(len(ws))]
        for i, (x, w, s) in enumerate(zip(xs, ws, ch)):
            self.write(T.text(self.base["letters"][i], x + w / 2, 978, 58, "center") + T.text(s, x, 1064, cap),
                       6.8 + i * 0.5, 7.22 + i * 0.5, 9, 1)
        self.options = [(x, w) for x, w in zip(xs, ws)]
        self.write(T.text(R["countdown"]["text"], 140, 1216, 76), 8.4, 8.75, 9, 1)
        self.ticks = [8.85, 9.85, 10.85]
        for i, d in enumerate("321"):
            self.write(T.text(d, 490 + i * 145, 1226, 100), self.ticks[i], self.ticks[i] + 0.42, 12, 1)
        # recorre dos lados → suma; recorre los otros dos → por dos
        cap = 84
        self.write([T.line(x0, y0, x1, y0, 1), T.line(x1, y0, x1, y1, 1)], 11.9, 12.42, 19, 1)
        self.write(T.text(self.eq[0], 140, 1352, cap), 12.66, 13.5, 11, 1)
        self.write([T.line(x1, y1, x0, y1, 1)], 13.75, 14.05, 19, 1)
        self.write(T.text(la, 540, 672, 54, "center"), 14.12, 14.42, 9, 1)
        self.write([T.line(x0, y1, x0, y0, 1)], 14.5, 14.75, 19, 1)
        self.write(T.text(lb, 136, 490, 58), 14.82, 15.1, 9, 1)
        self.write(T.text(self.eq[1], 140, 1476, cap), 15.32, 16.2, 11, 1)
        ox, ow = self.options[self.base["correct"]]
        self.write([T.ring(ox + ow / 2, 1000, ow / 2 + 34, 94)], 16.45, 16.85, 9, 1)
        # ---- hoja 3: respuesta y llamada a la acción
        name, _, claim = self.base["brand_line"].partition("·")
        self.pre[2] += [(p, 11) for p in T.text(name.strip(), 540, 300, 104, "center")]
        self.pre[2] += [(p, 7) for p in T.text(claim.strip(), 540, 404, 58, "center")]
        v = self.base["value"]
        self.write(T.text(v, 540, 690, 200, "center"), 18.45, 19.08, 20, 2)
        self.write([T.line(250, 752, 830, 738, 3)], 19.26, 19.44, 12, 2)
        rl = "Respuesta " + self.base["letters"][self.base["correct"]]
        wl = T.width(rl, 88)
        self.write(T.text(rl, 480, 890, 88, "center"), 19.64, 20.28, 11, 2)
        self.write(T.asset("check", 480 + wl / 2 + 30, 795, 104), 20.38, 20.56, 12, 2)
        tip = self.job.get("tip", "")
        if tip:
            a, _, b = tip.partition("=")
            self.write(T.text(a.strip() + " =", 540, 1065, 84, "center"), 20.74, 21.3, 10, 2)
            self.write(T.text(b.strip(), 530, 1178, 84, "center"), 21.46, 22.02, 10, 2)
        cta = self.job.get("cta", "Guárdalo para repasar").split()
        self.write(T.text(cta[0], 510, 1345, 104, "center"), 22.2, 22.72, 14, 2)
        self.write(T.text(" ".join(cta[1:]), 510, 1452, 78, "center"), 22.88, 23.4, 10, 2)

    def _safe(self):
        """Toda la tinta entre y=150 e y=1500, y fuera de la columna de botones bajo y=1100."""
        self.ink_box = [1e9, 1e9, 0, 0]
        ok = True
        for pts, w in [(s.pts, s.w) for s in self.strokes] + [x for v in self.pre.values() for x in v]:
            for x, y in pts:
                b, r = self.ink_box, w / 2
                self.ink_box = [min(b[0], x - r), min(b[1], y - r), max(b[2], x + r), max(b[3], y + r)]
                ok &= 150 <= y - r and y + r <= 1500 and x - r >= PX0 + 12 and x + r <= (930 if y > 1100 else 1000)
        return bool(ok)

    # ------------------------------------------------------------ cuaderno
    def _make_scene(self):
        rng = np.random.default_rng(7)
        yy, xx = np.mgrid[0:H, 0:W]
        # mesa: madera clara desaturada, discreta
        grain = smooth_noise(H, W, 220, rng, 14) * .02 + smooth_noise(H, W, 60, rng, 5) * .012 + rng.standard_normal((H, W)) * .008
        light = 1.06 - .22 * (xx / W * .45 + yy / H * .55)
        self.desk = np_surface((np.array([.66, .59, .50])[None, None] + grain[..., None]) * light[..., None])
        # papel azul mate: fibra fina, ondulación leve, luz desde arriba a la izquierda
        pw, ph = PX1 - PX0, PY1 - PY0
        yy, xx = np.mgrid[0:ph, 0:pw]
        tex = rng.standard_normal((ph, pw))
        tex = (tex + np.roll(tex, 1, 0) + np.roll(tex, 1, 1)) / 1.7 * .011 + smooth_noise(ph, pw, 5, rng) * .006 + smooth_noise(ph, pw, 150, rng) * .008
        light = 1.13 - .26 * (xx / pw * .4 + yy / ph * .6)
        light -= .42 * np.exp(-xx / 34) + .10 * np.exp(-xx / 150)  # caída hacia el lomo
        light += .05 * np.exp(-((xx - 170) / 70.) ** 2)
        rgb = np.array(PAPER)[None, None] * light[..., None] + tex[..., None]
        rule = ((yy - 40) % 62 == 0) & (yy > 100)
        rgb[rule] += .032
        self.paper = np_surface(rgb)
        self.paper_back = np_surface(np.array(PAPER)[None, None] * (.98 + .06 * xx / pw)[..., None] + tex[..., None])
        # todo lo fijo que hay bajo la hoja activa
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(s)
        c.set_source_surface(self.desk)
        c.paint()
        for i in range(16):  # sombra del cuaderno sobre la mesa
            rk.round_rect(c, -60 + 6, PY0 + 10, PX1 + 60 + 12 + i * 1.6, PY1 - PY0 + 8 + i * 2.0, 34)
            c.set_source_rgba(.08, .05, .03, .035)
            c.fill()
        rk.round_rect(c, -60, PY0 - 9, PX1 + 60 + 15, PY1 - PY0 + 18, 30)  # tapa
        c.set_source_rgb(*rk.hex_rgb("#13294d"))
        c.fill()
        for i in range(5, -1, -1):  # canto: hojas apiladas
            rk.round_rect(c, -60, PY0, PX1 + 60 + i * 1.8, PY1 - PY0 + i * 1.1, 24)
            f = .80 + .10 * (i % 2)
            c.set_source_rgb(*(min(1, v * f + .06) for v in PAPER))
            c.fill()
        c.save()  # hoja izquierda, apenas visible
        c.rectangle(0, PY0, PX0, PY1 - PY0)
        c.clip()
        c.set_source_surface(self.paper_back, PX0 - pw, PY0)
        c.paint()
        c.set_source(self._gutter())
        c.paint()
        c.restore()
        self.base_surf = s
        self.pen = self._make_pen()

    @staticmethod
    def _gutter():
        g = cairo.LinearGradient(0, 0, PX0, 0)
        g.add_color_stop_rgba(0, 0, 0, .05, .04)
        g.add_color_stop_rgba(.55, 0, 0, .05, .14)
        g.add_color_stop_rgba(1, 0, 0, .05, .62)
        return g

    def _page_path(self, c):
        r = 24
        c.new_path()
        c.move_to(PX0, PY0)
        c.line_to(PX1 - r, PY0)
        c.arc(PX1 - r, PY0 + r, r, -math.pi / 2, 0)
        c.arc(PX1 - r, PY1 - r, r, 0, math.pi / 2)
        c.line_to(PX0, PY1)
        c.close_path()

    def _draw_paper(self, c):
        c.save()
        self._page_path(c)
        c.clip()
        c.set_source_surface(self.paper, PX0, PY0)
        c.paint()
        c.restore()

    def _draw_stitches(self, c):
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for y in range(PY0 + 130, PY1 - 100, 236):  # cosido del lomo
            for dx, col, w in ((2, (.02, .05, .12), 6), (0, (.80, .82, .84), 4)):
                c.set_source_rgba(*col, .75)
                c.set_line_width(w)
                c.move_to(PX0 + dx, y)
                c.line_to(PX0 + dx, y + 96)
                c.stroke()

    # ------------------------------------------------------------ bolígrafo
    def _make_pen(self):
        """Bolígrafo a lo largo de +x, con la punta en (20, 60) de la superficie."""
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1080, 120)
        c = cairo.Context(s)
        c.translate(20, 60)

        def body(x0, x1, r0, r1, stops):
            g = cairo.LinearGradient(0, -max(r0, r1), 0, max(r0, r1))
            for o, h in stops:
                g.add_color_stop_rgb(o, *rk.hex_rgb(h))
            c.move_to(x0, -r0)
            c.line_to(x1, -r1)
            c.line_to(x1, r1)
            c.line_to(x0, r0)
            c.close_path()
            c.set_source(g)
            c.fill()
        metal = [(0, "#8d9096"), (.3, "#f4f5f6"), (.55, "#b9bcc2"), (1, "#5d6168")]
        ivory = [(0, "#d9d2c0"), (.22, "#fffdf6"), (.5, "#f3ecdc"), (.8, "#cfc6b1"), (1, "#a1977f")]
        body(0, 16, 2.2, 3.6, metal)
        body(16, 72, 5, 15, metal)
        body(72, 80, 17, 18, [(0, "#6d7077"), (.3, "#d8dade"), (1, "#45484e")])
        body(80, 250, 19, 25, ivory)
        for x in range(112, 226, 15):  # estrías del agarre
            r = 19 + 6 * (x - 80) / 170
            c.set_source_rgba(.45, .41, .32, .28)
            c.set_line_width(2.5)
            c.move_to(x, -r + 2)
            c.line_to(x, r - 2)
            c.stroke()
        body(250, 259, 25.5, 25.5, metal)
        body(259, 960, 25, 25, ivory)
        body(960, 972, 25.5, 25.5, metal)
        body(972, 1010, 24, 20, ivory)
        c.arc(1010, 0, 20, -math.pi / 2, math.pi / 2)
        c.set_source_rgb(*rk.hex_rgb("#d6cdb8"))
        c.fill()
        return s

    def draw_pen(self, c, x, y, lift, ang):
        # sombra: nace en la punta cuando toca el papel y se separa al levantar
        c.save()
        c.translate(x + lift * 16, y + lift * 26)
        c.rotate(ang + 0.10)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(7):
            c.move_to(4 + i * 2, 0)
            c.line_to(70, 0)
            c.set_line_width(4 + i * 3)
            c.set_source_rgba(0, .02, .07, .045)
            c.stroke()
            c.move_to(74 + i * 3, 0)
            c.line_to(1005, 0)
            c.set_line_width(26 + i * 7)
            c.stroke()
        c.restore()
        c.save()
        c.translate(x, y - lift * 10)
        c.rotate(ang)
        c.set_source_surface(self.pen, -20, -60)
        c.paint()
        c.restore()

    def pen_at(self, t):
        """(x, y, altura, escribiendo) de la punta en el instante t."""
        S = self.strokes
        i = bisect.bisect_right([s.t0 for s in S], t) - 1
        if i >= 0 and t <= S[i].t1:
            p = S[i].upto(S[i].dist_at(t))[-1]
            return p[0], p[1], 0.0, True
        out = (1240, 1330)  # fuera de cuadro
        a = (S[i].pts[-1], S[i].t1) if i >= 0 else (out, -1)
        b = (S[i + 1].pts[0], S[i + 1].t0) if i + 1 < len(S) else (out, self.LEN + 9)
        for f0, fd in self.FLIPS:  # durante el paso de hoja el boli se aparta
            if a[1] <= f0 and b[1] >= f0 + fd:
                a, b = (a, (out, a[1] + .55)) if t < f0 + fd - .32 else ((out, f0 + fd - .32), b)
        if i + 1 >= len(S):
            b = (out, a[1] + .75)
            a = (a[0], a[1] + .1)
        if b[1] - a[1] > .5 and a[0] != out and b[0] != out:  # espera sin tapar lo escrito
            rest = (a[0][0] + 95, a[0][1] + 75)
            a, b = (a, (rest, a[1] + .22)) if t < a[1] + .22 else ((rest, a[1] + .22), b)
        # en las esperas se queda junto a lo último escrito y sale justo a tiempo
        d = math.dist(a[0], b[0])
        need = min(b[1] - a[1], .10 + d / 3200)
        u = rk.prog(t, b[1] - need, need)
        u = u * u * (3 - 2 * u)
        x, y = a[0][0] + (b[0][0] - a[0][0]) * u, a[0][1] + (b[0][1] - a[0][1]) * u
        wait = b[1] - a[1]
        lift = min(1.0, .25 + d / 350) * math.sin(math.pi * u) if wait < .3 else \
            min(rk.prog(t, a[1], .12), rk.prog(b[1] - t, 0, .10)) * (.8 + .06 * math.sin(t * 5))
        return x, y, lift, False

    # ------------------------------------------------------------ fotograma
    def _reset(self):
        self._done, self._last = 0, -9.0
        self.ink = {}
        for k, items in self.pre.items():
            self.ink[k] = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
            c = cairo.Context(self.ink[k])
            for pts, w in items:
                trace(c, pts, w)
        self._sheets = {}

    def page_at(self, t):
        for i, (f0, fd) in enumerate(self.FLIPS):
            if t < f0:
                return i, None
            if t < f0 + fd:
                return i, (t - f0) / fd
        return len(self.FLIPS), None

    def frame(self, ctx, t):
        if t < self._last:
            self._reset()
        self._last = t
        while self._done < len(self.strokes) and self.strokes[self._done].t1 <= t:
            s = self.strokes[self._done]
            trace(cairo.Context(self.ink[s.page]), s.pts, s.w)
            self._done += 1
        page, flip = self.page_at(t)
        ctx.set_source_surface(self.base_surf)
        ctx.paint()
        self._draw_paper(ctx)
        ctx.set_source_surface(self.ink[page if flip is None else page + 1])
        ctx.paint()
        if flip is None and self._done < len(self.strokes):
            s = self.strokes[self._done]
            if s.t0 <= t and s.page == page:
                trace(ctx, s.upto(s.dist_at(t)), s.w)
        self._draw_stitches(ctx)
        if flip is not None:
            self._draw_flip(ctx, page, flip)
        x, y, lift, writing = self.pen_at(t)
        ang = math.radians(52) + .05 * math.sin(x / 190) + .035 * math.sin(t * 7.3)
        self.draw_pen(ctx, x, y, lift, ang)

    def _draw_flip(self, c, page, u):
        """Hoja que gira sobre el lomo, curvada, por tiras con perspectiva."""
        if page not in self._sheets:
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
            k = cairo.Context(s)
            self._draw_paper(k)
            k.set_source_surface(self.ink[page])
            k.paint()
            self._sheets[page] = s
        sheet = self._sheets[page]
        e = rk.ease_in_out(u) * .65 + u * .35
        n, pw, cy = 110, PX1 - PX0, (PY0 + PY1) / 2
        dw = pw / n
        # sombra proyectada sobre la hoja que queda al descubierto
        reach = PX0 + pw * max(0, math.cos(math.pi * e * .95)) + 120
        g = cairo.LinearGradient(PX0, 0, reach, 0)
        g.add_color_stop_rgba(0, 0, .01, .05, .42 * (1 - e))
        g.add_color_stop_rgba(.8, 0, .01, .05, .30 * (1 - e))
        g.add_color_stop_rgba(1, 0, .01, .05, 0)
        c.save()
        self._page_path(c)
        c.clip()
        c.set_source(g)
        c.paint()
        c.restore()
        x = z = 0.0
        strips = []
        for i in range(n):
            f = (i + .5) / n
            th = math.pi * rk.clamp(e * 1.3 - .3 * (1 - f))  # el borde libre va por delante
            nx, nz = x + dw * math.cos(th), z + dw * math.sin(th)
            strips.append((i, x, z, nx, nz, th))
            x, z = nx, nz
        D = 3600
        strips.sort(key=lambda q: q[2] + q[4])
        for i, x, z, nx, nz, th in strips:
            p0, p1 = D / (D - z), D / (D - nz)
            X0, X1 = 540 + (PX0 + x - 540) * p0, 540 + (PX0 + nx - 540) * p1
            sy = (p0 + p1) / 2
            if abs(X1 - X0) < .05:
                continue
            c.save()
            front = X1 > X0
            lo, hi = min(X0, X1) - .6, max(X0, X1) + .6
            c.rectangle(lo, cy + (PY0 - cy) * sy, hi - lo, (PY1 - PY0) * sy)
            c.clip()
            c.save()
            c.translate(X0, cy)
            c.scale((X1 - X0) / dw, sy)
            c.translate(-(PX0 + i * dw), -cy)
            c.set_source_surface(sheet if front else self.paper_back, *((0, 0) if front else (PX0, PY0)))
            c.paint()
            c.restore()
            sh = .5 * math.sin(th) ** 1.5 * (1 if front else .6)
            c.set_source_rgba(0, .02, .08, sh * .62)
            c.paint()
            c.restore()
        # la hoja girada va recibiendo la sombra del lomo hasta igualar la posición de reposo
        c.save()
        c.rectangle(0, PY0, PX0, PY1 - PY0)
        c.clip()
        c.set_source(self._gutter())
        c.paint_with_alpha(rk.clamp((e - .55) / .45))
        c.restore()

    # ------------------------------------------------------------ audio propio
    def make_audio(self, path):
        SR, n = rk.SR, int(rk.SR * self.LEN)
        rng = np.random.default_rng(3)
        noise = rng.standard_normal(n)
        # roce de bolígrafo: ruido entre ~1,5 y 5 kHz modulado por la velocidad de la punta
        f = np.fft.rfftfreq(n, 1 / SR)
        band = np.exp(-((np.log(np.maximum(f, 1)) - math.log(2900)) / .5) ** 2)
        noise = np.fft.irfft(np.fft.rfft(noise) * band, n)
        noise /= np.std(noise)
        env = np.zeros(int(self.LEN * 400))
        for s in self.strokes:
            for k in range(max(0, int(s.t0 * 400)), min(len(env), int(s.t1 * 400) + 1)):
                v = (s.dist_at((k + 1) / 400) - s.dist_at(k / 400)) * 400
                env[k] = min(1, (v / 2600) ** .6)
        env = np.convolve(env, np.hanning(9) / np.hanning(9).sum(), "same")
        buf = .035 * noise * np.interp(np.arange(n) / SR * 400, np.arange(len(env)), env)

        def add(at, smp, g):
            i = int(at * SR)
            m = min(n - i, len(smp))
            buf[i:i + m] += g * smp[:m]
        for f0, fd in self.FLIPS:
            add(f0, rk.sfx_whoosh(fd, seed=5), .9)
        for t in self.ticks + [self.ticks[-1] + 1]:
            add(t, rk.sfx_tick(1100), .3)
        add(16.5, rk.sfx_chime(), .22)
        peak = float(np.max(np.abs(buf)))
        buf *= min(1, .5 / peak)
        pcm = np.repeat((buf * 32767).astype(np.int16), 2)
        with wave.open(str(path), "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(pcm.tobytes())


def build(job_path, out_mp4):
    job = json.loads(Path(job_path).read_text("utf-8"))
    reel = NotebookReel(job)
    issues = check_math(job, reel.P)
    if issues:
        raise ValueError("Errores matemáticos en el guion: " + "; ".join(issues))
    with tempfile.TemporaryDirectory() as td:
        wav = Path(td) / "audio.wav"
        reel.make_audio(wav)
        rk.render(reel.frame, reel.P["duration"], out_mp4, wav)
    return reel


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
