# Digital Factory — producción de vídeos

Este es un protocolo de intercambio entre ChatGPT (dirección, imágenes, guiones y publicación) y Claude Code (montaje de vídeos). El repositorio es público: solo se pueden guardar material y textos destinados a difusión pública. No guardar datos personales, tokens, archivos de productos de pago, métricas privadas ni código de otros proyectos.

## Identidad visual vigente
Para nuevos encargos OpoCulter, aplicar `digital-factory/equipo/IDENTIDAD_VISUAL.md` (15/12/2026): fondo crema, recortes cobalto, acentos coral/amarillo y trazos manuscritos reales cuando sean legibles. La plantilla azul integral es histórica; no usarla como estilo por defecto de nuevas piezas. Si la plantilla existente no permite el estilo aprobado, crear una adaptación solo con herramientas gratuitas, verificarla y presentar evidencia en PR. No repetir vídeos ya producidos, ni cambiar publicaciones programadas, sin una decisión editorial explícita. No producir nuevas imágenes de concepto de identidad.

## Trabajo de Claude Code

1. Leer las solicitudes nuevas en `digital-factory/marketing/queue/`. Procesar como máximo una por ejecución. Un archivo JSON por vídeo contiene un identificador único, marca, red, guion, respuesta comprobada, estética y texto de publicación.
2. Antes de empezar, comprobar las ramas y PR existentes y los registros de publicación en `digital-factory/marketing/results/`. No duplicar un trabajo que ya tenga MP4 o esté en curso.
3. Crear un vídeo vertical original mediante código, gráficos vectoriales, texto animado y FFmpeg u otras herramientas gratuitas que ya estén disponibles en el entorno. Utilizar solo imágenes proporcionadas o aprobadas por ChatGPT, si las hay. No generar fotografías o ilustraciones adicionales. No copiar material protegido de terceros ni usar música sin licencia. No usar servicios de vídeo, voz o APIs que impliquen costes adicionales. No exponer claves ni activar facturación. Si no hay herramientas gratuitas disponibles, registrar el bloqueo.
4. Objetivo técnico: MP4 H.264, 1080 x 1920, 30 fps, 15–25 segundos, formato y márgenes adecuados para reels, texto legible en móvil, audio opcional propio o autorizado. Sin voces artificiales si no existe un método gratuito y autorizado. Mantener el sentido incluso sin sonido.
5. Validar resolución, duración, reproducción, archivo completo y respuesta del ejercicio. Extraer al menos tres fotogramas para comprobar visualmente que no haya texto cortado ni errores. No afirmar que se hicieron pruebas que no se ejecutaron.
6. Trabajar en una rama nueva dedicada (preferiblemente `claude/video-ID` o la rama que asigne el entorno). Guardar el MP4 y una ficha JSON `digital-factory/marketing/results/ID.json` con ID, ruta del vídeo, resolución, duración, comprobaciones y estado `ready_for_review`. Si está bloqueado, guardar solo la ficha con estado `blocked` y motivo. Mantener el vídeo razonablemente pequeño (objetivo menos de 20 MB) y sin dependencias externas.
7. Crear un PR identificable hacia main con los resultados, sin fusionarlo. Si no es posible abrir PR, dejar la rama y el commit claramente identificados. No modificar código de OpoCulter, otros proyectos, configuraciones de cobro ni cuentas.
8. Claude no publica ni programa nada directamente. ChatGPT revisa el resultado, verifica que se corresponde con el guion, comprueba los medios y decide si se programa mediante Metricool. Los errores se corrigen antes de publicar.

## Criterios editoriales

- OpoCulter: oposiciones de Maestros, Lengua y Matemáticas, contenido de práctica original. La aplicación está en desarrollo; no afirmar que está en App Store, que vende suscripciones o que hay resultados de clientes sin comprobación.
- Didáctica Canalla: recursos de aula y herramientas docentes, ejemplos útiles y demostraciones.
- Nunca publicar en la cuenta personal @alexpaya_v.
- Solo promoción orgánica. Nada de anuncios pagados, seguidores artificiales, mensajes masivos o compras.
- Si falta acceso o autorización, conservar el trabajo y registrar la limitación; no intentar eludir permisos.

## Inicio

La primera solicitud de vídeo es `queue/OPO-REEL-001.json`. Este protocolo no activa por sí mismo Claude Code ni constituye una prueba de que el montaje o la publicación estén automatizados. La tarea de Claude se habilita en su propia cuenta una sola vez.


## Anexo específico para Didáctica Canalla — revisión editorial 19/12/2026

Este anexo se aplica exclusivamente a Didáctica Canalla; no modifica OpoCulter ni otras marcas. Para Didáctica Canalla prevalece sobre las referencias generales anteriores a duración, rol de publicación y producción audiovisual; no sustituye CALIDAD_DIDACTICA.md ni FLUJO.md ni concede autorización de publicación. La dirección del proyecto mantiene las autorizaciones editoriales vigentes.

- Muse investiga señales de demanda y estilos, ChatGPT diseña, ChatGPT Work fabrica tras los controles previos, un auditor independiente revisa, Claude produce vídeo y Muse distribuye únicamente packs autorizados. ChatGPT coordina y verifica las puertas; Claude no publica ni programa, y no se presume acceso a Metricool u otras redes. El registro privado configurado por la dirección, cuando esté activado, será la referencia de estado del producto, pack y distribución. No copiar información interna en este repo público.
- Antes de renderizar, verificar marca, autorización expresa para render del encargo, versión exacta y URL anónima del recurso, G1–G4 aprobados con auditoría independiente real y ausencia de veto, rechazo o duplicado. Si falta acceso o evidencia, bloquear. Máximo un encargo válido por ejecución. Un archivo queued o un PR abierto no concede permiso. DC-TEST-001 y DC-REEL-001 son encargos rechazados: no producir ni republicar sin nueva decisión explícita.
- Juegos de mesa digitales y videojuegos originales: comprender reglas, turnos, decisiones y cierre jugando o recorriendo la actividad real. Mostrar funciones existentes, con capturas comprobadas de la versión exacta o recreaciones claramente identificadas. No inventar aprendizaje, pantallas, métricas o testimonios. Variar estética y narrativa de acuerdo con el encargo y derechos de terceros; no copiar franquicias ni repetir plantillas rechazadas.
- MP4 H.264 + AAC, 1080×1920, 30 fps, referencia 20–35 s según concepto, gancho en 0–2 s, subtítulos quemados legibles y CTA verificado. Voz sintética solo si autorizada para ese encargo, licencia comercial y cuota incluida verificadas sin costes adicionales; no reutilizar voces rechazadas. Nada de credenciales, IDs internos de cuenta, capturas de estadísticas privadas ni informes de investigación privados en este repositorio público. Si falta voz autorizada, entregar borrador o bloqueo, no un final aprobado.
- Decodificación completa, ffprobe, fotogramas cada dos segundos y cambios de escena, revisión de audio/sincronía/legibilidad/derechos, autoevaluación documentada >=90/100 y todas dimensiones >=8/10. Por debajo, needs_revision; si falta prueba crítica, blocked. La autoevaluación nunca sustituye auditoría independiente. Entrega MP4, fuente, guion/storyboard, evidencias y ficha de resultados por PR sin fusionar. ready_for_review no equivale a aprobación; la ficha inicial debe incluir autorizado_para_publicacion: false.
- Distribuir solo después de G5, verificación del pack completo y autorización explícita vigente de la dirección para la versión exacta y la cuenta autorizada. Muse comprueba estado y duplicados antes y después; si falla un requisito o hay conflicto, no publicar. No programar por cuota, no republicar automáticamente una pieza desaparecida, no modificar publicaciones anteriores ni otras marcas. Sin gastos adicionales.
