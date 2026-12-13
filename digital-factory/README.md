# Digital Factory · Arranque del negocio

Base operativa iniciada el **13 de diciembre de 2026**. El objetivo es probar una oferta digital, conseguir la primera venta verificable y automatizar las tareas repetidas que resulten útiles. El nombre es provisional.

## Empezar por aquí

| Área | Documento o resultado |
|---|---|
| Qué vendemos y cómo lo probamos | [Operación inicial](company/OPERACION.md) |
| Por qué hemos elegido la primera oferta | [Comparación comercial de tres alternativas](company/PRIMERA_OFERTA.md) |
| Muestra que puede compartirse | [Petición de cliente: primera ficha](company/MUESTRA_GRATUITA.md) |
| Primera búsqueda real | [Informe de 20 repositorios](reports/research-latest.md) |
| Investigación recurrente | [Ejecuciones de GitHub Actions](https://github.com/TinyChat-up/AGENTEIA/actions/workflows/digital-factory-research.yml) |
| Costes y fuentes | [Fuentes y límites](docs/FUENTES_Y_LIMITES.md) |
| Qué se ha comprobado | [Verificación](docs/VERIFICACION.md) |

## Primera oferta

**Solicitud Clara:** kit descargable para convertir una petición de cliente en preguntas, respuesta, alcance, presupuesto y seguimiento. Incluye ocho flujos conectados, plantillas editables y un ejemplo ficticio completo. El precio propuesto de **19 €** es una hipótesis para probar, no un precio validado por compradores.

El PDF y los archivos completos se entregan al titular por separado. Aquí se publica una muestra y la documentación de arranque. La tienda, el cobro y la entrega al comprador están pendientes de configurar. No hay ventas registradas para este proyecto.

## Qué hace la automatización

El rastreador consulta cuatro búsquedas acotadas en GitHub: CSV, PDF, productividad Swift y nonogramas. Revisa metadatos de mantenimiento y el archivo de licencia de hasta 20 resultados. Produce un informe con candidatos técnicos y descartes. No evalúa por sí solo si un negocio será rentable, si necesita backend, si sirve para iPhone o si todos sus recursos pueden reutilizarse comercialmente.

El workflow está configurado para ejecutarse al cambiar esta carpeta, mediante el botón **Run workflow** y de lunes a viernes a las **08:17 UTC** —09:17 en Madrid en invierno y 10:17 en verano—. Los resultados nuevos aparecen en el resumen de cada ejecución de Actions. Los archivos de `reports/` conservan la primera investigación como evidencia; no se actualizan automáticamente por commit.

La ejecución usa un runner estándar de un repositorio público, Python sin dependencias externas y el token temporal de GitHub con permiso de lectura. No depende del Mac. GitHub puede retrasar o suspender ejecuciones según sus reglas; véanse las [fuentes](docs/FUENTES_Y_LIMITES.md). Si el repositorio pasa a privado, el trabajo se omite para revisar antes el presupuesto.

## Decisiones que siguen requiriendo trabajo

1. Revisar la utilidad, dependencias, licencias y encaje comercial de un candidato antes de reutilizarlo.
2. Terminar la configuración de tienda y cobro del titular y probar la descarga después de una compra.
3. Mostrar la muestra y la oferta a personas del público objetivo, con un canal autorizado.
4. Registrar únicamente compras, comisiones y costes comprobados. Los datos personales de clientes se conservan fuera de este repositorio público.

La IA ayuda durante las sesiones de trabajo. No hay un agente permanente de IA, publicaciones en redes, anuncios o cuentas comerciales conectados a este workflow.

## Uso técnico opcional

No hace falta instalar nada en el Mac para utilizar la ejecución de GitHub. Para reproducir la búsqueda en otro equipo con Python 3.9 o posterior:

```bash
cd digital-factory
python3 -m unittest discover -s tests -v
python3 scripts/research.py scan --config config/research.json --output .run-reports
```

El token de GitHub es opcional para una prueba local y nunca debe escribirse en archivos del repositorio. La configuración de búsquedas está en [research.json](config/research.json) y el estado comercial inicial en [business.json](config/business.json).
