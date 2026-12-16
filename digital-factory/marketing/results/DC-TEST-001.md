# Informe · DC-TEST-001 · Didáctica Canalla

**Estado:** `ready_for_review` · **No publicado ni autorizado.** Prueba de flujo, fuera de la automatización diaria.

## Encargo
- `queue/DC-TEST-001.json` no existe en `main` ni en ninguna rama. Se produjo con el mensaje de Alejandro del 16/12/2026 como encargo.
- Recurso elegido: **Misión: cambio de clase**, el único recurso de Didáctica Canalla confirmado en el repo (`queue/DC-REEL-001.json`). DC-REEL-001 era una demo del recurso; este reel es una escena de aula con personaje y no repite el montaje.

## Resultado técnico (medido con ffprobe/ffmpeg)
| Comprobación | Valor |
|---|---|
| Vídeo | H.264, 1080×1920, 30 fps, yuv420p, faststart |
| Duración | 29,0 s |
| Tamaño | 12,19 MB |
| Audio | AAC 192k, 48 kHz · −15,1 LUFS integrados, pico −0,9 dBFS |
| Decodificación completa | Sin errores (`ffmpeg -f null`) |
| SHA-256 | `ccbe3464a87eb67019a96d1a00dfac8fa71b5a749238a4513abd5fc8e0c80505` |

## Encargo punto por punto
| Pedido | Cómo se cumple |
|---|---|
| Personaje en aula, problema visible en el fotograma 0 | Tizo agobiado, niños saltando, aviones de papel, material de Mates por las mesas |
| Gancho oído y leído con «profe de Primaria» en 2 s | Voz 0,20–1,42 s; titular y subtítulo desde el fotograma 0 |
| Frase compartible | «No es que no escuchen: son 3 órdenes a la vez» (12,2–15,9 s y portada) |
| Golpe visual cada 1,5–2 s | 27 golpes: cortes, zoom, saltos, sellos ×1 ×2 ×3, bocadillos, ¡BUM!, tarjetas. Hueco máximo 1,99 s |
| Recurso solo en el último tercio | Entra a 19,36 s, el 66,8 % (el último tercio empieza en 19,33 s). Antes no se nombra |
| Dilema final para profes | A «Espero a todos» / B «Arranco ya», en voz y en pantalla |
| Ruta al recurso gratis | «Es gratis: enlace en el perfil» + «Perfil ➜ enlace ➜ Misión: cambio de clase» |

## Guion y tiempos
| Tramo | s | Voz |
|---|---|---|
| Gancho | 0–2,4 | Profe de Primaria, ¿te suena? |
| Problema | 2,4–5,7 | Lunes, 9:40: de Mates a Lengua. |
| Lo de siempre | 5,7–12,2 | «Guardad y sacad el libro». Una vez. Dos. Tres. Y Lucas, con la regla de espada. |
| Frase compartible | 12,2–15,9 | No es que no escuchen: son tres órdenes a la vez. |
| Contraste (pantalla partida) | 15,9–19,4 | Así que cambié: una orden cada vez. |
| Recurso en la pizarra | 19,4–23,3 | Misión: cambio de clase. Guarda, prepara, mira. |
| Dilema | 23,3–25,6 | ¿Esperas a todos o arrancas ya? |
| Ruta | 25,6–29,0 | Es gratis: enlace en el perfil. |

## Voz
- ElevenLabs, voz Gloria (`HIboPuuVSCxtUQGPBv0v`, es-peninsular), modelo `eleven_multilingual_v2`, la misma que DC-REEL-001.
- **Licencia comprobada:** `account_get_usage` el 16/12/2026 a las 19:38 UTC indicó plan **Starter**, activo, con 30.060 caracteres. El plan de pago permite uso comercial en Instagram y no exige atribución.
- Créditos usados: 488, dentro del plan, con 0 € extra. La 1.ª toma (44 s) se descartó por larga. El vídeo usa la 2.ª toma (frases 1–8) y la 3.ª (frases 9–12): el cierre se generó aparte, más corto, para que el recurso cayera en el último tercio sin pasar de 30 s.
- Edición: pausas recortadas a unos 0,15 s y tempo 1,035 / 1,10 sin cambiar el tono. Subtítulos ajustados a las marcas por palabra que devuelve ElevenLabs (`DC-TEST-001/voice/voice.json`).

## Revisión visual
- Hoja de contactos con 27 instantes (`DC-TEST-001/contact_sheet.jpg`); se guardan 14 fotogramas sueltos.
- Corregido durante la revisión: el zoom invadía el titular (ahora el plano se recorta en su caja), las tildes de «ÓRDENES» quedaban cortadas en la pizarra, y la etiqueta «Ilustración de uso» quedaba tapada por Tizo.
- Tizo se ha comprobado con la biblia: visera siempre a la izquierda (nunca en espejo), ojos y mejillas simétricos, brazos unidos, nada flotando. Fondo claro, sin contorno de pegatina.
- Subtítulos en la franja 1420–1500 px y titulares en 150–330 px. En la pantalla partida, los subtítulos van sobre la línea divisoria.

## Limitaciones y pendientes para quien revise
1. **Recurso no verificado desde aquí:** con la red restringida no se puede abrir la web ni el repo de Didáctica Canalla. Las tarjetas de la pizarra son una ilustración propia, rotulada «Ilustración de uso», no capturas. Antes de programar, confirmad que el enlace del perfil lleva a Misión: cambio de clase y que es gratis.
2. Frente a la skill: la voz es Gloria (la de DC-REEL-001) y no Jaime, y no hay fotogramas reales del recurso por el punto 1.
3. La identidad de Didáctica Canalla en `IDENTIDAD_VISUAL.md` habla de la familia crema/cobalto para A4. Este reel usa la paleta de la skill de reels con Tizo (crema, tinta, rojo, amarillo). Si se quiere cobalto también en reels, hay que decidirlo.

## Derechos
Tizo y el aula son vectores originales de la marca. Tipografías Anton e Inter (SIL OFL). Efectos y música generados por código. Niños de espaldas y sin rasgos; «Lucas» es un nombre ficticio. Sin stock, fotos, música de terceros ni datos de menores.
