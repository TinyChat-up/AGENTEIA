"""Plantilla «original_mission_demo»: reel de rutina de aula para Didáctica Canalla.

Estética editorial friki (IDENTIDAD_VISUAL.md, 15/12/2026): papel crema mate,
cobalto y ultramar, acentos coral, amarillo y azul claro, criatura geométrica
original (Plico), viñetas, recortes y trazos manuscritos de la biblioteca
aportada (assets/blue_ink_assets.zlib.b64) revelados por distancia.

La cámara recorre una tira de papel vertical: cada escena ocupa una «página»
1080×1920 del mundo, con empuje lento dentro de la escena y paneo con alejamiento
entre escenas. Los subtítulos se dibujan en pantalla, en zona segura.

Los subtítulos siguen el guion de locución del encargo (voiceover.script), de
modo que el SRT sirve tanto para el montaje mudo como para una versión con voz.

Uso:  python3 original_mission_demo.py ../../queue/DC-REEL-001.json salida.mp4
"""
from __future__ import annotations

import json
import math
import random
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cairocffi as cairo  # noqa: E402
import numpy as np  # noqa: E402
import reelkit as rk  # noqa: E402
from blue_notebook import Hand  # noqa: E402
from reelkit import H, W, ease_in_out, ease_out_back, ease_out_cubic, prog  # noqa: E402

C = {k: rk.hex_rgb(v) for k, v in {
    "paper": "#F8F6EE", "cobalt": "#2447C6", "ultra": "#193590", "coral": "#FF806D",
    "yellow": "#FFE18A", "sky": "#AFC9FF", "white": "#FFFDF7", "muted": "#5B6690",
}.items()}

SUB_FACE, SUB_SIZE = rk.FONT_BOLD, 56
SUB_BOX_Y = 1350  # caja de subtítulo entre 1350 y ~1545 (zona segura inferior 1560)


def wrap(ctx, face, size, text, max_w):
    """Ajuste equilibrado: mismo número de líneas que el voraz, pero sin viudas."""
    lines = _greedy(ctx, face, size, text, max_w)
    w_ = max_w
    while len(lines) > 1:
        test = _greedy(ctx, face, size, text, w_ - 10)
        if len(test) > len(lines):
            break
        lines, w_ = test, w_ - 10
    return lines


def _greedy(ctx, face, size, text, max_w):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        test = (cur + " " + w_).strip()
        if rk.text_width(ctx, face, size, test) <= max_w or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def path_len(pts):
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def draw_strokes(ctx, strokes, frac, width, rgb, alpha=1.0):
    """Revela una lista de polilíneas en orden, por distancia (frac 0..1)."""
    if frac <= 0:
        return
    total = sum(path_len(s) for s in strokes) or 1
    budget = total * min(1, frac)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_width(width)
    ctx.set_source_rgba(*rgb, alpha)
    for s in strokes:
        if budget <= 0:
            break
        ctx.move_to(*s[0])
        for a, b in zip(s, s[1:]):
            d = math.dist(a, b)
            if d >= budget:
                u = budget / d if d else 1
                ctx.line_to(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
                budget = 0
                break
            ctx.line_to(*b)
            budget -= d
        ctx.stroke()


def torn_rect(ctx, x, y, w, h, seed, jag=7):
    """Recorte de papel con bordes rasgados."""
    R = random.Random(seed)
    pts = []
    n = max(6, int(w / 28))
    for i in range(n + 1):
        pts.append((x + w * i / n, y + R.uniform(-jag, jag) * 0.5))
    m = max(4, int(h / 28))
    for i in range(1, m + 1):
        pts.append((x + w + R.uniform(-jag, jag) * 0.4, y + h * i / m))
    for i in range(n - 1, -1, -1):
        pts.append((x + w * i / n, y + h + R.uniform(-jag, jag) * 0.5))
    for i in range(m - 1, 0, -1):
        pts.append((x + R.uniform(-jag, jag) * 0.4, y + h * i / m))
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def text_at(ctx, text, x, y, face, size, rgb, align="left", alpha=1.0):
    rk.set_font(ctx, face, size)
    w = ctx.text_extents(text)[4]
    if align == "center":
        x -= w / 2
    elif align == "right":
        x -= w
    ctx.move_to(x, y)
    ctx.set_source_rgba(*rgb, alpha)
    ctx.show_text(text)
    ctx.new_path()
    return w


def shadow_card(ctx, x, y, w, h, r, fill, border, bw=6, off=10):
    rk.round_rect(ctx, x + off, y + off, w, h, r)
    ctx.set_source_rgba(*C["ultra"], 0.18)
    ctx.fill()
    rk.round_rect(ctx, x, y, w, h, r)
    ctx.set_source_rgb(*fill)
    ctx.fill_preserve()
    ctx.set_source_rgb(*border)
    ctx.set_line_width(bw)
    ctx.stroke()


# ================================================================ Plico
def draw_plico(ctx, x, y, s, t, look=(0.0, 0.0), mood="happy", arm=None, squash=0.0):
    """Plico: criatura geométrica original (rombo-hexágono cobalto con faceta azul claro).
    (x, y) = centro de la base; s = escala (1 ≈ 200 px de alto)."""
    ctx.save()
    bob = math.sin(t * 4.2) * 6 * s
    ctx.translate(x, y + bob)
    ctx.scale(s * (1 + squash * 0.12), s * (1 - squash * 0.12))
    ink = C["ultra"]
    # sombra
    ctx.save()
    ctx.scale(1, 0.22)
    ctx.arc(0, -bob / s / 0.22 * 0 + 0, 70, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(*ink, 0.15)
    ctx.fill()
    # patas
    ctx.set_line_width(9)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgb(*ink)
    for sx in (-28, 28):
        ctx.move_to(sx, -40)
        ctx.line_to(sx * 1.1, -4)
        ctx.stroke()
        ctx.move_to(sx * 1.1 - 12, -4)
        ctx.line_to(sx * 1.1 + 12, -4)
        ctx.stroke()
    # cuerpo hexagonal
    body = [(0, -205), (70, -165), (80, -80), (40, -38), (-40, -38), (-80, -80), (-70, -165)]
    ctx.move_to(*body[0])
    for p in body[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgb(*C["cobalt"])
    ctx.fill_preserve()
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_width(7)
    ctx.set_source_rgb(*ink)
    ctx.stroke()
    # faceta clara
    ctx.move_to(0, -205)
    ctx.line_to(-70, -165)
    ctx.line_to(-38, -150)
    ctx.close_path()
    ctx.set_source_rgb(*C["sky"])
    ctx.fill()
    # antenas
    for sx in (-1, 1):
        ctx.move_to(sx * 22, -200)
        ctx.curve_to(sx * 30, -235, sx * 50, -245, sx * 58, -252)
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(6)
        ctx.stroke()
        ctx.arc(sx * 60, -254, 10, 0, 2 * math.pi)
        ctx.set_source_rgb(*(C["yellow"] if sx < 0 else C["coral"]))
        ctx.fill_preserve()
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(4)
        ctx.stroke()
    # ojos
    blink = (t % 2.7) < 0.12
    for sx in (-30, 30):
        ctx.arc(sx, -125, 22, 0, 2 * math.pi)
        ctx.set_source_rgb(*C["white"])
        ctx.fill_preserve()
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(4)
        ctx.stroke()
        if blink:
            ctx.move_to(sx - 16, -125)
            ctx.line_to(sx + 16, -125)
            ctx.set_line_width(5)
            ctx.stroke()
        elif mood == "dizzy":
            ctx.set_line_width(4)
            a0 = t * 9
            for k in range(30):
                a = a0 + k * 0.45
                r = 2 + k * 0.55
                (ctx.move_to if k == 0 else ctx.line_to)(sx + r * math.cos(a), -125 + r * math.sin(a))
            ctx.stroke()
        else:
            ctx.arc(sx + look[0] * 8, -125 + look[1] * 8, 9, 0, 2 * math.pi)
            ctx.set_source_rgb(*ink)
            ctx.fill()
            ctx.arc(sx + look[0] * 8 + 3, -128 + look[1] * 8, 3, 0, 2 * math.pi)
            ctx.set_source_rgb(*C["white"])
            ctx.fill()
    # mejillas
    for sx in (-52, 52):
        ctx.arc(sx, -92, 9, 0, 2 * math.pi)
        ctx.set_source_rgba(*C["coral"], 0.85)
        ctx.fill()
    # boca
    ctx.set_source_rgb(*ink)
    ctx.set_line_width(5)
    if mood == "dizzy":
        ctx.move_to(-14, -82)
        for k in range(1, 8):
            ctx.line_to(-14 + 4 * k, -82 + (4 if k % 2 else -1))
        ctx.stroke()
    else:
        ctx.arc(0, -92, 14, 0.15 * math.pi, 0.85 * math.pi)
        ctx.stroke()
    # brazo (ángulo en radianes; 0 = derecha)
    if arm is not None:
        ang, side = arm
        sx = 76 * side
        ex, ey = sx + math.cos(ang) * 70, -100 + math.sin(ang) * 70
        ctx.move_to(sx, -100)
        ctx.line_to(ex, ey)
        ctx.set_line_width(9)
        ctx.stroke()
        ctx.arc(ex, ey, 12, 0, 2 * math.pi)
        ctx.set_source_rgb(*C["yellow"])
        ctx.fill_preserve()
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(4)
        ctx.stroke()
    ctx.restore()


# ================================================================ iconos vectoriales
def draw_pencil(ctx, x, y, ang, L=220, body=None):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    w = L * 0.14
    ink = C["ultra"]
    ctx.rectangle(-L / 2, -w / 2, L * 0.72, w)
    ctx.set_source_rgb(*(body or C["yellow"]))
    ctx.fill_preserve()
    ctx.set_source_rgb(*ink)
    ctx.set_line_width(4)
    ctx.stroke()
    ctx.rectangle(-L / 2 - L * 0.08, -w / 2, L * 0.08, w)
    ctx.set_source_rgb(*C["coral"])
    ctx.fill_preserve()
    ctx.set_source_rgb(*ink)
    ctx.stroke()
    tip0 = -L / 2 + L * 0.72
    ctx.move_to(tip0, -w / 2)
    ctx.line_to(tip0 + L * 0.2, 0)
    ctx.line_to(tip0, w / 2)
    ctx.close_path()
    ctx.set_source_rgb(*C["paper"])
    ctx.fill_preserve()
    ctx.set_source_rgb(*ink)
    ctx.stroke()
    ctx.move_to(tip0 + L * 0.13, -w * 0.17)
    ctx.line_to(tip0 + L * 0.2, 0)
    ctx.line_to(tip0 + L * 0.13, w * 0.17)
    ctx.close_path()
    ctx.fill()
    ctx.restore()


def draw_notebook(ctx, x, y, ang, w=170, h=220, fill=None):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    rk.round_rect(ctx, -w / 2, -h / 2, w, h, 10)
    ctx.set_source_rgb(*(fill or C["sky"]))
    ctx.fill_preserve()
    ctx.set_source_rgb(*C["ultra"])
    ctx.set_line_width(5)
    ctx.stroke()
    for k in range(6):
        yy = -h / 2 + 22 + k * (h - 44) / 5
        ctx.arc(-w / 2, yy, 8, 0, 2 * math.pi)
        ctx.stroke()
    rk.round_rect(ctx, -w * 0.25, -h * 0.3, w * 0.6, h * 0.18, 4)
    ctx.set_source_rgb(*C["white"])
    ctx.fill_preserve()
    ctx.set_source_rgb(*C["ultra"])
    ctx.set_line_width(3)
    ctx.stroke()
    ctx.restore()


def draw_box(ctx, x, y, w, h, lid):
    """Bandeja/caja abierta; lid 0 abierta, 1 cerrada (tapa abatible)."""
    ink = C["ultra"]
    # interior
    ctx.rectangle(x, y, w, h)
    ctx.set_source_rgb(*C["sky"])
    ctx.fill_preserve()
    ctx.set_source_rgb(*ink)
    ctx.set_line_width(6)
    ctx.stroke()
    # frontal
    ctx.rectangle(x, y + h * 0.35, w, h * 0.65)
    ctx.set_source_rgb(*C["cobalt"])
    ctx.fill_preserve()
    ctx.set_source_rgb(*ink)
    ctx.stroke()
    rk.round_rect(ctx, x + w / 2 - 50, y + h * 0.55, 100, 34, 8)
    ctx.set_source_rgb(*C["yellow"])
    ctx.fill_preserve()
    ctx.set_source_rgb(*ink)
    ctx.set_line_width(4)
    ctx.stroke()
    # tapa: gira sobre el borde superior trasero
    ang = (1 - lid) * -1.9
    ctx.save()
    ctx.translate(x, y)
    hh = h * 0.5 * math.cos(ang) if lid < 1 else 0
    ctx.move_to(0, 0)
    ctx.line_to(w, 0)
    ctx.line_to(w, -h * 0.5 * math.sin(-ang) + (h * 0.35 * lid))
    ctx.line_to(0, -h * 0.5 * math.sin(-ang) + (h * 0.35 * lid))
    ctx.close_path()
    ctx.set_source_rgb(*C["coral"])
    ctx.fill_preserve()
    ctx.set_source_rgb(*ink)
    ctx.set_line_width(6)
    ctx.stroke()
    del hh
    ctx.restore()


def draw_open_book(ctx, cx, cy, w, h, openness):
    """Libro que se abre: openness 0 cerrado, 1 abierto."""
    ink = C["ultra"]
    half = w / 2
    lw = half * (0.15 + 0.85 * openness)
    # páginas
    for side in (-1, 1):
        if side == -1 and openness < 0.02:
            continue
        x0 = cx if side == 1 else cx - lw
        ww = half if side == 1 else lw
        ctx.move_to(x0, cy - h / 2)
        ctx.curve_to(x0 + ww * 0.3, cy - h / 2 - 18, x0 + ww * 0.7, cy - h / 2 - 18, x0 + ww, cy - h / 2)
        ctx.line_to(x0 + ww, cy + h / 2)
        ctx.curve_to(x0 + ww * 0.7, cy + h / 2 - 14, x0 + ww * 0.3, cy + h / 2 - 14, x0, cy + h / 2)
        ctx.close_path()
        ctx.set_source_rgb(*C["white"])
        ctx.fill_preserve()
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(5)
        ctx.stroke()
        # líneas de texto
        ctx.set_line_width(4)
        ctx.set_source_rgba(*C["cobalt"], 0.55)
        for k in range(5):
            yy = cy - h / 2 + 40 + k * (h - 70) / 5
            ctx.move_to(x0 + ww * 0.15, yy)
            ctx.line_to(x0 + ww * 0.85, yy)
            ctx.stroke()
    # tapa que gira
    if openness < 1:
        cw = half * (1 - openness) * (1 if openness < 0.5 else -1)
        ctx.rectangle(cx - (half if openness >= 0.5 else 0) * 0 + min(0, cw) * 0, cy - h / 2 - 6, 0, 0)
        x0, x1 = cx, cx + half * math.cos(math.pi * openness)
        ctx.move_to(x0, cy - h / 2 - 6)
        ctx.line_to(x1, cy - h / 2 - 6)
        ctx.line_to(x1, cy + h / 2 + 6)
        ctx.line_to(x0, cy + h / 2 + 6)
        ctx.close_path()
        ctx.set_source_rgb(*C["coral"])
        ctx.fill_preserve()
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(5)
        ctx.stroke()


def draw_eye(ctx, cx, cy, r, look, blink):
    ink = C["ultra"]
    o = 1 - blink
    ctx.save()
    ctx.move_to(cx - r * 1.6, cy)
    ctx.curve_to(cx - r * 0.8, cy - r * 1.1 * o, cx + r * 0.8, cy - r * 1.1 * o, cx + r * 1.6, cy)
    ctx.curve_to(cx + r * 0.8, cy + r * 1.1 * o, cx - r * 0.8, cy + r * 1.1 * o, cx - r * 1.6, cy)
    ctx.close_path()
    ctx.set_source_rgb(*C["white"])
    ctx.fill_preserve()
    ctx.clip_preserve()
    ctx.new_path()
    ctx.arc(cx + look * r * 0.45, cy, r * 0.62, 0, 2 * math.pi)
    ctx.set_source_rgb(*C["cobalt"])
    ctx.fill()
    ctx.arc(cx + look * r * 0.45, cy, r * 0.3, 0, 2 * math.pi)
    ctx.set_source_rgb(*ink)
    ctx.fill()
    ctx.arc(cx + look * r * 0.45 + r * 0.15, cy - r * 0.15, r * 0.1, 0, 2 * math.pi)
    ctx.set_source_rgb(*C["white"])
    ctx.fill()
    ctx.restore()
    ctx.move_to(cx - r * 1.6, cy)
    ctx.curve_to(cx - r * 0.8, cy - r * 1.1 * o, cx + r * 0.8, cy - r * 1.1 * o, cx + r * 1.6, cy)
    ctx.curve_to(cx + r * 0.8, cy + r * 1.1 * o, cx - r * 0.8, cy + r * 1.1 * o, cx - r * 1.6, cy)
    ctx.close_path()
    ctx.set_source_rgb(*ink)
    ctx.set_line_width(7)
    ctx.stroke()


def draw_signal(ctx, cx, cy, s, raise_):
    """Señal del docente: cartel redondo con estrella sostenido en alto (sin persona)."""
    ink = C["ultra"]
    yy = cy + (1 - raise_) * 120
    ctx.move_to(cx, yy + 70 * s)
    ctx.line_to(cx, yy + 230 * s)
    ctx.set_line_width(14 * s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgb(*ink)
    ctx.stroke()
    ctx.arc(cx, yy, 95 * s, 0, 2 * math.pi)
    ctx.set_source_rgb(*C["yellow"])
    ctx.fill_preserve()
    ctx.set_source_rgb(*ink)
    ctx.set_line_width(7)
    ctx.stroke()
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = (55 if k % 2 == 0 else 23) * s
        pts.append((cx + r * math.cos(a), yy + r * math.sin(a)))
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgb(*C["coral"])
    ctx.fill_preserve()
    ctx.set_source_rgb(*ink)
    ctx.set_line_width(5)
    ctx.stroke()


# ================================================================ reel
STEPS = [
    {"n": "1", "word": "GUARDA", "accent": "coral"},
    {"n": "2", "word": "PREPARA", "accent": "yellow"},
    {"n": "3", "word": "MIRA", "accent": "sky"},
]


class MissionReel:
    def __init__(self, job, voice=None):
        self.job = job
        dur = float(job.get("duration_seconds", 23))
        starts = []
        for sc in job["scenes"]:
            a, b = sc["seconds"].split("-")
            starts.append((float(a), float(b)))
        self.bounds = starts
        self.S = [a for a, _ in starts]
        self.P = {"duration": dur, "scenes": [{"start": a, "end": b} for a, b in starts]}
        self.subs = [
            (0.0, 2.95, "¿Repites tres veces «guardad y sacad el libro»?"),
            (3.05, 6.95, "Prueba una instrucción cada vez."),
            (7.05, 10.95, "Guarda lo que has utilizado."),
            (11.05, 14.95, "Prepara lo que necesitas."),
            (15.05, 18.95, "Mira la señal del docente cuando estés preparado."),
            (19.05, 20.95, "Tú decides cuándo avanzar."),
            (21.05, dur - 0.05, "Descubre Misión: cambio de clase, de Didáctica Canalla."),
        ]
        self.hand = Hand()
        self.show_subs = True
        self._prepare()
        self.sub_words = None
        self.voice = None
        self.end_title_t = 1.6
        if voice:
            self._apply_voice(voice)
        self.review_times = self._review_times()
        self.extra_checks = {}
        self.meta = {}

    # ------------------------------------------------------------ voz
    def _apply_voice(self, voice, tempo=1.05, lead=0.05, tail=0.4, pre=0.15):
        """Recoloca la locución por frases y ajusta escenas y subtítulos a su ritmo.
        voice = {"audio": ruta, "words": [[texto, inicio, fin], ...]} con tiempos de la toma original."""
        words = voice["words"]
        phrases, cur = [], []
        for w_ in words:
            cur.append(w_)
            if w_[0].rstrip("»").endswith((".", "?", "!")):
                phrases.append(cur)
                cur = []
        if cur:
            phrases.append(cur)
        if len(phrases) != len(self.subs):
            raise ValueError(f"La locución tiene {len(phrases)} frases y el guion {len(self.subs)}")
        for ph, (_, _, text) in zip(phrases, self.subs):
            if [w_[0] for w_ in ph] != text.split():
                raise ValueError(f"La locución no coincide con el guion: {' '.join(w_[0] for w_ in ph)!r}")
        dur = self.P["duration"]
        lens = [(ph[-1][2] - ph[0][1]) / tempo for ph in phrases]
        gap = (dur - lead - tail - sum(lens)) / (len(phrases) - 1)
        if gap < 0.2:
            raise ValueError("La locución no cabe en la duración del encargo")
        # frase -> escena que abre (las dos últimas frases comparten el cierre)
        opens = {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5}
        t, starts, segs, subs, sw = lead, [0.0] * 6, [], [], []
        for i, ph in enumerate(phrases):
            if i in opens and i:
                starts[opens[i]] = round(t - pre, 3)
            a0 = ph[0][1]
            segs.append((max(0.0, a0 - 0.03), ph[-1][2] + 0.08, t - 0.03 / tempo))
            ws = [(w_[0], t + (w_[1] - a0) / tempo, t + (w_[2] - a0) / tempo) for w_ in ph]
            end = t + lens[i]
            subs.append((t - 0.08 if i else 0.0, end + min(0.35, gap - 0.05), self.subs[i][2]))
            sw.append(ws)
            if i == 6:
                self.end_title_t = t - starts[5] - 0.1
            t = end + gap
        self.S = starts
        self.bounds = [(a, b) for a, b in zip(starts, starts[1:] + [dur])]
        self.P["scenes"] = [{"start": a, "end": b} for a, b in self.bounds]
        self.subs, self.sub_words = subs, sw
        self.voice = {"audio": voice["audio"], "segments": segs, "tempo": tempo}

    def _review_times(self):
        out = [0.0, 0.5, 1.4]
        for a, b in self.bounds:
            out += [round(a + (b - a) * 0.35, 2), round(a + (b - a) * 0.85, 2)]
        out.append(round(self.P["duration"] - 0.2, 2))
        return sorted(set(x for x in out if 0 <= x < self.P["duration"]))[:16]

    def step_scale(self, i):
        a, b = self.bounds[i]
        return 4.0 / (b - a)

    # ------------------------------------------------------------ preparación
    def _prepare(self):
        hd = self.hand
        # papel: textura mate tenue, una vez
        rng = np.random.default_rng(7)
        base = np.array(C["paper"]) * 255
        small = rng.normal(0, 1, (H // 4, W // 4))
        noise = np.kron(small, np.ones((4, 4)))[:H, :W] * 2.2 + rng.normal(0, 1.6, (H, W))
        fib = rng.normal(0, 1, (H, W // 8)).repeat(8, 1)[:, :W] * 0.8
        img = np.clip(base[None, None, :] + (noise + fib)[:, :, None], 0, 255).astype(np.uint8)
        bgra = np.dstack([img[:, :, 2], img[:, :, 1], img[:, :, 0], np.full((H, W), 255, np.uint8)])
        self._paper_buf = bytearray(np.ascontiguousarray(bgra).tobytes())
        self.paper = cairo.ImageSurface.create_for_data(self._paper_buf, cairo.FORMAT_ARGB32, W, H, W * 4)
        self.paper_pat = cairo.SurfacePattern(self.paper)
        self.paper_pat.set_extend(cairo.EXTEND_REPEAT)
        # trazos manuscritos (biblioteca del propietario)
        self.ink_x = [hd.asset("multiply", 0, 0, 40) for _ in range(3)]
        self.ink_digits = [hd.asset(f"countdown_{d}", 0, 0, 58) for d in (1, 2, 3)]
        self.ink_check = hd.asset("check", 0, 0, 150)
        self.ink_arrow_c = hd.asset("arrow_curved", 0, 0, 140)
        self.ink_arrow_s = hd.asset("arrow_straight", 0, 0, 90)
        # reloj opcional: aro trazado a mano (propio)
        R = random.Random(5)
        self.clock_ring = [[(255 + (105 + R.uniform(-2, 2)) * math.cos(a / 40 * 2 * math.pi - 1.5),
                             430 + (105 + R.uniform(-2, 2)) * math.sin(a / 40 * 2 * math.pi - 1.5)) for a in range(43)]]
        # subrayado propio, ondulado
        R = random.Random(3)
        self.underline = [[(x, 8 * math.sin(x / 55) + R.uniform(-1.5, 1.5)) for x in range(0, 560, 12)]]
        # objetos del caos inicial
        R = random.Random(11)
        self.chaos = []
        for k in range(9):
            self.chaos.append({
                "kind": "pencil" if k % 3 else "notebook",
                "x": R.uniform(120, 960), "y": R.uniform(300, 1250),
                "a": R.uniform(0, 6.28), "va": R.uniform(-2.2, 2.2),
                "dx": R.uniform(-30, 30), "dy": R.uniform(-30, 30),
                "col": [C["yellow"], C["coral"], C["sky"]][k % 3], "t0": -0.3 + 0.04 * k,
            })

    def clock_hands(self, tl):
        a = -math.pi / 2 + tl * 1.2
        b = -math.pi / 2 + 2.1 + tl * 0.1
        ticks = [[(255 + 80 * math.cos(q), 430 + 80 * math.sin(q)), (255 + 94 * math.cos(q), 430 + 94 * math.sin(q))]
                 for q in (-math.pi / 2, 0, math.pi / 2, math.pi)]
        return ticks + [[(255, 430), (255 + 72 * math.cos(a), 430 + 72 * math.sin(a))],
                        [(255, 430), (255 + 46 * math.cos(b), 430 + 46 * math.sin(b))]]

    def place(self, strokes, x, y, k=1.0, rot=0.0):
        cs, sn = math.cos(rot), math.sin(rot)
        return [[(x + (p[0] * cs - p[1] * sn) * k, y + (p[0] * sn + p[1] * cs) * k) for p in s] for s in strokes]

    # ------------------------------------------------------------ cámara
    def cam(self, t):
        pos = 0.0
        trans = 0.0
        for b in self.S[1:]:
            u = prog(t, b - 0.32, 0.64)
            pos += ease_in_out(u)
            trans = max(trans, math.sin(math.pi * u))
        i0 = int(math.floor(pos))
        fr = pos - i0

        def push(i):
            if i >= len(self.bounds):
                return 1.0
            a, b = self.bounds[i]
            return 1.0 + 0.04 * ease_in_out(prog(t, a, b - a))

        z = push(i0) * (1 - fr) + push(min(i0 + 1, len(self.bounds) - 1)) * fr
        z *= 1 - 0.1 * trans
        rot = 0.012 * math.sin(math.pi * fr) * (1 if i0 % 2 else -1)
        return pos, z, rot

    # ------------------------------------------------------------ fotograma
    def frame(self, ctx, t):
        pos, z, rot = self.cam(t)
        ctx.save()
        ctx.translate(W / 2, H / 2)
        ctx.rotate(rot)
        ctx.scale(z, z)
        ctx.translate(-W / 2, -(pos * H + H / 2))
        # papel en coordenadas del mundo
        ctx.set_source(self.paper_pat)
        ctx.paint()
        scenes = [self.s_hook, self.s_board, self.s_step, self.s_step, self.s_step, self.s_end]
        for i, fn in enumerate(scenes):
            if abs(pos - i) < 1.0:
                ctx.save()
                ctx.translate(0, i * H)
                tl = t - self.S[i]
                fn(ctx, tl, i) if fn == self.s_step else fn(ctx, tl)
                ctx.restore()
        # flecha discontinua que une las páginas durante el paneo
        ctx.restore()
        if self.show_subs:
            self.subtitle(ctx, t)

    # ------------------------------------------------------------ subtítulos
    def subtitle(self, ctx, t):
        for n, (a, b, text) in enumerate(self.subs):
            if a <= t < b:
                ap = 1.0 if a <= 0 else ease_out_cubic(prog(t, a, 0.18))
                lines = wrap(ctx, SUB_FACE, SUB_SIZE, text, 820)
                lh = SUB_SIZE * 1.22
                bh = lh * len(lines) + 44
                bw = max(rk.text_width(ctx, SUB_FACE, SUB_SIZE, ln) for ln in lines) + 64
                y0 = SUB_BOX_Y + (1 - ap) * 16
                x0 = (W - bw) / 2
                rk.round_rect(ctx, x0, y0, bw, bh, 22)
                ctx.set_source_rgba(*C["ultra"], 0.95 * ap)
                ctx.fill()
                ws = self.sub_words[n] if self.sub_words else None
                wi = 0
                space = rk.text_width(ctx, SUB_FACE, SUB_SIZE, " ")
                for k, ln in enumerate(lines):
                    base = y0 + 22 + lh * k + SUB_SIZE * 0.92
                    if not ws:
                        text_at(ctx, ln, W / 2, base, SUB_FACE, SUB_SIZE, C["white"], "center", ap)
                        continue
                    x = W / 2 - rk.text_width(ctx, SUB_FACE, SUB_SIZE, ln) / 2
                    for tok in ln.split():
                        _, w0, w1 = ws[wi]
                        nxt = ws[wi + 1][1] if wi + 1 < len(ws) else w1 + 0.3
                        col = C["yellow"] if w0 <= t < max(w1, nxt) else C["white"]
                        x += text_at(ctx, tok, x, base, SUB_FACE, SUB_SIZE, col, alpha=ap) + space
                        wi += 1
                return

    # ------------------------------------------------------------ escena 0: gancho
    def s_hook(self, ctx, tl):
        # caos de material escolar detrás
        for o in self.chaos:
            ap = ease_out_cubic(prog(tl, o["t0"], 0.3))
            if ap <= 0:
                continue
            x = o["x"] + o["dx"] * tl
            y = o["y"] + o["dy"] * tl + math.sin(tl * 3 + o["a"]) * 10
            a = o["a"] + o["va"] * tl
            ctx.save()
            ctx.push_group()
            if o["kind"] == "pencil":
                draw_pencil(ctx, x, y, a, 200, o["col"])
            else:
                draw_notebook(ctx, x, y, a * 0.3, 140, 180, o["col"])
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(0.55 * ap)
            ctx.restore()
        # tres bocadillos que se apilan (0.0 / 0.55 / 1.1 s)
        for k in range(3):
            t0 = [-0.3, 0.55, 1.1][k]
            p = prog(tl, t0, 0.38)
            if p <= 0:
                continue
            s = 0.6 + 0.4 * ease_out_back(p)
            y = 360 + k * 250
            rot = [-0.045, 0.03, -0.02][k]
            ctx.save()
            ctx.translate(520, y + 90)
            ctx.rotate(rot)
            ctx.scale(s, s)
            ctx.translate(-520, -(y + 90))
            x0, w, h = 110, 800, 170
            rk.round_rect(ctx, x0 + 10, y + 10, w, h, 46)
            ctx.set_source_rgba(*C["ultra"], 0.2)
            ctx.fill()
            rk.round_rect(ctx, x0, y, w, h, 46)
            ctx.move_to(x0 + 120, y + h - 2)
            ctx.line_to(x0 + 80, y + h + 55)
            ctx.line_to(x0 + 190, y + h - 2)
            ctx.set_source_rgb(*C["white"])
            ctx.fill_preserve()
            ctx.set_source_rgb(*C["cobalt"])
            ctx.set_line_width(7)
            ctx.stroke()
            text_at(ctx, "«¡Guardad y sacad", x0 + 50, y + 74, rk.FONT_XBOLD, 54, C["ultra"])
            text_at(ctx, "el libro!»", x0 + 50, y + 138, rk.FONT_XBOLD, 54, C["ultra"])
            # pegatina contador ×1 ×2 ×3 manuscrita
            px, py = x0 + w - 120, y + h / 2
            ctx.arc(px, py, 72, 0, 2 * math.pi)
            ctx.set_source_rgb(*[C["yellow"], C["sky"], C["coral"]][k])
            ctx.fill_preserve()
            ctx.set_source_rgb(*C["ultra"])
            ctx.set_line_width(5)
            ctx.stroke()
            wp = prog(tl, t0 + 0.15, 0.4)
            draw_strokes(ctx, self.place(self.ink_x[k], px - 52, py - 18), wp * 2, 7, C["ultra"])
            draw_strokes(ctx, self.place(self.ink_digits[k], px - 2, py - 30), wp * 2 - 1, 7, C["ultra"])
            ctx.restore()
        # Plico mareado
        ap = ease_out_back(prog(tl, 0.9, 0.5))
        if ap > 0:
            sway = math.sin(tl * 5) * 0.08
            ctx.save()
            ctx.translate(270, 1290)
            ctx.rotate(sway)
            draw_plico(ctx, 0, 0, 0.95 * ap, tl, mood="dizzy")
            ctx.restore()
            # garabato de mareo manuscrito
            draw_strokes(ctx, self.place(self.ink_arrow_c, 380, 1020, 0.9, 0.4), prog(tl, 1.4, 0.6), 7, C["coral"])

    # ------------------------------------------------------------ escena 1: tablero de misión
    def s_board(self, ctx, tl):
        # título en recorte
        p = ease_out_cubic(prog(tl, -0.2, 0.45))
        ctx.save()
        ctx.translate(0, (1 - p) * -60)
        torn_rect(ctx, 80, 250, 640, 112, 21)
        ctx.set_source_rgba(*C["cobalt"], p)
        ctx.fill()
        text_at(ctx, "Una instrucción", 110, 330, rk.FONT_BLACK, 74, C["white"], alpha=p)
        text_at(ctx, "cada vez.", 96, 455, rk.FONT_BLACK, 92, C["ultra"], alpha=p)
        draw_strokes(ctx, self.place(self.underline, 100, 485, 0.8), prog(tl, 0.3, 0.6), 8, C["coral"])
        ctx.restore()
        # Plico señala desde la derecha
        ap = ease_out_back(prog(tl, 0.2, 0.5))
        if ap > 0:
            draw_plico(ctx, 870, 500, 0.85 * ap, tl, look=(-0.6, 0.6), arm=(2.4, -1))
        # tres tarjetas
        text_at(ctx, "Ilustración de uso", 920, 585, rk.FONT_SEMI, 30, C["muted"], "right",
                alpha=ease_out_cubic(prog(tl, 0.6, 0.4)))
        for k, st in enumerate(STEPS):
            t0 = 0.35 + 0.35 * k
            p = prog(tl, t0, 0.5)
            if p <= 0:
                continue
            y = 610 + k * 240
            dx = (1 - ease_out_back(p)) * 700
            ctx.save()
            ctx.translate(dx, 0)
            ctx.translate(505, y + 105)
            ctx.rotate([-0.012, 0.01, -0.008][k])
            ctx.translate(-505, -(y + 105))
            shadow_card(ctx, 90, y, 830, 210, 28, C["white"], C["cobalt"])
            ctx.arc(190, y + 105, 66, 0, 2 * math.pi)
            ctx.set_source_rgb(*C[st["accent"]])
            ctx.fill_preserve()
            ctx.set_source_rgb(*C["ultra"])
            ctx.set_line_width(6)
            ctx.stroke()
            text_at(ctx, st["n"], 190, y + 138, rk.FONT_BLACK, 92, C["ultra"], "center")
            text_at(ctx, st["word"], 290, y + 140, rk.FONT_BLACK, 104, C["cobalt"])
            ctx.restore()

    # ------------------------------------------------------------ escenas 2-4: pasos
    def s_step(self, ctx, tl, i):
        k = i - 2
        st = STEPS[k]
        # cabecera: número y palabra
        p = ease_out_back(prog(tl, -0.15, 0.45))
        ctx.save()
        ctx.translate(200, 360)
        ctx.scale(max(0.01, p), max(0.01, p))
        ctx.arc(0, 0, 100, 0, 2 * math.pi)
        ctx.set_source_rgb(*C[st["accent"]])
        ctx.fill_preserve()
        ctx.set_source_rgb(*C["ultra"])
        ctx.set_line_width(8)
        ctx.stroke()
        text_at(ctx, st["n"], 0, 50, rk.FONT_BLACK, 140, C["ultra"], "center")
        ctx.restore()
        pw = ease_out_cubic(prog(tl, 0.0, 0.4))
        size = rk.fit_size(ctx, rk.FONT_BLACK, st["word"], 600, 150)
        text_at(ctx, st["word"], 330 - (1 - pw) * 40, 410, rk.FONT_BLACK, size, C["cobalt"], alpha=pw)
        # progreso 1 de 3
        for j in range(3):
            ctx.arc(345 + j * 46, 470, 13, 0, 2 * math.pi)
            ctx.set_source_rgb(*(C["cobalt"] if j <= k else C["sky"]))
            ctx.fill()
        text_at(ctx, f"PASO {st['n']} DE 3", 490, 482, rk.FONT_BOLD, 34, C["muted"])
        # viñeta
        vp = ease_out_cubic(prog(tl, 0.15, 0.45))
        if vp <= 0:
            return
        x0, y0, w, h = 110, 560, 820, 640
        ctx.save()
        ctx.translate(520, 880)
        ctx.rotate([-0.012, 0.012, -0.01][k])
        ctx.scale(0.9 + 0.1 * vp, 0.9 + 0.1 * vp)
        ctx.translate(-520, -880)
        ctx.rectangle(x0 + 14, y0 + 14, w, h)
        ctx.set_source_rgba(*C["ultra"], 0.2 * vp)
        ctx.fill()
        ctx.rectangle(x0, y0, w, h)
        ctx.set_source_rgba(*C["white"], vp)
        ctx.fill_preserve()
        ctx.set_source_rgba(*C["cobalt"], vp)
        ctx.set_line_width(9)
        ctx.stroke()
        # cinta adhesiva y etiqueta de ilustración
        ctx.save()
        ctx.translate(x0 + w - 150, y0 - 6)
        ctx.rotate(0.08)
        torn_rect(ctx, -90, -24, 180, 48, 40 + k, 5)
        ctx.set_source_rgba(*C["yellow"], 0.9 * vp)
        ctx.fill()
        ctx.restore()
        text_at(ctx, "Ilustración de uso", x0 + 26, y0 + 46, rk.FONT_SEMI, 28, C["muted"], alpha=vp)
        ctx.rectangle(x0 + 5, y0 + 5, w - 10, h - 10)
        ctx.clip()
        ts = tl * self.step_scale(i)
        getattr(self, f"panel_{k}")(ctx, ts, x0, y0, w, h)
        ctx.restore()
        # visto bueno manuscrito (fuera del recorte, sobre el borde)
        cp = prog(ts, 2.7, 0.55)
        draw_strokes(ctx, self.place(self.ink_check, 700, 1040, 1.0), cp, 12, C["coral"])

    def panel_0(self, ctx, tl, x0, y0, w, h):
        """GUARDA: lápiz y cuaderno entran en la caja, la tapa se cierra."""
        bx, by, bw, bh = x0 + 250, y0 + 330, 420, 250
        lid = ease_in_out(prog(tl, 2.0, 0.5))
        # objetos que caen dentro
        for j, (sx, sy, ex, ey, a0, a1, kind) in enumerate([
            (x0 + 180, y0 + 150, bx + 140, by + 60, -0.6, 0.15, "pencil"),
            (x0 + 650, y0 + 140, bx + 290, by + 50, 0.5, -0.1, "notebook"),
        ]):
            p = ease_in_out(prog(tl, 0.6 + 0.45 * j, 0.7))
            x, y = sx + (ex - sx) * p, sy + (ey - sy) * p - math.sin(math.pi * p) * 80
            a = a0 + (a1 - a0) * p
            ctx.save()
            if p >= 1:
                ctx.rectangle(bx - 20, y0, bw + 40, by + bh * 0.35 - y0)
                ctx.clip()
            if kind == "pencil":
                draw_pencil(ctx, x, y, a, 230)
            else:
                draw_notebook(ctx, x, y, a, 150, 190)
            ctx.restore()
        draw_box(ctx, bx, by, bw, bh, lid)
        draw_plico(ctx, x0 + 120, y0 + h - 20, 0.7, tl, look=(0.7, -0.2), arm=(-0.6, 1))

    def panel_1(self, ctx, tl, x0, y0, w, h):
        """PREPARA: el libro se abre y aparecen cuaderno y lápiz listos."""
        op = ease_in_out(prog(tl, 0.7, 0.9))
        draw_open_book(ctx, x0 + w / 2 + 40, y0 + 270, 460, 250, op)
        p = ease_out_back(prog(tl, 1.4, 0.5))
        if p > 0.05:
            draw_notebook(ctx, x0 + 330, y0 + 500, -0.05, 170 * p, 150 * p, C["sky"])
            draw_pencil(ctx, x0 + 600, y0 + 520, -0.25, 230 * p)
        draw_strokes(ctx, self.place(self.ink_arrow_s, x0 + 430, y0 + 430, 1.0, 0.9), prog(tl, 1.9, 0.4), 7,
                     C["cobalt"])
        draw_plico(ctx, x0 + 120, y0 + h - 20, 0.7, tl, look=(0.6, -0.5), arm=(-1.0, 1))

    def panel_2(self, ctx, tl, x0, y0, w, h):
        """MIRA: un ojo mira la señal del docente cuando todo está listo."""
        blink = 1.0 if 1.6 < tl < 1.72 else 0.0
        look = -0.2 + 0.9 * ease_in_out(prog(tl, 0.9, 0.5))
        draw_eye(ctx, x0 + 260, y0 + 260, 95, look, blink)
        draw_signal(ctx, x0 + 610, y0 + 230, 1.0, ease_out_back(prog(tl, 0.5, 0.6)))
        draw_strokes(ctx, self.place(self.ink_arrow_c, x0 + 400, y0 + 330, 0.8, 0.75), prog(tl, 1.3, 0.5), 7,
                     C["coral"])
        draw_plico(ctx, x0 + 120, y0 + h - 20, 0.7, tl, look=(0.9, -0.6))

    # ------------------------------------------------------------ escena 5: cierre
    def s_end(self, ctx, tl):
        # reloj opcional + avanzar
        p = ease_out_cubic(prog(tl, -0.2, 0.4))
        cp = prog(tl, 0.0, 0.8)
        draw_strokes(ctx, self.clock_ring, cp * 1.4, 9, C["cobalt"])
        draw_strokes(ctx, self.clock_hands(tl), cp * 3 - 1.8, 9, C["coral"])
        torn_rect(ctx, 400, 330, 470, 70, 77, 5)
        ctx.set_source_rgba(*C["sky"], p)
        ctx.fill()
        text_at(ctx, "Reloj opcional", 425, 383, rk.FONT_XBOLD, 50, C["ultra"], alpha=p)
        q = ease_out_cubic(prog(tl, 0.3, 0.4))
        text_at(ctx, "Avanza cuando", 425, 470, rk.FONT_BOLD, 46, C["ultra"], alpha=q)
        text_at(ctx, "el grupo esté listo.", 425, 528, rk.FONT_BOLD, 46, C["ultra"], alpha=q)
        # título de cierre
        tp = prog(tl, self.end_title_t, 0.55)
        if tp > 0:
            s = 0.85 + 0.15 * ease_out_back(tp)
            ctx.save()
            ctx.translate(540, 820)
            ctx.scale(s, s)
            ctx.rotate(-0.02)
            ctx.translate(-540, -820)
            torn_rect(ctx, 90, 640, 900, 360, 99, 10)
            ctx.set_source_rgba(*C["cobalt"], min(1, tp * 2))
            ctx.fill()
            text_at(ctx, "MISIÓN:", 140, 750, rk.FONT_BLACK, 86, C["yellow"], alpha=min(1, tp * 2))
            text_at(ctx, "cambio", 140, 865, rk.FONT_BLACK, 112, C["white"], alpha=min(1, tp * 2))
            text_at(ctx, "de clase", 140, 970, rk.FONT_BLACK, 112, C["white"], alpha=min(1, tp * 2))
            ctx.restore()
        bp = ease_out_cubic(prog(tl, self.end_title_t + 0.5, 0.45))
        if bp > 0:
            torn_rect(ctx, 140, 1050, 520, 86, 55, 6)
            ctx.set_source_rgba(*C["coral"], bp)
            ctx.fill()
            text_at(ctx, "Didáctica Canalla", 165, 1110, rk.FONT_BLACK, 52, C["ultra"], alpha=bp)
            text_at(ctx, "1.º–2.º de Primaria", 140, 1200, rk.FONT_SEMI, 36, C["muted"], alpha=bp)
        # Plico celebra
        ap = ease_out_back(prog(tl, 0.4, 0.5))
        if ap > 0:
            hop = abs(math.sin(tl * 5)) * 20 if tl > self.end_title_t + 0.6 else 0
            draw_plico(ctx, 830, 1250 - hop, 0.8 * ap, tl, look=(-0.6, -0.4), arm=(-2.4, -1))

    # ------------------------------------------------------------ audio (sin voz)
    def make_audio(self, path):
        ev = []

        def add(at, smp, g):
            ev.append((at, smp * g))

        for k in range(3):
            add(0.02 + 0.55 * k, rk.sfx_pop(420 + 80 * k), 0.8)
        for b in self.S[1:]:
            add(b - 0.3, rk.sfx_whoosh(0.5, seed=int(b)), 0.5)
        for k in range(3):
            add(self.S[1] + 0.35 + 0.35 * k, rk.sfx_pop(600 + 60 * k), 0.6)
        for i in (2, 3, 4):
            add(self.S[i] + 2.75 / self.step_scale(i), rk.sfx_chime((659.25, 987.77)), 0.5)
        add(self.S[5] + self.end_title_t, rk.sfx_chime((523.25, 659.25, 783.99)), 0.6)
        if not self.voice:
            rk.mix_to_wav(ev, self.P["duration"], path)
            return
        # locución: frases recolocadas, efectos por debajo (≈ -14 dB respecto a la voz)
        import subprocess
        import wave
        sr, n = rk.SR, int(rk.SR * self.P["duration"])
        tempo = self.voice["tempo"]
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(self.voice["audio"]), "-af", f"atempo={tempo}",
                              "-ar", str(sr), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout
        src = np.frombuffer(raw, np.float32).astype(np.float64)
        vo = np.zeros(n)
        for a, b, at in self.voice["segments"]:
            i0, i1 = int(a / tempo * sr), min(len(src), int(b / tempo * sr))
            seg = src[i0:i1].copy()
            f = min(len(seg) // 2, int(0.012 * sr))
            if f:
                seg[:f] *= np.linspace(0, 1, f)
                seg[-f:] *= np.linspace(1, 0, f)
            j = int(at * sr)
            m = min(n - j, len(seg))
            vo[j:j + m] += seg[:m]
        fx = np.zeros(n)
        for at, smp in ev:
            j = int(at * sr)
            m = min(n - j, len(smp))
            if m > 0:
                fx[j:j + m] += smp[:m]
        vo *= 0.89 / (np.max(np.abs(vo)) or 1)
        fx *= 0.18 / (np.max(np.abs(fx)) or 1)
        mix = np.clip(vo + fx, -0.98, 0.98)
        pcm = (mix * 32767).astype(np.int16)
        with wave.open(str(path), "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes(np.column_stack([pcm, pcm]).ravel().tobytes())

    # ------------------------------------------------------------ SRT
    def write_srt(self, path):
        def ts(x):
            ms = int(round(x * 1000))
            return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
        out = []
        for n, (a, b, text) in enumerate(self.subs, 1):
            out += [str(n), f"{ts(a)} --> {ts(b)}", text, ""]
        Path(path).write_text("\n".join(out), "utf-8")

    def write_cover(self, jpg, t=None):
        t = self.S[2] - 0.38 if t is None else t  # tablero completo, antes del paneo
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        ctx = cairo.Context(surf)
        self.show_subs = False
        self.frame(ctx, t)
        self.show_subs = True
        torn_rect(ctx, 90, 1390, 840, 150, 123, 8)
        ctx.set_source_rgb(*C["coral"])
        ctx.fill()
        text_at(ctx, "Misión: cambio de clase", 125, 1458, rk.FONT_BLACK, 60, C["ultra"])
        text_at(ctx, "Didáctica Canalla", 125, 1515, rk.FONT_BOLD, 40, C["ultra"])
        with tempfile.TemporaryDirectory() as td:
            png = Path(td) / "c.png"
            surf.write_to_png(str(png))
            import subprocess
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(png), "-q:v", "2", str(jpg)], check=True)


def check_math(job, P):  # interfaz de run_queue: no hay cálculos en este guion
    return []


def load_voice(job):
    """Locución aprobada en results/ID/voice/voice.json ({"audio": archivo, "words": [[texto, ini, fin], ...]}),
    o la carpeta indicada en DF_VOICE_DIR. Sin ella, el montaje es mudo con subtítulos."""
    import os
    d = os.environ.get("DF_VOICE_DIR")
    d = Path(d) if d else Path(__file__).resolve().parents[2] / "results" / job["id"] / "voice"
    f = d / "voice.json"
    if not f.exists():
        return None
    v = json.loads(f.read_text("utf-8"))
    v["audio"] = str(d / v["audio"])
    return v


def build(job_path, out_mp4):
    job = json.loads(Path(job_path).read_text("utf-8"))
    reel = MissionReel(job, load_voice(job))
    out_mp4 = Path(out_mp4)
    with tempfile.TemporaryDirectory() as td:
        wav = Path(td) / "audio.wav"
        reel.make_audio(wav)
        rk.render(reel.frame, reel.P["duration"], out_mp4, wav)
    reel.write_srt(out_mp4.with_suffix(".srt"))
    reel.write_cover(out_mp4.with_suffix(".jpg"))
    return reel


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
