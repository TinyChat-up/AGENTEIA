# Informe de calidad · DC-REEL-001

- Estado: **ready_for_review** (con voz)
- Marca: Didáctica Canalla · Red: TikTok (válido para Reels)
- Encargo: `digital-factory/marketing/queue/DC-REEL-001.json` · Plantilla: `worker/templates/original_mission_demo.py`
- Producido: 2026-12-16T14:25:00+00:00 · SHA-256 del MP4: `f0ea7bd30cba37320c3a1b0e71b02f08d62609ddf54bb2302d15f2ad13851b0c`

## Voz

- ElevenLabs, voz **Gloria - Warm, Charismatic & Engaging (biblioteca, es-peninsular)**, `voice_id` `HIboPuuVSCxtUQGPBv0v`, modelo `eleven_multilingual_v2`. Una sola toma de 22.94 s y 268 créditos.
- La toma se cortó por frases usando las marcas por palabra de ElevenLabs y se colocó a tempo 1,05. Las escenas empiezan con cada frase: 0.0 s, 4.09 s, 6.58 s, 9.02 s, 11.35 s, 14.9 s.
- Los subtítulos usan esas mismas marcas y la palabra que suena se ilumina en amarillo.
- Comprobado: la locución coincide palabra por palabra con `voiceover.script`; el código lo verifica y falla si no coinciden.

### Licencia (leer antes de publicar)

El propietario decidió el 16/12/2026 usar la toma del plan gratuito para Instagram («no voy a cobrar»). La cuenta nueva que conectó también es gratuita y solo le quedan 39 caracteres, insuficientes para regenerar (268).

La ayuda de ElevenLabs indica que el plan gratuito no se puede usar con fines comerciales y exige atribución con «elevenlabs.io» en el título. Promocionar un recurso de marca puede considerarse uso comercial aunque no se cobre. Recomendado: plan Starter (6 $/mes) antes de publicar, o regenerar la toma en una cuenta de pago. Incluida en el copy: «Voz: elevenlabs.io».

Fuente: https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform

## Ficha técnica

| Vídeo | `digital-factory/marketing/results/DC-REEL-001.mp4` |
|---|---|
| Resolución | 1080x1920 |
| FPS | 30.0 |
| Duración | 23.0 s (encargo: 23 s) |
| Peso | 8.76 MB |
| Códecs | h264 / aac |
| Audio | Locución ElevenLabs (Gloria, es-peninsular) por frases, a tempo 1,05, con efectos sintetizados por código unos 14 dB por debajo. Sin música. Pico -1,1 dB, media -21,3 dB. |
| Subtítulos | Integrados en imagen + `DC-REEL-001.srt` (7 frases sincronizadas con la voz) |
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
- [x] voiceover_generated
- [x] voice_matches_script_word_by_word
- [x] subtitles_synced_to_voice_timestamps

## Revisión visual y de audio

- 16 fotogramas de revisión y hoja de contactos. Sin texto cortado ni solapes. Contenido entre y=230 y y=1545, y por debajo de y=1100 nada supera x=930.
- Gancho visible desde el fotograma 0. «tres veces» suena mientras aparecen el segundo y el tercer bocadillo.
- Volumen comprobado con volumedetect y pausas entre frases comprobadas con silencedetect, que coinciden con los cambios de escena.
- Ortografía revisada: «guardad», «Misión: cambio de clase», «1.º–2.º de Primaria», signos de apertura y comillas españolas.

![Hoja de contactos](DC-REEL-001/contact_sheet.jpg)

- `digital-factory/marketing/results/DC-REEL-001/frame_00.00s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_00.50s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_01.40s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_01.43s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_03.48s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_04.96s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_06.20s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_07.43s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_08.66s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_09.84s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_11.00s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_12.59s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_14.37s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_17.74s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_21.79s.jpg`
- `digital-factory/marketing/results/DC-REEL-001/frame_22.80s.jpg`

## Contenido pedagógico

Secuencia de tres pasos del encargo (GUARDA · PREPARA · MIRA), con una instrucción por plano. No hay penalizaciones ni cuenta atrás obligatoria: el reloj aparece como «Reloj opcional» y la voz dice «Tú decides cuándo avanzar». No se atribuye eficacia demostrada.

## Limitaciones

- **Licencia de la voz**: plan gratuito, ver arriba.
- **Recurso no verificado.** No verificada. https://didactica-canalla.vercel.app/recursos/mision-cambio-de-clase/ no es accesible desde el entorno de producción (red restringida). Los paneles se marcan en pantalla como «Ilustración de uso», no como captura real.
- CTA prudente: «Descubre Misión: cambio de clase, de Didáctica Canalla». No dice gratis, descarga ni enlace en bio.

## Derechos

Original: papel, Plico, iconos, viñetas y animación generados por código; trazos manuscritos de la biblioteca aportada por el propietario (assets/blue_ink_assets.zlib.b64: multiply, countdown_1-3, check, arrow_curved, arrow_straight); tipografía Inter (SIL OFL); efectos sintetizados. Locución ElevenLabs de plan gratuito (ver voiceover.license_risk). Sin franquicias, fotos, stock, música ni datos de menores. Sin logotipo inventado: la marca aparece como texto.

## Publicación

No publicado. Pendiente de revisión de ChatGPT. Ver voiceover.license_risk antes de programar.
