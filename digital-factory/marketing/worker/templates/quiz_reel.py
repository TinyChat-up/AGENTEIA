"""Plantilla «quiz_reel»: reto con gancho → pregunta con opciones → cuenta atrás →
explicación paso a paso → respuesta + llamada a la acción.

Lee un encargo JSON de digital-factory/marketing/queue/ y produce el MP4.
Uso:  python3 quiz_reel.py ../../queue/OPO-REEL-001.json salida.mp4
"""
from __future__ import annotations

import itertools
import json
import math
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import cairocffi as cairo  # noqa: E402
import reelkit as rk  # noqa: E402
from reelkit import W, H  # noqa: E402

PCT_RE = re.compile(r"(\d+(?:[.,]\d+)?\s*%)")
EUR_RE = re.compile(r"(\d+(?:[.,]\d+)?\s*€)")


# ------------------------------------------------------------------ parsing
def parse_job(job: dict) -> dict:
    scenes = []
    for sc in job["scenes"]:
        a, b = [float(x) for x in sc["seconds"].split("-")]
        scenes.append({**sc, "start": a, "end": b})
    roles = {}
    for i, sc in enumerate(scenes):
        vis = (sc.get("visual") or "").lower()
        if i == 0:
            roles["hook"] = sc
        elif sc.get("choices"):
            roles["question"] = sc
        elif "countdown" in vis or "cuenta" in vis:
            roles["countdown"] = sc
        elif i == len(scenes) - 1:
            roles["answer"] = sc
        elif "=" in sc["text"]:
            roles["explain"] = sc
    missing = {"hook", "question", "countdown", "explain", "answer"} - roles.keys()
    if missing:
        raise ValueError(f"La plantilla quiz_reel no encuentra las escenas: {sorted(missing)}")
    q = roles["question"]
    ans_lines = roles["answer"]["text"].split("\n")
    m = re.search(r"Respuesta\s+([A-Z])", ans_lines[0])
    letter = m.group(1) if m else None
    value = ans_lines[0].split("·")[0].strip()
    letters = [chr(65 + i) for i in range(len(q["choices"]))]
    idx = letters.index(letter) if letter in letters else next(
        (i for i, c in enumerate(q["choices"]) if c.replace(" ", "") == value.replace(" ", "")), None)
    if idx is None:
        raise ValueError("No se puede identificar la opción correcta")
    if q["choices"][idx].replace(" ", "") != value.replace(" ", ""):
        raise ValueError(f"Incoherencia: la opción {letters[idx]} es {q['choices'][idx]} pero la respuesta dice {value}")
    brand_line = ans_lines[1] if len(ans_lines) > 1 else ""
    return {"scenes": scenes, "roles": roles, "correct": idx, "letters": letters,
            "value": value, "brand_line": brand_line, "duration": scenes[-1]["end"]}


def check_math(job: dict, P: dict) -> list[str]:
    """Comprueba aritméticamente cada igualdad «a op b = c» del guion."""
    issues = []
    text = P["roles"]["explain"]["text"].replace("−", "-").replace("€", "")
    for line in text.split("\n"):
        m = re.search(r"(\d+(?:[.,]\d+)?)\s*%\s*de\s*(\d+(?:[.,]\d+)?)\s*=\s*(\d+(?:[.,]\d+)?)", line)
        if m:
            p, base, res = (float(x.replace(",", ".")) for x in m.groups())
            if abs(p / 100 * base - res) > 1e-6:
                issues.append(f"{line.strip()} es incorrecto")
            continue
        m = re.search(r"(\d+(?:[.,]\d+)?)\s*([-+x×·/÷])\s*(\d+(?:[.,]\d+)?)\s*=\s*(\d+(?:[.,]\d+)?)", line)
        if m:
            a, op, b, res = m.groups()
            a, b, res = (float(x.replace(",", ".")) for x in (a, b, res))
            val = {"-": a - b, "+": a + b, "x": a * b, "×": a * b, "·": a * b, "/": a / b, "÷": a / b}[op]
            if abs(val - res) > 1e-6:
                issues.append(f"{line.strip()} es incorrecto")
    return issues


# ------------------------------------------------------------------ plantilla
class QuizReel:
    def __init__(self, job: dict):
        self.job = job
        self.P = parse_job(job)
        self.B = rk.load_brand(job.get("brand", ""))
        self.R = self.P["roles"]
        self._bg = self._make_bg()
        self.hook_lines = None
        self._bar = self._detect_bar()

    # ---------------- fondo estático
    def _make_bg(self):
        B = self.B
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(s)
        g = cairo.RadialGradient(W * 0.5, H * 0.38, 80, W * 0.5, H * 0.5, H * 0.75)
        g.add_color_stop_rgb(0, *B["bg"])
        g.add_color_stop_rgb(1, *B["bg_deep"])
        c.set_source(g)
        c.paint()
        # papel cuadriculado muy sutil (registro matemático)
        c.set_source_rgba(*B["fg"], 0.045)
        for x in range(0, W + 1, 60):
            for y in range(0, H + 1, 60):
                c.arc(x, y, 2.2, 0, 2 * math.pi)
                c.fill()
        return s

    # ---------------- utilidades de escena
    def local(self, role, t):
        sc = self.R[role]
        return t - sc["start"], sc

    def scene_alpha(self, role, t, fade_in=0.18, fade_out=0.25):
        sc = self.R[role]
        if t < sc["start"] or t >= sc["end"] + (0 if role != "answer" else 1):
            return 0.0
        a = rk.prog(t, sc["start"], fade_in) if sc["start"] > 0 else 1.0
        if role != "answer":
            a *= 1 - rk.prog(t, sc["end"] - fade_out, fade_out)
        return a

    def highlight(self, text, base=None, accent=None):
        base = base or self.B["fg"]
        accent = accent or self.B["accent"]
        segs = []
        for part in PCT_RE.split(text):
            if not part:
                continue
            segs.append((part, accent if PCT_RE.fullmatch(part) else base))
        return segs

    def balanced(self, ctx, text, face, max_w, max_lines=3):
        """Reparte el titular en 2-3 líneas equilibradas (sin palabras huérfanas)."""
        words = text.split()
        best = None
        for n in range(2, max_lines + 1):
            if n > len(words):
                break

            for cuts in itertools.combinations(range(1, len(words)), n - 1):
                idx = (0,) + cuts + (len(words),)
                lines = [" ".join(words[idx[k]:idx[k + 1]]) for k in range(n)]
                size = min(rk.fit_size(ctx, face, ln, max_w, 160) for ln in lines)
                score = size - 6 * (n - 2)
                weak = {"sin", "de", "la", "el", "un", "una", "con", "a", "y", "en", "por", "lo", "los", "las", "del", "al", "que"}
                if any(ln.split()[-1].lower() in weak for ln in lines[:-1]):
                    score -= 40
                if best is None or score > best[0]:
                    best = (score, lines)
        return best[1] if best else [text]

    def wrap(self, ctx, text, face, size, max_w):
        words, lines, cur = text.split(), [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if rk.text_width(ctx, face, size, trial) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    # ---------------- elementos persistentes
    def draw_header(self, ctx, t):
        B = self.B
        n = len(self.P["scenes"])
        x0, x1, y, gap = 90, 990, 150, 12
        seg_w = (x1 - x0 - gap * (n - 1)) / n
        for i, sc in enumerate(self.P["scenes"]):
            x = x0 + i * (seg_w + gap)
            rk.round_rect(ctx, x, y, seg_w, 8, 4)
            ctx.set_source_rgba(*B["fg"], 0.18)
            ctx.fill()
            p = rk.prog(t, sc["start"], sc["end"] - sc["start"])
            if p > 0:
                rk.round_rect(ctx, x, y, max(8, seg_w * p), 8, 4)
                ctx.set_source_rgb(*B["accent"])
                ctx.fill()
        # marca
        self.draw_mark(ctx, 90, 192, 44)
        rk.set_font(ctx, rk.FONT_XBOLD, 30)
        ctx.set_source_rgb(*B["fg"])
        ctx.move_to(150, 225)
        ctx.show_text(self.B["handle"])
        wv = ctx.text_extents(self.B["handle"])[4]
        rk.set_font(ctx, rk.FONT_SEMI, 28)
        ctx.set_source_rgba(*B["muted"], 1)
        ctx.move_to(150 + wv + 14, 225)
        ctx.show_text(self.job.get("series_label", "· Oposiciones Maestros"))

    def draw_mark(self, ctx, x, y, s):
        B = self.B
        rk.round_rect(ctx, x, y, s, s, s * 0.28)
        ctx.set_source_rgb(*B["accent"])
        ctx.fill()
        ctx.set_source_rgb(*B["ink_on_accent"])
        ctx.set_line_width(s * 0.12)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.move_to(x + s * 0.27, y + s * 0.52)
        ctx.line_to(x + s * 0.44, y + s * 0.69)
        ctx.line_to(x + s * 0.74, y + s * 0.33)
        ctx.stroke()

    def draw_floating_glyph(self, ctx, t):
        ctx.save()
        ctx.translate(820 + 30 * math.sin(t * 0.5), 1180 + 40 * math.cos(t * 0.37))
        ctx.rotate(-0.25 + 0.06 * math.sin(t * 0.4))
        rk.set_font(ctx, rk.FONT_BLACK, 900)
        ctx.set_source_rgba(*self.B["fg"], 0.035)
        ext = ctx.text_extents("%")
        ctx.move_to(-ext[4] / 2, ext[3] / 2)
        ctx.show_text("%")
        ctx.restore()

    # ---------------- tarjetas de opciones (compartidas por varias escenas)
    def cards_state(self, t):
        q, cd, an = self.R["question"], self.R["countdown"], self.R["answer"]
        appear = q["start"] + 2.4
        if t < appear:
            return None
        if t < cd["end"]:
            out = 1 - rk.prog(t, cd["end"] - 0.25, 0.25)
            return {"y": 1230, "alpha": out, "reveal": 0, "appear": appear, "dim": 0}
        if t < an["start"]:
            return None
        u = t - an["start"]
        return {"y": 860, "alpha": rk.prog(u, 0, 0.2), "reveal": rk.prog(u, 0.35, 0.5),
                "appear": an["start"] - 10, "dim": rk.prog(u, 0.35, 0.4)}

    def draw_cards(self, ctx, t):
        st = self.cards_state(t)
        if not st:
            return
        B = self.B
        choices = self.R["question"]["choices"]
        n = len(choices)
        cw, gap, ch = 250, 35, 200
        total = n * cw + (n - 1) * gap
        x0 = 110 + (820 - total) / 2
        card_size = min(rk.fit_size(ctx, rk.FONT_BLACK, c, cw - 40, 84) for c in choices)
        for i, label in enumerate(choices):
            a_in, sc_in, dy = rk.pop(t, st["appear"] + i * 0.25, 0.45)
            alpha = a_in * st["alpha"]
            if alpha <= 0:
                continue
            correct = i == self.P["correct"]
            rev = st["reveal"]
            x, y = x0 + i * (cw + gap), st["y"] + dy
            scale = sc_in * (1 + 0.08 * rk.ease_out_back(rev) if correct else 1)
            a_card = alpha * (1 - 0.6 * st["dim"] if not correct else 1)
            ctx.save()
            ctx.translate(x + cw / 2, y + ch / 2)
            ctx.scale(scale, scale)
            # tarjeta
            rk.round_rect(ctx, -cw / 2, -ch / 2, cw, ch, 34)
            if correct and rev > 0:
                ctx.set_source_rgba(*B["accent"], a_card * rev)
                ctx.fill_preserve()
            ctx.set_source_rgba(*B["fg"], a_card * 0.08 * (1 - rev if correct else 1))
            ctx.fill_preserve()
            ctx.set_line_width(4)
            ctx.set_source_rgba(*(B["accent"] if correct and rev > 0 else B["fg"]), a_card * (0.9 if correct and rev else 0.35))
            ctx.stroke()
            ink = B["ink_on_accent"] if correct and rev > 0.5 else B["fg"]
            # letra
            ctx.arc(0, -ch / 2 + 48, 26, 0, 2 * math.pi)
            ctx.set_source_rgba(*(B["ink_on_accent"] if correct and rev > 0.5 else B["accent"]), a_card)
            ctx.fill()
            rk.set_font(ctx, rk.FONT_BLACK, 30)
            L = self.P["letters"][i]
            e = ctx.text_extents(L)
            ctx.set_source_rgba(*(B["accent"] if correct and rev > 0.5 else B["ink_on_accent"]), a_card)
            ctx.move_to(-e[4] / 2, -ch / 2 + 48 + e[3] / 2)
            ctx.show_text(L)
            # valor
            rk.draw_rich(ctx, [(label, ink)], 0, 62, rk.FONT_BLACK, card_size, a_card)
            # tachado de las incorrectas
            if not correct and st["dim"] > 0:
                p = rk.ease_out_cubic(st["dim"])
                ctx.set_source_rgba(*B["wrong"], alpha * 0.9)
                ctx.set_line_width(7)
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                ctx.move_to(-cw / 2 + 40, 40)
                ctx.line_to(-cw / 2 + 40 + (cw - 80) * p, 40 - 30 * p)
                ctx.stroke()
            ctx.restore()
            # insignia de acierto
            if correct and rev > 0:
                a2, s2, _ = rk.pop(t, self.R["answer"]["start"] + 0.6, 0.4)
                if a2 > 0:
                    ctx.save()
                    ctx.translate(x + cw - 6, y - 6)
                    ctx.scale(s2, s2)
                    ctx.arc(0, 0, 34, 0, 2 * math.pi)
                    ctx.set_source_rgba(*B["fg"], a2)
                    ctx.fill()
                    ctx.set_source_rgba(*B["ink_on_accent"], a2)
                    ctx.set_line_width(7)
                    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                    ctx.move_to(-14, 1)
                    ctx.line_to(-4, 11)
                    ctx.line_to(15, -11)
                    ctx.stroke()
                    ctx.restore()

    # ---------------- escenas
    def draw_hook(self, ctx, t):
        a = self.scene_alpha("hook", t)
        if a <= 0:
            return
        u, sc = self.local("hook", t)
        B = self.B
        ctx.push_group()
        exit_dy = -60 * rk.ease_in_out(rk.prog(t, sc["end"] - 0.25, 0.25))
        # chip
        chip = self.job.get("hook_chip", f"RETO {self.job['id'].split('-')[-1]} · CÁLCULO MENTAL")
        ca = 1.0
        rk.set_font(ctx, rk.FONT_BOLD, 34)
        cwid = ctx.text_extents(chip)[4] + 60
        rk.round_rect(ctx, 540 - cwid / 2, 430 + exit_dy, cwid, 70, 35)
        ctx.set_source_rgba(*B["accent"], ca)
        ctx.set_line_width(3)
        ctx.stroke()
        rk.draw_rich(ctx, [(chip, B["accent"])], 540, 478 + exit_dy, rk.FONT_BOLD, 34, ca)
        # titular
        if self.hook_lines is None:
            self.hook_lines = self.balanced(ctx, sc["text"], rk.FONT_BLACK, 900)
        lines = self.hook_lines
        size = min(rk.fit_size(ctx, rk.FONT_BLACK, ln, 900, 150) for ln in lines)
        y = 700
        for i, line in enumerate(lines):
            col = B["accent"] if i == len(lines) - 1 else B["fg"]
            al, s, dy = rk.pop(u, -0.45 + i * 0.1, 0.55)
            rk.draw_rich(ctx, [(line, col)], 540, y + exit_dy, rk.FONT_BLACK, size, al, s, dy)
            y += size * 1.08
        # calculadora tachada
        al, s, dy = rk.pop(u, 0.45, 0.5)
        if al > 0:
            ctx.save()
            ctx.translate(540, y + 250 + dy + exit_dy)
            ctx.scale(s, s)
            ctx.rotate(-0.06)
            cw_, ch_ = 230, 310
            rk.round_rect(ctx, -cw_ / 2, -ch_ / 2, cw_, ch_, 30)
            ctx.set_source_rgba(*B["fg"], al * 0.9)
            ctx.set_line_width(8)
            ctx.stroke()
            rk.round_rect(ctx, -cw_ / 2 + 28, -ch_ / 2 + 28, cw_ - 56, 66, 12)
            ctx.set_source_rgba(*B["fg"], al * 0.25)
            ctx.fill()
            for r in range(3):
                for c_ in range(3):
                    ctx.arc(-cw_ / 2 + 58 + c_ * 57, -ch_ / 2 + 140 + r * 52, 16, 0, 2 * math.pi)
                    ctx.set_source_rgba(*B["fg"], al * 0.5)
                    ctx.fill()
            p = rk.ease_out_cubic(rk.prog(u, 1.0, 0.35))
            if p > 0:
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                ctx.set_line_width(22)
                ctx.set_source_rgba(*B["bg_deep"], al)
                ctx.move_to(-170, -190)
                ctx.line_to(-170 + 340 * p, -190 + 380 * p)
                ctx.stroke()
                ctx.set_line_width(14)
                ctx.set_source_rgba(*B["accent"], al)
                ctx.move_to(-170, -190)
                ctx.line_to(-170 + 340 * p, -190 + 380 * p)
                ctx.stroke()
            ctx.restore()
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)

    def draw_book(self, ctx, u, base_price, pct):
        B = self.B
        al, s, dy = rk.pop(u, 0.0, 0.5)
        if al <= 0:
            return
        ctx.save()
        ctx.translate(470, 560 + dy)
        ctx.scale(s, s)
        ctx.rotate(-0.08)
        # libro
        bw, bh = 250, 330
        rk.round_rect(ctx, -bw / 2 + 16, -bh / 2 + 14, bw, bh, 22)
        ctx.set_source_rgba(0, 0, 0, 0.25 * al)
        ctx.fill()
        rk.round_rect(ctx, -bw / 2, -bh / 2, bw, bh, 22)
        ctx.set_source_rgba(*B["fg"], al)
        ctx.fill()
        ctx.rectangle(-bw / 2 + 26, -bh / 2, 16, bh)
        ctx.set_source_rgba(*B["bg"], 0.35 * al)
        ctx.fill()
        for k, wfrac in enumerate((0.62, 0.48, 0.55)):
            rk.round_rect(ctx, -bw / 2 + 66, -bh / 2 + 60 + k * 38, (bw - 100) * wfrac, 16, 8)
            ctx.set_source_rgba(*B["bg"], 0.55 * al)
            ctx.fill()
        ctx.restore()
        # etiqueta de precio
        al2, s2, _ = rk.pop(u, 0.35, 0.5)
        if al2 > 0:
            ctx.save()
            ctx.translate(700, 470)
            ctx.rotate(0.12 + 0.04 * math.sin(u * 3) * (1 - rk.prog(u, 0.4, 1.5)))
            ctx.scale(s2, s2)
            ctx.set_source_rgba(*B["fg"], al2 * 0.6)
            ctx.set_line_width(4)
            ctx.move_to(-150, -40)
            ctx.line_to(-120, -10)
            ctx.stroke()
            tw, th = 230, 120
            ctx.move_to(-tw / 2, -th / 2 + 20)
            ctx.line_to(-tw / 2 + 30, -th / 2)
            ctx.line_to(tw / 2, -th / 2)
            ctx.line_to(tw / 2, th / 2)
            ctx.line_to(-tw / 2 + 30, th / 2)
            ctx.line_to(-tw / 2, th / 2 - 20)
            ctx.close_path()
            ctx.set_source_rgba(*B["bg_deep"], al2)
            ctx.fill_preserve()
            ctx.set_source_rgba(*B["fg"], al2)
            ctx.set_line_width(5)
            ctx.stroke()
            ctx.new_path()
            ctx.arc(-tw / 2 + 26, 0, 9, 0, 2 * math.pi)
            ctx.set_source_rgba(*B["fg"], al2)
            ctx.fill()
            rk.draw_rich(ctx, [(base_price, B["fg"])], 30, 26, rk.FONT_BLACK, 64, al2)
            ctx.restore()
        # pegatina de descuento
        p = rk.prog(u, 1.05, 0.4)
        if p > 0:
            sc_ = 1.8 - 0.8 * rk.ease_out_back(p)
            ctx.save()
            ctx.translate(735, 650)
            ctx.rotate(-0.22)
            ctx.scale(sc_, sc_)
            r1, r2, n = 112, 96, 18
            for k in range(n * 2):
                ang = math.pi * k / n
                r = r1 if k % 2 == 0 else r2
                (ctx.move_to if k == 0 else ctx.line_to)(r * math.cos(ang), r * math.sin(ang))
            ctx.close_path()
            ctx.set_source_rgba(*B["accent"], min(1, p * 3))
            ctx.fill()
            label = f"−{pct}"
            size = rk.fit_size(ctx, rk.FONT_BLACK, label, 170, 66)
            rk.draw_rich(ctx, [(label, B["ink_on_accent"])], 0, 22, rk.FONT_BLACK, size, min(1, p * 3))
            ctx.restore()

    def draw_question(self, ctx, t):
        a = self.scene_alpha("question", t)
        if a <= 0:
            return
        u, sc = self.local("question", t)
        B = self.B
        ctx.push_group()
        text = sc["text"]
        price = (EUR_RE.findall(text) or [""])[0]
        pct = (PCT_RE.findall(text) or [""])[0]
        if "libro" in text.lower() or price:
            self.draw_book(ctx, u, price, pct)
        sentences = [s.strip() for s in re.split(r"(?<=[.?!])\s+", text) if s.strip()]
        y = 900
        for i, sent in enumerate(sentences):
            last = i == len(sentences) - 1
            size = 84 if last else 62
            face = rk.FONT_BLACK if last else rk.FONT_BOLD
            for line in self.wrap(ctx, sent, face, size, 880):
                al, s, dy = rk.pop(u, 0.2 + i * 0.7, 0.45)
                segs = self.highlight(line, accent=B["accent"])
                if last:
                    segs = [(x, B["accent"]) for x, _ in segs]
                rk.draw_rich(ctx, segs, 540, y, face, size, al, s, dy)
                y += size * 1.2
            y += 14
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)

    def draw_countdown(self, ctx, t):
        a = self.scene_alpha("countdown", t)
        if a <= 0:
            return
        u, sc = self.local("countdown", t)
        B = self.B
        dur = sc["end"] - sc["start"]
        ctx.push_group()
        al, s, dy = rk.pop(u, 0.0, 0.4)
        rk.draw_rich(ctx, [(sc["text"], B["fg"])], 540, 440, rk.FONT_BLACK, 110, al, s, dy)
        recap = self.job.get("recap") or self._recap()
        rk.draw_rich(ctx, self.highlight(recap), 540, 540, rk.FONT_SEMI, 46, al * 0.85)
        cx, cy, r = 540, 840, 210
        ctx.set_line_width(26)
        ctx.arc(cx, cy, r, 0, 2 * math.pi)
        ctx.set_source_rgba(*B["fg"], 0.12 * al)
        ctx.stroke()
        rem = 1 - rk.prog(u, 0.1, dur - 0.35)
        if rem > 0:
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.arc(cx, cy, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * rem)
            ctx.set_source_rgba(*B["accent"], al)
            ctx.stroke()
        n = max(1, int(math.ceil(dur - 0.1 - u))) if u < dur - 0.1 else 1
        frac = (u - 0.1) % 1.0
        sc_ = 1 + 0.18 * (1 - rk.ease_out_cubic(min(1, frac / 0.35)))
        rk.draw_rich(ctx, [(str(min(n, int(dur))), B["fg"])], cx, cy + 95, rk.FONT_BLACK, 270, al, sc_)
        hint = "Elige " + ", ".join(self.P["letters"][:-1]) + " o " + self.P["letters"][-1]
        rk.draw_rich(ctx, [(hint, B["muted"])], 540, 1140, rk.FONT_SEMI, 44, al)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)

    def _recap(self):
        text = self.R["question"]["text"]
        price = (EUR_RE.findall(text) or ["?"])[0]
        pct = (PCT_RE.findall(text) or ["?"])[0]
        return f"{price} con −{pct} de descuento"

    def _detect_bar(self):
        txt = self.R["explain"]["text"]
        m = re.search(r"(\d+)\s*%\s*de\s*(\d+)\s*=\s*(\d+)", txt)
        if not m:
            return None
        p, base, part = (int(x) for x in m.groups())
        if p == 0 or 100 % p or not 2 <= 100 // p <= 10:
            return None
        return {"pct": p, "base": base, "part": part, "n": 100 // p}

    def draw_explain(self, ctx, t):
        a = self.scene_alpha("explain", t)
        if a <= 0:
            return
        u, sc = self.local("explain", t)
        B = self.B
        ctx.push_group()
        lines = [x.strip() for x in sc["text"].split("\n") if x.strip()]
        # chip
        al, s, dy = rk.pop(u, 0.0, 0.35)
        chip = "ASÍ SE CALCULA"
        rk.set_font(ctx, rk.FONT_BOLD, 34)
        wv = ctx.text_extents(chip)[4] + 60
        rk.round_rect(ctx, 540 - wv / 2, 300, wv, 68, 34)
        ctx.set_source_rgba(*B["accent"], al)
        ctx.fill()
        rk.draw_rich(ctx, [(chip, B["ink_on_accent"])], 540, 347, rk.FONT_BOLD, 34, al)
        # paso 1
        al, s, dy = rk.pop(u, 0.2, 0.45)
        size = rk.fit_size(ctx, rk.FONT_BLACK, lines[0], 740, 88)
        wl = rk.text_width(ctx, rk.FONT_BLACK, size, lines[0])
        self._step_badge(ctx, 1, 580 - wl / 2 - 60, 500 - size * 0.35 + dy, al)
        rk.draw_rich(ctx, self.highlight(lines[0]), 580, 500, rk.FONT_BLACK, size, al, s, dy)
        bar = self._bar
        y_after = 640
        if bar:
            n = bar["n"]
            x0, x1, by, bh = 110, 970, 640, 130
            bw = (x1 - x0 - (n - 1) * 10) / n
            # etiqueta total
            al_t = rk.prog(u, 0.55, 0.3)
            rk.draw_rich(ctx, [(f"{bar['base']} € = {n} partes iguales", B["muted"])], 540, 615, rk.FONT_SEMI, 40, al_t)
            for k in range(n):
                al_k, s_k, dy_k = rk.pop(u, 0.6 + k * 0.12, 0.35)
                if al_k <= 0:
                    continue
                hl = k == 0 and u > 1.55
                drop = rk.ease_in_out(rk.prog(u, 2.55, 0.5)) if k == 0 else 0
                x = x0 + k * (bw + 10)
                yk = by + 20 + dy_k - 40 * drop
                rk.round_rect(ctx, x, yk, bw, bh, 22)
                if hl:
                    ctx.set_source_rgba(*B["accent"], al_k * (1 - 0.75 * drop))
                    ctx.fill()
                else:
                    ctx.set_source_rgba(*B["fg"], al_k * 0.14)
                    ctx.fill_preserve()
                    ctx.set_source_rgba(*B["fg"], al_k * 0.5)
                    ctx.set_line_width(3)
                    ctx.stroke()
                rk.draw_rich(ctx, [(str(bar["part"]), B["ink_on_accent"] if hl else B["fg"])],
                             x + bw / 2, yk + bh / 2 + 24, rk.FONT_BLACK, 62, al_k * (1 - 0.75 * drop))
            al_c = rk.prog(u, 1.55, 0.35)
            rk.draw_rich(ctx, [(f"{bar['pct']} % = 1 de cada {n}  →  {bar['base']} ÷ {n} = {bar['part']}", B["fg"])],
                         540, 880, rk.FONT_SEMI, 42, al_c)
            # llave bajo las partes restantes
            p_br = rk.ease_out_cubic(rk.prog(u, 2.8, 0.4))
            if p_br > 0:
                bx0 = x0 + (bw + 10)
                bx1 = x1
                yb = 930
                ctx.set_source_rgba(*B["accent"], p_br)
                ctx.set_line_width(6)
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                mid = (bx0 + bx1) / 2
                ctx.move_to(bx0, yb)
                ctx.line_to(bx0, yb + 22)
                ctx.line_to(mid - 20, yb + 22)
                ctx.line_to(mid, yb + 44)
                ctx.line_to(mid + 20, yb + 22)
                ctx.line_to(bx1, yb + 22)
                ctx.line_to(bx1, yb)
                ctx.stroke()
                rk.draw_rich(ctx, [(f"{n - 1} partes = {bar['base'] - bar['part']} €", B["accent"])],
                             mid, 1040, rk.FONT_BOLD, 46, p_br)
            y_after = 1100
        # paso 2 (y siguientes)
        for i, line in enumerate(lines[1:], start=2):
            st = 2.6 if bar else 1.2 * (i - 1)
            al, s, dy = rk.pop(u, st, 0.45)
            yy = y_after + 110 + (i - 2) * 130
            segs = []
            for part in EUR_RE.split(line):
                if part:
                    segs.append((part, B["accent"] if part == line.split("=")[-1].strip() or (EUR_RE.fullmatch(part) and part.strip() == self.P["value"]) else B["fg"]))
            size = rk.fit_size(ctx, rk.FONT_BLACK, line, 740, 96)
            wl = rk.text_width(ctx, rk.FONT_BLACK, size, line)
            self._step_badge(ctx, i, 580 - wl / 2 - 60, yy - size * 0.35 + dy, al)
            rk.draw_rich(ctx, segs, 580, yy, rk.FONT_BLACK, size, al, s, dy)
        tip = self.job.get("tip") or (f"Truco: {bar['pct']} % = dividir entre {bar['n']}" if bar else None)
        if tip:
            al, s, dy = rk.pop(u, 3.4, 0.45)
            rk.set_font(ctx, rk.FONT_BOLD, 40)
            wv = ctx.text_extents(tip)[4] + 70
            yy = y_after + 300
            rk.round_rect(ctx, 540 - wv / 2, yy + dy, wv, 84, 42)
            ctx.set_source_rgba(*B["fg"], al * 0.1)
            ctx.fill_preserve()
            ctx.set_source_rgba(*B["accent"], al)
            ctx.set_line_width(3)
            ctx.stroke()
            rk.draw_rich(ctx, [(tip, B["fg"])], 540, yy + 56 + dy, rk.FONT_BOLD, 40, al)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)

    def _step_badge(self, ctx, n, cx, cy, al):
        B = self.B
        ctx.new_path()
        ctx.arc(cx, cy, 34, 0, 2 * math.pi)
        ctx.set_source_rgba(*B["accent"], al)
        ctx.set_line_width(4)
        ctx.stroke()
        rk.draw_rich(ctx, [(str(n), B["accent"])], cx, cy + 13, rk.FONT_BLACK, 38, al)

    def draw_answer(self, ctx, t):
        a = self.scene_alpha("answer", t)
        if a <= 0:
            return
        u, sc = self.local("answer", t)
        B = self.B
        ctx.push_group()
        first = sc["text"].split("\n")[0]
        letter_part = first.split("·")[1].strip() if "·" in first else ""
        al, s, dy = rk.pop(u, 0.1, 0.5)
        rk.draw_rich(ctx, [(self.P["value"], B["accent"])], 540, 560, rk.FONT_BLACK, 240, al, s, dy)
        al, s, dy = rk.pop(u, 0.3, 0.45)
        rk.draw_rich(ctx, [(letter_part, B["fg"])], 540, 690, rk.FONT_XBOLD, 64, al, s, dy)
        # bloque de marca + CTA
        brand_line = self.P["brand_line"]
        name, _, claim = brand_line.partition("·")
        al, s, dy = rk.pop(u, 1.5, 0.5)
        if al > 0:
            rk.set_font(ctx, rk.FONT_BLACK, 84)
            nw = ctx.text_extents(name.strip())[4]
            total = 76 + 20 + nw
            x = 540 - total / 2
            ctx.save()
            ctx.translate(0, dy)
            ctx.push_group()
            self.draw_mark(ctx, x, 1150, 76)
            ctx.set_source_rgb(*B["fg"])
            rk.set_font(ctx, rk.FONT_BLACK, 84)
            ctx.move_to(x + 96, 1218)
            ctx.show_text(name.strip())
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(al)
            ctx.restore()
            rk.draw_rich(ctx, [(claim.strip(), B["fg"])], 540, 1300 + dy, rk.FONT_SEMI, 50, al * 0.9)
        cta = self.job.get("cta", "Guárdalo para repasar")
        al, s, dy = rk.pop(u, 2.1, 0.5)
        if al > 0:
            rk.set_font(ctx, rk.FONT_XBOLD, 44)
            wv = ctx.text_extents(cta)[4] + 90
            pulse = 1 + 0.03 * math.sin(max(0, u - 2.6) * 6)
            ctx.save()
            ctx.translate(540, 1420 + dy)
            ctx.scale(s * pulse, s * pulse)
            rk.round_rect(ctx, -wv / 2, -48, wv, 96, 48)
            ctx.set_source_rgba(*B["accent"], al)
            ctx.fill()
            ctx.restore()
            rk.draw_rich(ctx, [(cta, B["ink_on_accent"])], 540, 1436 + dy, rk.FONT_XBOLD, 44, al, s * pulse)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)

    # ---------------- fotograma
    def frame(self, ctx, t):
        ctx.set_source_surface(self._bg, 0, 0)
        ctx.paint()
        self.draw_floating_glyph(ctx, t)
        self.draw_header(ctx, t)
        self.draw_hook(ctx, t)
        self.draw_question(ctx, t)
        self.draw_countdown(ctx, t)
        self.draw_explain(ctx, t)
        self.draw_answer(ctx, t)
        self.draw_cards(ctx, t)

    # ---------------- audio propio (sintetizado, sin licencias externas)
    def audio_events(self):
        R = self.R
        ev = []
        for role in ("question", "countdown", "explain", "answer"):
            ev.append((max(0, R[role]["start"] - 0.12), rk.sfx_whoosh(0.32, seed=hash(role) % 100)))
        for i in range(len(R["question"]["choices"])):
            ev.append((R["question"]["start"] + 2.4 + i * 0.25, rk.sfx_pop(480 + 60 * i)))
        ev.append((R["question"]["start"] + 1.05, rk.sfx_pop(300)))
        cd = R["countdown"]
        k = cd["start"] + 0.1
        while k < cd["end"] - 0.2:
            ev.append((k, rk.sfx_tick()))
            k += 1.0
        ev.append((R["answer"]["start"] + 0.35, rk.sfx_chime()))
        ev.append((R["answer"]["start"] + 2.1, rk.sfx_pop(640)))
        return ev


def build(job_path, out_mp4):
    job = json.loads(Path(job_path).read_text("utf-8"))
    reel = QuizReel(job)
    issues = check_math(job, reel.P)
    if issues:
        raise ValueError("Errores matemáticos en el guion: " + "; ".join(issues))
    with tempfile.TemporaryDirectory() as td:
        wav = Path(td) / "audio.wav"
        rk.mix_to_wav(reel.audio_events(), reel.P["duration"], wav)
        rk.render(reel.frame, reel.P["duration"], out_mp4, wav)
    return reel


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
