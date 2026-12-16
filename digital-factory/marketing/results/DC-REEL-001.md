# Informe de calidad · DC-REEL-001

- Estado: **blocked_voice** (montaje mudo subtitulado listo para revisión; la versión con voz está bloqueada)
- Marca: Didáctica Canalla · Red: TikTok (válido para Reels)
- Encargo: `digital-factory/marketing/queue/DC-REEL-001.json` · Plantilla nueva: `worker/templates/original_mission_demo.py`
- Producido: 2026-12-16T13:54:50+00:00 · SHA-256 del MP4: `52c06b38aea57b1231e0ef28d27caeed59653435f7549e69a6e53de21556a097`

## Bloqueo de voz (causa exacta)

Voz no generada: la cuenta de ElevenLabs conectada está en plan gratuito (tier 'free', comprobado con account_get_usage el 16/12/2026). Según la ayuda oficial de ElevenLabs, 'The free plan does not include a commercial license and cannot be used for any commercial purpose' y exige atribución. Además quedaban 328 de 10.000 caracteres del mes. Sin licencia comercial no se puede usar en promoción de Didáctica Canalla con presupuesto 0 €. No se generó audio ni se activó facturación.

Fuente: https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform

Propuesta de voz de marca para cuando exista licencia comercial: **Gloria - Warm, Charismatic & Engaging (biblioteca, es-peninsular)**, `voice_id` `HIboPuuVSCxtUQGPBv0v`, modelo `eleven_multilingual_v2`. Alternativa masculina: `KU1CYCFsZtASTp1xujHS (Daniel – Young & Incredibly Natural, es-peninsular)`. No se ha generado ninguna toma.

Para desbloquear: Plan de pago con licencia comercial ya contratado por el propietario (no contratar desde aquí) y créditos suficientes; después, regenerar solo la locución y remezclar con este mismo montaje y SRT. El SRT ya contiene el guion de locución literal, así que solo habrá que reajustar tiempos si la toma real dura distinto.

## Ficha técnica

| Vídeo | `digital-factory/marketing/results/DC-REEL-001.mp4` |
|---|---|
| Resolución | 1080x1920 |
| FPS | 30.0 |
| Duración | 23.0 s (encargo: 23 s) |
| Peso | 8.4 MB |
| Códecs | h264 / aac |
| Audio | Efectos breves sintetizados por código (pops, barridos, campanillas), originales y a bajo volumen. Sin música ni voz. Se entiende sin sonido. mean -25.1 dB, pico -3.7 dB. |
| Subtítulos | Integrados en imagen + `DC-REEL-001.srt` (7 frases) |
| Portada | `DC-REEL-001.jpg` (1080×1920) |

## Comprobaciones automáticas (ejecutadas)

- [x] codec_h264
- [x] resolution_1080x1920
- [x] fps_30
- [x] pix_fmt_yuv420p
- [x] duration_ok
- [x] decodes_without_errors
- [x] size_under_20mb
- [x] faststart_moov_first
- [x] audio_track
- [ ] voiceover_generated

## Revisión visual (hecha sobre fotogramas reales del MP4)

- 16 fotogramas de revisión y hoja de contactos, más 5 fotogramas de transición (2,85 / 6,95 / 10,95 / 14,95 / 18,95 s).
- Gancho visible desde el fotograma 0: primer bocadillo, material escolar y subtítulo de pregunta.
- Sin texto cortado ni solapes. Contenido entre y=230 y y=1545; por debajo de y=1100 nada supera x=930 (botones de TikTok/Reels).
- Ortografía revisada: «guardad», «Misión: cambio de clase», «1.º–2.º de Primaria», signos de apertura y comillas españolas.
- Corregido antes de entregar: un trazo parásito que unía el texto del bocadillo con la pegatina «×1», subtítulo invisible en el fotograma 0, viuda «vez.» en el subtítulo 2, reloj manuscrito poco reconocible (sustituido por un reloj trazado), y Plico tapando texto en el cierre.

![Hoja de contactos](DC-REEL-001/contact_sheet.jpg)

- `digital-factory/marketing/results/DC-REEL-001/frame_00.00s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_00.50s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_01.40s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_02.60s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_03.40s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_05.00s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_06.60s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_07.60s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_09.60s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_11.60s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_13.60s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_15.60s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_17.60s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_19.80s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_21.60s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_22.80s.jpg`

## Contenido pedagógico

Secuencia de tres pasos del encargo (GUARDA · PREPARA · MIRA), una instrucción por plano. Sin penalizaciones, sin cuenta atrás obligatoria: el reloj aparece marcado como «Reloj opcional» y el cierre dice que el docente decide cuándo avanzar. No se atribuye eficacia demostrada.

## Limitaciones

- **Recurso no verificado.** No verificada. https://didactica-canalla.vercel.app/recursos/mision-cambio-de-clase/ no es accesible desde el entorno de producción (red restringida). Los paneles se marcan en pantalla como «Ilustración de uso», no como captura real.
- CTA prudente: «Descubre Misión: cambio de clase, de Didáctica Canalla». No dice gratis, descarga ni enlace en bio hasta que ChatGPT verifique el destino.
- Sin voz (ver bloqueo). Los efectos son opcionales y el vídeo se entiende en silencio.
- El estado `blocked_voice` no está en la lista de `run_queue.py`; la rama y el PR abiertos evitan que se vuelva a producir. Si ChatGPT aprueba el montaje mudo, puede cambiar el estado a `approved`.

## Derechos

Original: papel, Plico, iconos, viñetas y animación generados por código; trazos manuscritos de la biblioteca aportada por el propietario (assets/blue_ink_assets.zlib.b64: multiply, countdown_1-3, check, arrow_curved, arrow_straight); tipografía Inter (SIL OFL); efectos sintetizados. Sin franquicias, fotos, stock, música, voces ni datos de menores. Sin logotipo inventado: la marca aparece como texto.

## Publicación

No publicado. Pendiente de revisión de ChatGPT. No programar la versión con voz hasta desbloquear la licencia.
