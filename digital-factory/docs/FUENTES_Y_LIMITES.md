# Fuentes y límites de la primera operación

Consulta: 13 de diciembre de 2026.

## GitHub

- [Facturación de Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions): los runners estándar en repositorios públicos no descuentan cómputo incluido. Los runners grandes sí se facturan. El workflow utiliza Ubuntu estándar y se omite si el repositorio pasa a privado. No usa almacenamiento de artifacts ni cachés.
- [Eventos y programación](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule): el archivo de programación debe estar en la rama predeterminada. Las ejecuciones pueden retrasarse o descartarse bajo carga; las programaciones públicas se desactivan tras 60 días sin actividad.
- [Búsqueda en la API REST](https://docs.github.com/en/rest/search/search?apiVersion=2022-11-28): búsquedas limitadas y sujetas a cuota. El rastreador respeta límites, no pretende recorrer todo GitHub.
- [Licencias en la API REST](https://docs.github.com/en/rest/licenses/licenses?apiVersion=2022-11-28): la detección de licencia es evidencia inicial. Cada adaptación necesita revisar la licencia exacta, las dependencias, las imágenes, las marcas y los cambios de la versión elegida.
- [Licenciar un repositorio](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository): que un repositorio sea público no concede por sí solo todos los derechos de reutilización comercial.

## Venta y uso de IA

- [Payhip, tarifas oficiales](https://payhip.com/pricing): el plan sin cuota mensual indica una comisión del 5 % por venta, además de las comisiones del procesador. La tienda ya es accesible con Free Forever y un producto guardado como Invisible; la conexión de Stripe sigue pendiente de autenticación de acceso. El [estado de la tienda](ESTADO_TIENDA.md) distingue lo configurado de los pagos y la entrega aún no verificados.
- [Claude Code, control de uso y costes](https://code.claude.com/docs/en/costs): el uso por API y el uso incluido en suscripciones tienen condiciones distintas. No se ha conectado una API de IA ni activado consumo adicional.

## Qué no demuestra el informe

Las estrellas, la actividad y una licencia detectada no prueban ingresos, retención, demanda, seguridad del código ni posibilidad de publicar una app en la App Store. La prioridad calculada es técnica. Las conclusiones comerciales están separadas y sus hipótesis se identifican como tales.

Los datos del informe proceden de fuentes públicas. No introducir documentos, clientes, alumnos, pacientes, claves ni métricas privadas en este repositorio público.
