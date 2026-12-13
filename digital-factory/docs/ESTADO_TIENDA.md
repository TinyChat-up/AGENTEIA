# Estado de la tienda y de la primera oferta

**Fecha del registro: 13 de diciembre de 2026.** Este documento recoge la configuración observada durante la sesión de preparación autorizada. Es una instantánea del trabajo realizado; no sustituye la comprobación de cambios posteriores. El estado estructurado está en [business.json](../config/business.json).

**Revisión del registro: 13 de diciembre de 2026, 22:59:55 UTC.** Esta hora corresponde al registro de estado, no a una prueba de pago o entrega. La última comprobación no confirmó la conexión de Stripe a Payhip; se mantiene `authentication_pending`, sin atribuir una causa.

## Resultado actual

**Solicitud Clara está guardado como producto privado en Payhip. La conexión de pagos todavía no está terminada y no hay ventas registradas.**

| Área | Estado registrado |
|---|---|
| Acceso a Payhip | Disponible; tienda accesible para su preparación. |
| Nombre visible de tienda | Poketeam. No confirma por sí solo la identidad legal del vendedor. |
| Idioma de tienda | Spanish. |
| Producto | Solicitud Clara. |
| Identificador de producto Payhip | `YFXl3`. |
| URL de referencia | [https://payhip.com/b/YFXl3](https://payhip.com/b/YFXl3). No se presenta como compra pública operativa. |
| Visibilidad guardada | **Invisible (privado)**. |
| Archivos cargados | ZIP para el comprador, aproximadamente 87 KB; portada; muestra PDF de dos páginas. |
| Precio guardado | **19 EUR, pago único**. No validado por compradores. |
| Plan Payhip | **Free Forever: 0 EUR al mes y 5 % por venta**. Las comisiones del procesador son adicionales. |
| Impuestos en el precio | Opción de impuestos incluidos guardada. |
| Gestión de IVA UE/UK | Activada en Payhip. No acredita por sí sola la situación fiscal del titular. |
| Recibo | Configuración en español guardada; esto no acredita que un comprador haya recibido ya un recibo. |
| Pregunta Legal de acceso inmediato | Guardada y aplicada **solo al producto `YFXl3`**. No se da por validado el cumplimiento jurídico completo. |
| Procesador elegido | Stripe. |
| Conexión Stripe–Payhip | **No terminada: autenticación de acceso pendiente.** |
| Apple Pay en el checkout | **No verificado.** |
| Ventas del proyecto | **Ninguna registrada.** |
| Ingresos confirmados del proyecto | **0 EUR.** |
| Entrega posterior al pago | **No se ha realizado una prueba.** |
| Resultado de verificación de entrega | **Sin probar** (`not_tested`). |
| Método y fecha de prueba de entrega | Sin registrar (`null`). |
| Descarga del archivo y recepción del recibo | Sin comprobar; ambos resultados son `null`. |
| Identidad legal del vendedor | Pendiente de confirmar. |
| Situación fiscal del vendedor | Pendiente de confirmar. |

`delivery_verification` registra el resultado de la entrega por separado de la realización de una prueba. Sus campos vacíos significan que todavía no se ha comprobado; no indican un fallo. El indicador existente `post_payment_delivery_test_performed` se mantiene en `false`.

## Trabajo pendiente

1. Completar la autenticación de acceso y confirmar que la conexión de Stripe a Payhip termina en la cuenta pertinente. No guardar documentos de identidad ni datos de la cuenta en este repositorio.
2. Confirmar la identidad legal, la situación fiscal y las condiciones de venta del titular. Revisar la adecuación de los ajustes guardados al producto y a la actividad.
3. Comprobar qué métodos de pago aparecen realmente en el checkout del producto. La selección de Stripe no demuestra que Apple Pay esté operativo.
4. Verificar la entrega del ZIP y el recibo mediante el procedimiento de prueba admitido por las plataformas. Una descarga gratuita no acredita un cobro; las pruebas no se registran como ingresos comerciales.
5. Revisar el resultado y decidir la publicación del producto. Hasta entonces, mantener el estado **Invisible** y no anunciar el enlace como compra operativa.
6. Registrar únicamente pedidos e ingresos comprobados. Si cambia un estado, actualizar este documento y `business.json` con la fecha de la nueva evidencia.

## Alcance del registro público

Aquí se registran estados de configuración y metadatos de la oferta. Los archivos completos de pago se conservan fuera del repositorio. No se incluyen identificadores de Stripe, correos, direcciones, documentos de identidad, datos bancarios ni información de compradores.

Los informes de investigación de GitHub conservan el estado de su primera ejecución. Sus listas vacías de acciones comerciales describen lo que hizo aquel rastreador; el estado posterior de la tienda se consulta en este documento y en `business.json`.

## Instrucción del 14 de diciembre

El titular solicita trabajo durante la sesión, sin programación, con un objetivo de 1.000 EUR de ingresos comprobados. El objetivo no es una previsión ni un beneficio. La tarea nocturna de ChatGPT se ha pausado y el workflow pasa a ejecución manual. No se ha asignado un límite de gasto para publicidad; se trabaja con promoción gratuita.

Se incorpora una condición de calidad: verificar el funcionamiento, describir con precisión el contenido, comprobar la entrega y completar los datos y condiciones legales antes de vender. No se promete ausencia de devoluciones ni se eliminan derechos obligatorios. La tienda conserva el producto Invisible y el registro sigue en cero ventas.
