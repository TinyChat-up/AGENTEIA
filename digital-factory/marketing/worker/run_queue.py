"""Orquestador del trabajador de vídeo de Digital Factory.

  python3 run_queue.py status            # lista encargos y su estado (pendiente / hecho / en curso)
  python3 run_queue.py next              # imprime el ID del siguiente encargo pendiente (o nada)
  python3 run_queue.py produce ID        # renderiza, revisa y escribe results/ID.json + fotogramas

El estado «en curso» se detecta por ramas remotas claude/video-ID o PR abiertos
(se pasan con --busy ID1,ID2 desde la tarea programada, que los consulta con git/gh).
Sin dependencias de pago: Python 3, numpy, cairocffi y FFmpeg.
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib
import json
import subprocess
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
MKT = HERE.parent
QUEUE = MKT / "queue"
RESULTS = MKT / "results"
LOG = RESULTS / "LOG.csv"
DONE_STATES = {"ready_for_review", "approved", "scheduled", "published", "rejected_final"}

sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "templates"))
import reelkit as rk  # noqa: E402


def now():
    return dt.datetime.now(dt.timezone.utc).astimezone().isoformat(timespec="seconds")


def jobs():
    out = []
    for p in sorted(QUEUE.glob("*.json")):
        try:
            j = json.loads(p.read_text("utf-8"))
            out.append((j.get("id", p.stem), p, j))
        except Exception as e:  # noqa: BLE001
            out.append((p.stem, p, {"_error": str(e)}))
    return out


def result_state(jid):
    p = RESULTS / f"{jid}.json"
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text("utf-8")).get("status")
    except Exception:  # noqa: BLE001
        return "unreadable"


def classify(busy=()):
    rows = []
    for jid, p, j in jobs():
        st = result_state(jid)
        if "_error" in j:
            state = "invalid_json"
        elif str(j.get("status", "queued")).lower() in {"cancelled", "paused", "draft"}:
            state = f"skipped_{j['status']}"
        elif st in DONE_STATES:
            state = f"done:{st}"
        elif jid in busy:
            state = "in_progress"
        elif st == "blocked" and not j.get("retry"):
            state = "blocked"
        else:
            state = "pending"
        rows.append((jid, state, p.name))
    return rows


def log(jid, status, detail):
    RESULTS.mkdir(parents=True, exist_ok=True)
    new = not LOG.exists()
    with LOG.open("a", encoding="utf-8") as f:
        if new:
            f.write("timestamp,id,status,detail\n")
        f.write(f'{now()},{jid},{status},"{detail.replace(chr(34), chr(39))}"\n')


def produce(jid):
    match = [x for x in jobs() if x[0] == jid]
    if not match:
        raise SystemExit(f"No existe el encargo {jid}")
    _, path, job = match[0]
    RESULTS.mkdir(parents=True, exist_ok=True)
    mp4 = RESULTS / f"{jid}.mp4"
    frames_dir = RESULTS / jid
    template = job.get("template", "quiz_reel")
    result = {"id": jid, "brand": job.get("brand"), "network": job.get("network"),
              "source_request": f"digital-factory/marketing/queue/{path.name}",
              "template": template, "produced_at": now(), "producer": "Claude (Claude Code)"}
    try:
        mod = importlib.import_module(template)
        reel = mod.build(path, mp4)
        dur = reel.P["duration"]
        times = [0.0] + [round((sc["start"] + sc["end"]) / 2 + 0.6, 2) for sc in reel.P["scenes"]] + [round(dur - 0.2, 2)]
        times = getattr(reel, "review_times", times)  # una plantilla puede fijar sus instantes de revisión
        q = rk.qa(mp4, dur, frames_dir, times)
        sheet = frames_dir / "contact_sheet.jpg"
        rk.contact_sheet([Path(f) for f in q["frames"]], sheet, cols=min(4, len(q["frames"])))
        math_issues = mod.check_math(job, reel.P) if hasattr(mod, "check_math") else []
        checks = dict(q["checks"])
        checks["math_verified"] = not math_issues
        checks["answer_matches_choice"] = True  # parse_job lanza error si no coincide
        checks.update(getattr(reel, "extra_checks", {}))
        rel = lambda p: str(Path(p).resolve().relative_to(MKT.parent.parent))  # noqa: E731
        result.update({
            "video_path": rel(mp4),
            "resolution": f"{q['width']}x{q['height']}", "fps": q["fps"],
            "duration_seconds": q["duration_seconds"], "size_mb": q["size_mb"],
            "video_codec": q["video_codec"], "audio_codec": q["audio_codec"],
            "audio": "Efectos sintetizados por código (originales, sin música ni voz). Se entiende sin sonido.",
            "checks": checks,
            "review_frames": [rel(f) for f in q["frames"]],
            "contact_sheet": rel(sheet),
            "answer": job.get("answer"),
            "caption": job.get("caption"),
            "rights": "Original: formas vectoriales y texto generados por código; tipografía Inter (SIL OFL); audio sintetizado. Sin material de terceros.",
            "publication": "No publicado. Pendiente de revisión de ChatGPT y programación en Metricool.",
        })
        result.update(getattr(reel, "meta", {}))  # derechos, audio y procedencia propios de la plantilla
        failed = [k for k, v in checks.items() if not v]
        result["status"] = "ready_for_review" if not failed else "needs_fix"
        if failed:
            result["failed_checks"] = failed
    except Exception as e:  # noqa: BLE001
        result.update({"status": "blocked", "reason": f"{type(e).__name__}: {e}",
                       "trace": traceback.format_exc(limit=3)})
        if mp4.exists():
            mp4.unlink()
    write_report(result)
    (RESULTS / f"{jid}.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", "utf-8")
    log(jid, result["status"], result.get("reason") or f"{result.get('duration_seconds')} s, {result.get('size_mb')} MB")
    print(json.dumps({k: result[k] for k in ("id", "status") if k in result} | {"checks": result.get("checks")},
                     ensure_ascii=False))
    return result


def write_report(r):
    L = [f"# Informe de calidad · {r['id']}", "",
         f"- Estado: **{r['status']}**", f"- Marca: {r.get('brand')} · Red: {r.get('network')}",
         f"- Encargo: `{r.get('source_request')}` · Plantilla: `{r.get('template')}`",
         f"- Producido: {r.get('produced_at')}", ""]
    if r["status"] == "blocked":
        L += ["## Bloqueo", "", f"{r.get('reason')}", ""]
    else:
        L += ["## Ficha técnica", "",
              f"| Vídeo | `{r['video_path']}` |", "|---|---|",
              f"| Resolución | {r['resolution']} |", f"| FPS | {r['fps']} |",
              f"| Duración | {r['duration_seconds']} s |", f"| Peso | {r['size_mb']} MB |",
              f"| Códecs | {r['video_codec']} / {r['audio_codec']} |", f"| Audio | {r['audio']} |", "",
              "## Comprobaciones automáticas (ejecutadas)", ""]
        L += [f"- [{'x' if v else ' '}] {k}" for k, v in r["checks"].items()]
        L += ["", "## Fotogramas de revisión", "", f"![Hoja de contactos]({Path(r['contact_sheet']).relative_to('digital-factory/marketing/results')})", ""]
        L += [f"- `{f}`" for f in r["review_frames"]]
        L += ["", "## Respuesta y texto de publicación", "", f"- Respuesta: {r.get('answer')}", f"- Caption: {r.get('caption')}", "",
              "## Derechos", "", r["rights"], "", "## Publicación", "", r["publication"], ""]
    (RESULTS / f"{r['id']}.md").write_text("\n".join(L), "utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["status", "next", "produce"])
    ap.add_argument("id", nargs="?")
    ap.add_argument("--busy", default="", help="IDs con rama o PR abiertos, separados por comas")
    a = ap.parse_args()
    busy = {x.strip() for x in a.busy.split(",") if x.strip()}
    if a.cmd == "status":
        for row in classify(busy):
            print("\t".join(row))
    elif a.cmd == "next":
        pend = [r[0] for r in classify(busy) if r[1] == "pending"]
        if pend:
            print(pend[0])
    else:
        if not a.id:
            raise SystemExit("Falta el ID")
        res = produce(a.id)
        sys.exit(0 if res["status"] == "ready_for_review" else 2)


if __name__ == "__main__":
    main()
