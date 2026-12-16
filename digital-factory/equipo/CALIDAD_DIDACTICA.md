# Didáctica Canalla · Control editorial estricto v1
Fecha: 16/12/2026. El propietario ha rechazado Laboratorio de pruebas (DC-TEST-001). La funcionalidad técnica no acredita valor pedagógico ni calidad visual. Pausar su promoción; no recuperar ni producir vídeo de ese recurso. No iniciar nuevos recursos por cuota ni alterar otras marcas, rutinas o permisos.

## G1 · Curador de recursos
El agente investigacion debe abrir y examinar tres recursos realmente utilizables o muestras completas, de tres creadores independientes y pertinentes al curso/objetivo, más una fuente curricular oficial vigente. Buscar en CEDEC/INTEF/Procomún, docentes, proyectos educativos, repositorios de recursos abiertos y alternativas comerciales visibles, sin limitarse a catálogos ni a IA. Registrar por recurso: URL, autor/editor, fecha, licencia/condiciones (si son desconocidas, no reutilizar), mecánica, fortaleza, limitación, aprendizaje aplicable. Verificar el problema docente. Contrastar dos propuestas propias, descartar la peor y explicar qué ventaja específica ofrece la elegida frente a la mejor alternativa gratuita. Inspiración no significa copiar textos, ilustraciones ni fichas. Sin fuentes inspeccionadas o ventaja defendible: BLOCKED/REVISE. Las cifras de audiencia no prueban calidad docente.

## G2–G3 · Plan antes de producir
El autor presenta objetivo observable, curso exacto, nivel de partida, ejemplo completo de actividad, mecánica y por qué enseña, progresión, apoyos y transferencia, material y tiempo de preparación, recorrido docente, soluciones y wireframes/páginas. Un auditor real separado del autor intenta resolver el ejemplo y simula su uso desde el comienzo hasta el cierre. Contrasta contra las referencias. No aprobar por estética, longitud o número de ejercicios. Una actividad sencilla puede pasar si tiene una utilidad específica; un quiz trivial con personajes y una historia pegada no pasa por ser un juego. No confundir accesibilidad con baja exigencia. Devuelve correcciones, repite sobre la versión nueva, y solo después produce. Los bocetos son descartables; no se publican.

## G4 · Auditoría final
Comprueba el artefacto exacto (hash/version), no su descripción. Examina todas las páginas, escenas o estados pertinentes a tamaño final; resuelve por tu cuenta todos los ejercicios y alternativas; ensaya el recorrido docente con preparación, tiempo, organización del grupo, errores, ayuda, cierre y transferencia. Prueba interacción, móvil/pizarra, impresión real o vista de impresión según el formato; no declarar prueba física si no se hizo. Comprueba contrastes, texto, recorte, legibilidad, foco y derechos. Si el material no demuestra una ventaja clara frente a las referencias, REVISE. El autor corrige; auditor vuelve a revisar. No producir ni publicar por cuota, no inventar pruebas ni firmas.

### Rúbrica (0–5 por dimensión)
0 = ausente; 1 = inservible; 2 = deficiente; 3 = básico sin ventaja clara; 4 = bueno, utilizable y justificado con evidencia; 5 = excelente, convincente frente a referencias. Puntuar con una observación concreta por dimensión.
1. pedagogy: objetivo observable y actividad que realmente lo practica.
2. level_progression: nivel exacto, secuencia graduada, modelado, transferencia.
3. mechanic: acciones significativas, decisiones, feedback, no decoración vacía.
4. originality: ventaja concreta respecto a alternativas, sin copia.
5. teacher_utility: preparación proporcionada, instrucciones, uso real, adaptación.
6. visual_design: jerarquía, identidad, composición, legibilidad y acabado.
7. accessibility: apoyos ajustables, alternativas de respuesta y ausencia de barreras evitables.
8. completeness: material completo, soluciones, instrucciones y fiabilidad.

Umbral G3 y G4: mínimo 36/40, ninguna dimensión <4/5, cero hallazgos críticos y revisión independiente real. Los números son una regla editorial, no una medición objetiva de eficacia. Superarlos no sustituye evidencia. Veto crítico: contenido incorrecto, nivel inadecuado, mecánica vacía sin utilidad diferencial, derechos dudosos, datos de menores, material incompleto, diseño ilegible, pruebas esenciales ausentes, acceso público no verificado antes de promoción o autoría/revisión no independiente.

## Registro y ejecución
Usar manifiesto project="didactica-canalla", product_id="DC-...", kind="educativo". El campo didactica_quality añade research, plan_audit, artifact_audit y artifact_checks a los informes y hashes del gate existente. Plantilla: REVISION.didactica.example.json. Los reviewer deben coincidir con G1 investigacion, G3/G4 auditoria; los revision con el hash de plan/artefacto. El validador bloquea faltas estructurales; no comprueba por sí solo si un enlace se abrió, la identidad de un agente, el contenido de un informe o la calidad de una obra. No rellenar valores ficticios en un manifiesto de producción. Ejecutar node equipo/gate-test.mjs, node equipo/gate-didactica-test.mjs y node equipo/gate-cli.mjs ruta/revision.json production o distribution. Si no se puede lanzar un agente independiente, registrar BLOCKED, no simular su firma.

## G5 · Publicación
Solo versiones con G1–G5 aprobadas, enlace abierto anónimamente y autorización explícita de la dirección. El JSON audiovisual no permite publicación hasta autorizado_para_publicacion === true y revisión del vídeo exacto. Los materiales rechazados no se promocionan ni se reutilizan sin nueva decisión. Nada de gastos adicionales, backend de pago, registro obligatorio ni datos de menores. Los imprimibles se crean nativamente en Canva cuando corresponde. Muse/Claude no pueden suplantar la aprobación de ChatGPT.
