"""reelkit — utilidades compartidas para producir reels verticales con cairo + FFmpeg.

Sin dependencias de pago: Python 3, numpy, cairocffi (pip) y FFmpeg.
Todo el material se dibuja con código (formas vectoriales y tipografías libres
instaladas en el sistema: Inter, Poppins, Montserrat, Open Sans).
"""
from __future__ import annotations

import json
import math
import subprocess
import wave
from pathlib import Path

import cairocffi as cairo
import numpy as np

W, H, FPS = 1080, 1920, 30

# Zonas seguras para Reels/TikTok/Shorts: arriba ~200 px y abajo ~380 px los
# tapa la interfaz; a la derecha, desde y≈1100, están los botones.
SAFE_TOP, SAFE_BOTTOM, SAFE_X = 230, 1560, 90
SAFE_RIGHT_LOW = 930  # borde derecho recomendado por debajo de y=1100

FONT_BLACK = "Inter Black"
FONT_XBOLD = "Inter ExtraBold"
FONT_BOLD = "Inter Bold"
FONT_SEMI = "Inter SemiBold"
FONT_REG = "Inter"


# ---------------------------------------------------------------- colores
def hex_rgb(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def load_brand(name: str) -> dict:
    brands = json.loads((Path(__file__).parent / "brands.json").read_text("utf-8"))
    b = brands.get(name) or brands["_default"]
    return {k: (hex_rgb(v) if isinstance(v, str) and v.startswith("#") else v) for k, v in b.items()}


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def prog(t, start, dur):
    return clamp((t - start) / dur) if dur > 0 else float(t >= start)


def ease_out_cubic(x):
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_out_back(x, s=1.70158):
    x = x - 1
    return x * x * ((s + 1) * x + s) + 1


def ease_out_elastic(x):
    if x in (0, 1):
        return x
    return 2 ** (-10 * x) * math.sin((x * 10 - 0.75) * (2 * math.pi) / 3) + 1


# ---------------------------------------------------------------- dibujo
def rgba(c, ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def round_rect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def set_font(ctx, face, size):
    ctx.select_font_face(face, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)


def text_width(ctx, face, size, text):
    set_font(ctx, face, size)
    return ctx.text_extents(text)[4]  # x_advance


def fit_size(ctx, face, text, max_w, max_size, min_size=24):
    size = max_size
    while size > min_size and text_width(ctx, face, size, text) > max_w:
        size -= 2
    return size


def rich_width(ctx, face, size, segs):
    return sum(text_width(ctx, face, size, s) for s, _ in segs)


def draw_rich(ctx, segs, cx, baseline, face, size, alpha=1.0, scale=1.0, dy=0.0, align="center"):
    """Dibuja una línea con tramos de distinto color. segs = [(texto, rgb), ...].
    Escala alrededor del centro de la línea (para animaciones pop)."""
    total = rich_width(ctx, face, size, segs)
    ctx.save()
    ctx.translate(cx, baseline - size * 0.35 + dy)
    ctx.scale(scale, scale)
    x = -total / 2 if align == "center" else 0
    set_font(ctx, face, size)
    for s, col in segs:
        ctx.move_to(x, size * 0.35)
        ctx.set_source_rgba(*col, alpha)
        ctx.show_text(s)
        x += ctx.text_extents(s)[4]
    ctx.restore()
    return total


def pop(t, start, dur=0.45):
    """Devuelve (alpha, scale, dy) para una entrada con rebote suave."""
    p = prog(t, start, dur)
    if p <= 0:
        return 0.0, 0.85, 30.0
    return ease_out_cubic(min(1, p * 1.6)), 0.85 + 0.15 * ease_out_back(p), 30 * (1 - ease_out_cubic(p))


# ---------------------------------------------------------------- audio
SR = 44100


def _env(n, attack=0.004, decay=0.15):
    t = np.arange(n) / SR
    a = np.clip(t / attack, 0, 1)
    return a * np.exp(-t / decay)


def sfx_tick(freq=1500):
    n = int(SR * 0.09)
    t = np.arange(n) / SR
    return 0.35 * np.sin(2 * np.pi * freq * t) * _env(n, 0.001, 0.025)


def sfx_pop(freq=520):
    n = int(SR * 0.16)
    t = np.arange(n) / SR
    f = freq * (1 + 0.8 * np.exp(-t / 0.02))
    return 0.35 * np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.002, 0.05)


def sfx_whoosh(dur=0.35, seed=1):
    n = int(SR * dur)
    rng = np.random.default_rng(seed)
    noise = rng.standard_normal(n)
    # paso bajo simple con barrido
    out = np.zeros(n)
    y = 0.0
    for i in range(n):
        k = 0.02 + 0.25 * math.sin(math.pi * i / n)
        y += k * (noise[i] - y)
        out[i] = y
    return 0.5 * out * np.sin(np.linspace(0, math.pi, n)) ** 2


def sfx_chime(notes=(659.25, 987.77), gap=0.09):
    n = int(SR * 1.2)
    out = np.zeros(n)
    for i, f in enumerate(notes):
        off = int(i * gap * SR)
        m = n - off
        t = np.arange(m) / SR
        tone = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)
        out[off:] += 0.22 * tone * _env(m, 0.005, 0.35)
    return out


def mix_to_wav(events, duration, path):
    """events = [(segundo, muestras numpy)]. Escribe WAV estéreo 16 bits."""
    n = int(SR * duration)
    buf = np.zeros(n)
    for at, s in events:
        i = int(at * SR)
        j = min(n, i + len(s))
        if i < n:
            buf[i:j] += s[: j - i]
    peak = np.max(np.abs(buf)) or 1
    buf = buf / peak * 0.7
    pcm = (buf * 32767).astype(np.int16)
    st = np.column_stack([pcm, pcm]).ravel()
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(st.tobytes())


# ---------------------------------------------------------------- render
def render(draw_frame, duration, out_mp4, wav=None, crf=20):
    """draw_frame(ctx, t) dibuja un fotograma. Codifica H.264 1080x1920 30 fps."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if wav:
        cmd += ["-i", str(wav), "-c:a", "aac", "-b:a", "128k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-pix_fmt", "yuv420p",
            "-profile:v", "high", "-movflags", "+faststart", "-r", str(FPS), str(out_mp4)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    total = int(round(duration * FPS))
    for i in range(total):
        ctx.save()
        draw_frame(ctx, i / FPS)
        ctx.restore()
        surf.flush()
        proc.stdin.write(bytes(surf.get_data()))
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("FFmpeg falló al codificar")


def still(draw_frame, t, png):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    draw_frame(ctx, t)
    surf.write_to_png(str(png))


# ---------------------------------------------------------------- control de calidad
def probe(mp4):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4)],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def qa(mp4, expected_duration, frames_dir, times):
    info = probe(mp4)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = [s for s in info["streams"] if s["codec_type"] == "audio"]
    dur = float(info["format"]["duration"])
    num, den = map(int, v["r_frame_rate"].split("/"))
    decode = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-f", "null", "-"],
                            capture_output=True, text=True)
    frames_dir.mkdir(parents=True, exist_ok=True)
    shots = []
    for t in times:
        p = frames_dir / f"frame_{t:05.2f}s.jpg"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t}", "-i", str(mp4), "-frames:v", "1",
                        "-q:v", "3", str(p)], check=True)
        shots.append(p)
    size_mb = Path(mp4).stat().st_size / 1e6
    checks = {
        "codec_h264": v["codec_name"] == "h264",
        "resolution_1080x1920": (v["width"], v["height"]) == (W, H),
        "fps_30": abs(num / den - 30) < 0.01,
        "pix_fmt_yuv420p": v.get("pix_fmt") == "yuv420p",
        "duration_ok": abs(dur - expected_duration) < 0.25 and 15 <= dur <= 25 + 0.25,
        "decodes_without_errors": decode.returncode == 0 and not decode.stderr.strip(),
        "size_under_20mb": size_mb < 20,
        "faststart_moov_first": _moov_first(mp4),
        "audio_track": bool(a),
    }
    return {
        "width": v["width"], "height": v["height"], "fps": round(num / den, 3),
        "duration_seconds": round(dur, 3), "size_mb": round(size_mb, 2),
        "video_codec": v["codec_name"], "audio_codec": a[0]["codec_name"] if a else None,
        "checks": checks, "frames": [str(p) for p in shots],
    }


def _moov_first(mp4):
    data = Path(mp4).read_bytes()
    m, d = data.find(b"moov"), data.find(b"mdat")
    return 0 <= m < d


def contact_sheet(frames, out_jpg, cols=4):
    """Hoja de contactos para revisión visual rápida."""
    n = len(frames)
    rows = math.ceil(n / cols)
    inputs = []
    for f in frames:
        inputs += ["-i", str(f)]
    filt = "".join(f"[{i}:v]scale=270:480[s{i}];" for i in range(n))
    layout = "|".join(f"{(i % cols) * 270}_{(i // cols) * 480}" for i in range(n))
    filt += "".join(f"[s{i}]" for i in range(n)) + f"xstack=inputs={n}:layout={layout}:fill=black"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", filt, "-q:v", "3", str(out_jpg)],
                   check=True)
