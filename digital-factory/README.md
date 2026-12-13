# Digital Factory · Arranque del negocio

Base operativa iniciada el **13 de diciembre de 2026**. El objetivo es probar una oferta digital, conseguir la primera venta verificable y automatizar las tareas repetidas que resulten útiles. El nombre es provisional.

## Empezar por aquí

| Área | Documento o resultado |
|---|---|
| Qué vendemos y cómo lo probamos | [Operación inicial](company/OPERACION.md) |
| Configuración real de tienda y pagos | [Estado de la tienda al 13 de diciembre](docs/ESTADO_TIENDA.md) |
| Por qué hemos elegido la primera oferta | [Comparación comercial de tres alternativas](company/PRIMERA_OFERTA.md) |
| Muestra que puede compartirse | [Petición de cliente: primera ficha](company/MUESTRA_GRATUITA.md) |
| Primera búsqueda real | [Informe de 20 repositorios](reports/research-latest.md) |
| Investigación recurrente | [Ejecuciones de GitHub Actions](https://github.com/TinyChat-up/AGENTEIA/actions/workflows/digital-factory-research.yml) |
| Costes y fuentes | [Fuentes y límites](docs/FUENTES_Y_LIMITES.md) |
| Qué se ha comprobado | [Verificación](docs/VERIFICACION.md) |

## Primera oferta

**Solicitud Clara:** kit descargable para convertir una petición de cliente en preguntas, respuesta, alcance, presupuesto y seguimiento. Incluye ocho flujos conectados, plantillas editables y un ejemplo ficticio completo. Se ha guardado un precio de **19 € de pago único**, con impuestos incluidos en la configuración de Payhip. Sigue siendo un precio experimental, sin validación de compradores.

La tienda Payhip ya es accesible y muestra el nombre **Poketeam**, con idioma Spanish. El producto está guardado como **Invisible (privado)**, con ZIP de aproximadamente 87 KB, portada y muestra PDF de dos páginas. Su identificador es `YFXl3`; la [URL del producto](https://payhip.com/b/YFXl3) se registra como referencia y todavía no es un enlace de compra público operativo. Los archivos completos de pago se mantienen fuera de este repositorio.

El plan seleccionado es **Free Forever: 0 € al mes y 5 % por venta**, más las comisiones del procesador. Stripe está elegido, pero su conexión a Payhip no ha terminado: queda pendiente la autenticación de acceso. Apple Pay no está verificado en checkout. Se han guardado el recibo en español, la gestión de IVA UE/UK y una pregunta Legal de acceso inmediato aplicada solo a este producto; estos ajustes no acreditan un cumplimiento jurídico completo. La identidad legal y la situación fiscal del vendedor siguen pendientes de confirmar. No hay ventas ni una prueba de entrega posterior al pago. El detalle se conserva en [Estado de la tienda](docs/ESTADO_TIENDA.md).

## Qué hace la automatización

El rastreador consulta cuatro búsquedas acotadas en GitHub: CSV, PDF, productividad Swift y nonogramas. Revisa metadatos de mantenimiento y el archivo de licencia de hasta 20 resultados. Produce un informe con candidatos técnicos y descartes. No evalúa por sí solo si un negocio será rentable, si necesita backend, si sirve para iPhone o si todos sus recursos pueden reutilizarse comercialmente.

El workflow está configurado para ejecutarse al cambiar esta carpeta, mediante el botón **Run workflow** y de lunes a viernes a las **08:17 UTC** —09:17 en Madrid en invierno y 10:17 en verano—. Los resultados nuevos aparecen en el resumen de cada ejecución de Actions. Los archivos de `reports/` conservan la primera investigación como evidencia; no se actualizan automáticamente por commit.

La ejecución usa un runner estándar de un repositorio público, Python sin dependencias externas y el token temporal de GitHub con permiso de lectura. No depende del Mac. GitHub puede retrasar o suspender ejecuciones según sus reglas; véanse las [fuentes](docs/FUENTES_Y_LIMITES.md). Si el repositorio pasa a privado, el trabajo se omite para revisar antes el presupuesto.

## Decisiones que siguen requiriendo trabajo

1. Revisar la utilidad, dependencias, licencias y encaje comercial de un candidato antes de reutilizarlo.
2. Completar la autenticación de acceso y la conexión de Stripe, confirmar identidad legal y fiscalidad, y verificar pago y entrega mediante el procedimiento admitido por las plataformas antes de dar el proceso por operativo.
3. Mostrar la muestra y la oferta a personas del público objetivo, con un canal autorizado.
4. Registrar únicamente compras, comisiones y costes comprobados. Los datos personales de clientes se conservan fuera de este repositorio público.

La IA ayuda durante las sesiones de trabajo. Payhip se prepara por separado; este workflow de investigación no gestiona la tienda. No hay un agente permanente de IA, publicaciones en redes ni anuncios conectados al workflow.

## Uso técnico opcional

No hace falta instalar nada en el Mac para utilizar la ejecución de GitHub. Para reproducir la búsqueda en otro equipo con Python 3.9 o posterior:

```bash
cd digital-factory
python3 -m unittest discover -s tests -v
python3 scripts/research.py scan --config config/research.json --output .run-reports
```

El token de GitHub es opcional para una prueba local y nunca debe escribirse en archivos del repositorio. La configuración de búsquedas está en [research.json](config/research.json) y el estado comercial registrado en [business.json](config/business.json). Los informes de `reports/` son evidencia histórica de la primera búsqueda; no representan el estado posterior de la tienda.
