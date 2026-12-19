# DC-REEL-MR-MATE-001 · Mismo Reto (matemáticas) · Didáctica Canalla

Estado: **ready_for_review** · Publicación: **no autorizada** · 31,6 s · 1080×1920 · 30 fps · voz Lucía (ElevenLabs eleven_v4)

Encargo autorizado por Alejandro el 19/12/2026 en el hilo del proyecto. Base editorial: borrador DC-REEL-20261217-1925 e informe Muse DC-MUSE-20261217-1919 (repo privado), adaptados al brief V3: sin dilema A/B y sin reutilizar plantillas, personaje ni voz de los reels rechazados.

## 1. El recurso (estudiado antes del guion)
- **Qué es:** cuatro problemas de Primaria (suma, resta, multiplicación, reparto) con el mismo enunciado y las mismas cantidades para toda la clase. Cada alumno elige el apoyo: *Modelo de datos*, *Guía de resolución* o *Espacio libre*. Hay un único solucionario para quien acompaña.
- **Comprobado jugando** sobre el código de producción (main 1e557d4) con Playwright. Escribí 18 en el reto 1 con el modelo de datos, cambié a guía y a espacio libre y la respuesta seguía ahí. Al pulsar «Comprobar» salió «Correcto. Explica cómo lo has comprobado.» y el contador pasó a 1 de 4. Soluciones: 18, 2, 15 y 4.
- **Límites que el vídeo respeta:** es una muestra gratuita en fase de prueba, sin eficacia evaluada. El vídeo no promete mejora ni que el apoyo sea privado; solo enseña lo que hace la página.
- **No comprobado:** la URL pública no se pudo abrir porque el proxy del contenedor bloquea didacticacanalla0.vercel.app.

## 2. Deseo de uso
- **¿Por qué se detendría un profe?** Se nombra a su público en el primer segundo («Profe de Primaria») y caen tres montones de fichas: el trabajo extra que ya conoce.
- **¿Qué situación reconoce?** Un alumno pregunta en voz alta «¿Por qué la mía es la fácil?».
- **¿Qué sorprende?** Que el reto sea el mismo para todos: cambia la ayuda, no el problema, y la respuesta no se pierde al cambiar de apoyo.
- **¿Qué entiende viendo el vídeo?** Los tres apoyos reales, el recorrido de un alumno y el solucionario único.
- **¿Por qué lo guardaría o compartiría?** Por la frase «El apoyo no debería señalar a nadie» y porque le ahorra preparar tres fichas.
- **¿Qué le lleva a la plataforma?** Que son cuatro retos gratis, listos para usar.

## 3. Guion definitivo (voz)
> Profe de Primaria: tres fichas distintas para el mismo problema… y aun así alguien pregunta: «¿Por qué la mía es la fácil?». El apoyo no debería señalar a nadie. ¿Y si toda la clase tuviera el mismo reto? Mismos problemas, mismas cantidades. Cada alumno elige su ayuda: modelo de datos, guía de resolución o espacio libre. Y puede cambiarla sin perder su respuesta. Tú corriges con un solo solucionario. Cambia la ayuda, no el reto. Cuatro retos gratis, enlace en el perfil.

En el texto de la voz se usaron las etiquetas [exasperated], [curious] y [mischievously]. No aparecen ni en los subtítulos ni en el SRT.

## 4. Storyboard (tiempos reales de la voz)
| Tiempo | Imagen | Audio |
|---|---|---|
| 0–1,5 s | Titular «PROFE DE PRIMARIA», mesa y profe (criatura cobalto original) | Profe de Primaria |
| 1,5–4,1 s | Caen fichas A, B y C (golpe de cámara en cada una); nota manuscrita «…para el mismo problema»; el profe suda | golpes de papel |
| 4,2–7,8 s | Viñeta: tres alumnos-criatura; el triángulo tiene la ficha con sello «FÁCIL»; bocadillo «¿Por qué la mía es la fácil?» con zoom; los otros dos miran | pop del bocadillo |
| 7,8–10,3 s | Tipografía: «El apoyo no debería SEÑALAR a nadie», subrayado amarillo; dedo que señala, tachado | trazo |
| 10,3–15,5 s | Las tres fichas vuelan y se alinean como el mismo RETO 1; se resaltan 12 y 6 en las tres; etiqueta «Mismos números · mismo solucionario» | barrido |
| 15,5–20,9 s | **Captura real**: selector de apoyos (toques en cada opción) y tarjeta del reto 1: modelo de datos con 18 escrito → guía → espacio libre | clics |
| 20,9–23,5 s | **Captura real**: el 18 sigue en el campo (círculo y «¡el 18 sigue ahí!»); «Comprobar» → «Correcto» | clic |
| 23,5–26 s | **Captura real** del solucionario con cuatro marcas | rasgueo de bolígrafo |
| 26–31,6 s | Fondo cobalto: «Cambia la ayuda, no el reto.»; los tres alumnos saltan; «4 retos gratis · enlace en el perfil» | sello |

## 5. Dirección artística y animación
Viñeta con golpes de cámara y tinta viva: trazo con «hervido» de tinta (SVG feTurbulence cambiado cada 0,1 s), papel crema con grano, azul cobalto y ultramar, acentos coral y amarillo, Anton para los titulares y Caveat para las notas manuscritas. Los personajes son criaturas geométricas originales (círculo, cuadrado y triángulo para el alumnado, rectángulo cobalto para el profe). No hay nombres ni alumnado real. Cada movimiento de cámara coincide con una palabra clave de la voz. La demostración del recurso usa capturas reales, no recreaciones de la interfaz.

## 6. Control de calidad
Comprobaciones hechas: ffprobe (1080×1920, 30 fps, 948 fotogramas, 31,6 s, H.264 + AAC); decodificación completa con `ffmpeg -f null` sin errores; 26 fotogramas revisados a lo largo de todo el vídeo (hoja de contactos en `DC-REEL-MR-MATE-001/contact_sheet.jpg`); sonoridad −15,4 LUFS y pico −1,3 dBFS; silencios del audio final alineados con la toma original; operaciones revisadas contra el solucionario.

| Dimensión | Nota | Observación |
|---|---|---|
| Gancho | 8 | Público nombrado en 0,1 s y caída de fichas en 1,5 s. El conflicto («la fácil») no llega hasta los 6 s. |
| Originalidad | 8 | Personajes y estética propios, sin plantilla anterior. Las criaturas son sencillas. |
| Claridad narrativa | 9 | Problema → principio → solución → demostración → cierre, sin escenas de relleno. |
| Calidad artística | 8 | Paleta e identidad coherentes. El tercio inferior queda vacío por la zona segura y las ilustraciones son planas. |
| Animación | 8 | Golpes de cámara motivados y transiciones limpias. La demo es un cambio de capturas, no una grabación de pantalla. |
| Voz y sonido | 8 | Lucía suena natural, con buen ritmo. Los efectos son sintéticos y básicos, sin música. |
| Legibilidad | 8 | Subtítulos de 58 px con contraste alto. El texto de las capturas reales es pequeño (unos 20–25 px). |
| Demostración del recurso | 9 | Se ven los tres apoyos, la respuesta que se conserva, la comprobación y el solucionario, todo real. |
| Interés para profesores | 9 | Situación de aula reconocible y ahorro de trabajo concreto. |
| Intención de uso | 9 | CTA claro con «gratis». Depende de que el enlace del perfil exista. |
| **Total** | **84/100** | No llega al umbral orientativo de 90, aunque ninguna dimensión baja de 8. |

Mejoras para llegar a 90 si se pide revisión: grabar la interacción con el cursor en lugar de cambiar capturas, adelantar el bocadillo «la fácil» a los primeros 2 s, ampliar las capturas y añadir una cama sonora con licencia.

## 7. Pendiente antes de publicar
1. Abrir la URL pública de forma anónima y confirmar que coincide con las capturas (G5).
2. Confirmar que el perfil enlaza al recurso, porque el vídeo dice «enlace en el perfil». Si no, hay que cambiar el CTA y regenerar el final de la voz.
3. Auditoría G1–G4 de `equipo/CALIDAD_DIDACTICA.md` para Mismo Reto (sin revisión independiente registrada).
4. Autorización de publicación de Alejandro. Claude no publica ni programa nada.

## 8. Pie de publicación
> ¿Tres fichas distintas para un mismo problema… y aun así alguien se siente señalado? 🙃
> Prueba «Mismo Reto»: cuatro problemas de Primaria con las mismas cantidades para toda la clase y tres apoyos que cada alumno elige y cambia sin perder su respuesta (modelo de datos, guía de resolución o espacio libre). Un solo solucionario para ti.
> Cambia la ayuda, no el reto. Muestra gratuita, sin registro. Enlace en el perfil.
> #DidácticaCanalla #MaestrosDePrimaria #Matemáticas #ResoluciónDeProblemas #Inclusión #AtenciónALaDiversidad #RecursosEducativos

**Comentario fijado:** ¿Qué te resulta más útil en clase: un reto común con apoyos o fichas distintas por grupos? Te leemos (sin nombres de alumnos, por favor).

## 9. Historia o carrusel
Recomiendo una **historia** de tres pantallas: (1) portada del reel con la viñeta «¿Por qué la mía es la fácil?»; (2) captura real del selector de apoyos con la encuesta «¿Mismo reto con apoyos o fichas distintas?»; (3) sticker de enlace al recurso, que solo se añade cuando la URL pública esté verificada. Un carrusel aportaría menos: la idea se entiende mejor en movimiento (la respuesta que no se pierde).

## 10. Referencias
- Muse DC-MUSE-20261217-1919 (repo privado): recomienda escena con personaje, golpes cada 1,5–2 s y el recurso en el último tercio. Se ha seguido, adelantando la demo a los 15 s porque el recurso es interactivo.
- Referencias públicas citadas por Muse, solo como formato y sin copiar nada: juego de matemáticas para pizarra de @elmaestrojj (instagram.com/reel/DgJC12Bxg70) y material impreso de repaso de @psico_mporienta (instagram.com/reel/DgfS5wShtLd).
- Muse proponía unos apoyos (recta numérica, ejemplo resuelto) que **no existen** en el recurso. El vídeo usa los tres apoyos reales.

## 11. Fuente y reproducción
`DC-REEL-MR-MATE-001/source/`: `reel.html` (animación con `render(t)`), `shoot.js` (fotogramas con Playwright; escribe en /tmp/mr), `cap.js` (capturas del recurso servido en localhost desde el repo DedacticaCanalla), `cover.js`, `sfx.py` (efectos sintetizados) y `fonts/` (Anton y Caveat, SIL OFL, licencia incluida). Montaje: `ffmpeg -framerate 30 -i f%04d.jpg -i mix.wav -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac`. Mezcla: voz normalizada a −15 LUFS con loudnorm y efectos a 0,55.
