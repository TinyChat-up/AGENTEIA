# Estilo audiovisual histórico — Cuaderno azul

**Actualización del 15/12/2026:** para nuevos vídeos OpoCulter prevalece `../equipo/IDENTIDAD_VISUAL.md`. El fondo azul integral deja de ser obligatorio; se conserva este documento como referencia técnica para los trazos y el piloto OPO-REEL-002. No volver a programar ni renderizar piezas antiguas automáticamente.

Decisión del propietario, 14 de diciembre de 2026. Aplicar a los nuevos reels de OpoCulter y a los nuevos encargos que soliciten este estilo. No sustituir por una pantalla verde, una interfaz de app o un fondo azul plano.

## Escena y composición

- Cuaderno físico abierto o una página de cuaderno azul mate, vista cenital estable. Papel azul medio a oscuro (referencia #234985; ajustar iluminación natural), textura fina de papel, líneas de pauta casi imperceptibles. Debe verse el borde del papel y el lomo o encuadernación para que se reconozca como cuaderno. Fondo discreto.
- Bolígrafo de cuerpo blanco o marfil, punta fina que realmente toca la página. El trazo que deja es blanco opaco (#fffdf5), como tinta de gel blanca. Nada de tiza, rotulador de neón, cursores, letras flotantes ni tarjetas de interfaz.
- Composición vertical 1080 × 1920. Plano fijo, luz suave, sombras discretas. Mantener el ejercicio y la punta visibles, respetar zonas seguras. Poca decoración, sin marcas comerciales en el bolígrafo. La cámara no cambia de plano continuamente.
- La escritura y los diagramas deben quedar sobre el papel, y persistir después de escribir. No colocar todos los textos de golpe ni hacer aparecer caracteres mediante opacidad.

## Escritura del propietario

La biblioteca de trazos manuscritos aislados se encuentra en `assets/blue_ink_assets.zlib.b64`. No contiene las fotografías originales, las páginas completas de la agenda ni datos privados. Cargar con Python estándar:

```python
import base64, json, zlib
from pathlib import Path
encoded = Path("digital-factory/marketing/assets/blue_ink_assets.zlib.b64").read_text().strip()
raw = zlib.decompress(base64.b64decode(encoded))
assets = json.loads(raw)["assets"]
```

Integridad esperada del JSON descomprimido: SHA-256 `cecf09ca5cedde163258bb187e84e7ff2a6cad429dde951fad720217cdc91031`. Contiene 41 elementos, con `w`, `h`, `stroke_width` y `paths` (cada path es una sucesión de coordenadas [x,y]). Son contornos centrales extraídos y limpiados de la escritura y los dibujos del propietario; el orden de los trazos es aproximado, porque procede de fotos estáticas. No es una tipografía completa. Utiliza los números, letras disponibles, títulos, flechas, reloj, libro, bombilla, círculos y marcas cuando encajen. Los caracteres ausentes se dibujan mediante trazos vectoriales originales de estilo similar, claramente diferenciados en el informe. No afirmar que toda la letra es auténtica ni que la mano fue filmada.

## Animación

- Crear plantilla `blue_notebook` nueva, manteniendo el worker anterior para trabajos históricos. Implementar recorridos de longitud acumulada sobre polilíneas con curvas suaves y extremos redondeados. Revelar el trazo por distancia recorrida, no por barrido rectangular. La punta del boli sigue la coordenada exacta del extremo visible de la línea.
- Levantar y desplazar el boli entre trazos desconectados, sin pintar líneas de unión. Variar velocidad, inclinación leve y pausas para simular escritura natural. Dejar tinta fija tras el paso del boli. Evitar errores de geometría, cortes y oclusión del texto.
- Usar las escenas del encargo, ajustando duración dentro de 20–25 segundos para permitir leer y escribir. Preparar una composición legible; evitar enunciados excesivamente largos. La respuesta se escribe después de dar tiempo para pensar.
- Audio opcional: sonido de escritura original sintetizado, muy suave, sin música ni APIs de pago. Debe funcionar sin sonido.
- Render con Python/FFmpeg y herramientas gratuitas. No contratar servicios. No recrear fotos originales ni publicarlas.
- Verificación obligatoria: examinar fotogramas intermedios de la escritura (no solo diapositivas terminadas), comparar posición de la punta y el extremo de tinta, revisar continuidad, legibilidad y cálculo, revisar los márgenes y probar el MP4. Guardar hoja de contactos y ficha de QA con qué trazos proceden de las muestras y qué se aproximó.

## Entrega

El primer piloto será OPO-REEL-002, geometría. No publicarlo sin la revisión editorial y visual de ChatGPT. No modificar OPO-REEL-001 que ya se encuentra programado. Si la nueva plantilla no supera las pruebas, marcar el resultado como blocked o needs_fix y no usar el estilo anterior como sustituto. Mantener el presupuesto adicional en 0 €.
