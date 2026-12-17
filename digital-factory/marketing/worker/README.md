# Trabajador de vídeo de Claude

Complemento técnico de [`../CLAUDE_VIDEO_WORKER.md`](../CLAUDE_VIDEO_WORKER.md), que sigue siendo el protocolo que manda. Aquí está el motor que convierte un encargo de `queue/` en un MP4 revisado dentro de `results/`.

## Piezas

| Archivo | Función |
|---|---|
| `reelkit.py` | Lienzo 1080×1920, tipografías Inter (SIL OFL), animaciones, efectos de audio sintetizados, codificación H.264 y control de calidad con ffprobe, decodificación completa, fotogramas y hoja de contactos |
| `brands.json` | Paletas por marca: OpoCulter, Didáctica Canalla y una por defecto |
| `templates/quiz_reel.py` | Plantilla de reto: gancho, pregunta con opciones, cuenta atrás, explicación con apoyo visual y respuesta con CTA. Verifica la aritmética del guion y que la opción correcta coincida con la respuesta |
| `templates/blue_notebook.py` | Estilo obligatorio «Cuaderno azul» ([`../BLUE_NOTEBOOK_STYLE.md`](../BLUE_NOTEBOOK_STYLE.md)): papel azul, bolígrafo marfil y trazos revelados por distancia. El cuaderno, la letra (`Hand`) y el boli son reutilizables; el guion de escenas (`_write_script`) cubre de momento el perímetro de un rectángulo |
| `templates/original_mission_demo.py` | Reel de rutina de aula de Didáctica Canalla: tira de papel crema con paneo y empuje de cámara, criatura Plico, tarjetas de misión, viñetas «Ilustración de uso», trazos manuscritos revelados, subtítulos integrados desde `voiceover.script`, SRT y portada |
| `run_queue.py` | `status`, `next` y `produce ID`: detecta pendientes, renderiza, revisa y escribe `results/ID.json`, `ID.md`, `ID/` (fotogramas) y `LOG.csv` |

Requisitos, todos gratuitos: Python 3, `pip install cairocffi numpy` y FFmpeg.

```bash
cd digital-factory/marketing/worker
python3 run_queue.py status
python3 run_queue.py produce OPO-REEL-001
```

## Campos opcionales del encargo

`template` (por defecto `quiz_reel`; para reels nuevos de OpoCulter, `blue_notebook`), `hook_chip`, `series_label`, `recap`, `tip`, `cta`, `retry: true` (para reintentar un encargo `blocked`). Si un encargo no encaja en ninguna plantilla, la tarea diaria crea una nueva en `templates/` reutilizando `reelkit`. Si no puede, deja la ficha en `blocked` con el motivo.

## Estados de `results/ID.json`

`ready_for_review` (MP4 válido, esperando a ChatGPT) · `needs_fix` (alguna comprobación falló; no se abre PR) · `blocked` (sin MP4, con el motivo) · ChatGPT puede cambiarlo después a `approved`, `scheduled` o `published`. Un encargo con ficha en cualquiera de esos estados, o con rama `claude/video-ID` o PR abierto, no se vuelve a producir.

## Cómo recupera ChatGPT el vídeo

En el PR `claude/video-ID`, o mediante la URL directa (pública, porque el repositorio es público):
`https://raw.githubusercontent.com/TinyChat-up/AGENTEIA/claude/video-ID/digital-factory/marketing/results/ID.mp4`
Una vez fusionado el PR, la misma ruta funciona con `main` en lugar de la rama.
