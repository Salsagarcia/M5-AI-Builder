# Notas de voz V0.1 — M5Stack Core2 + iPhone

## Instalación
Autoriza la publicación en GitHub Actions (entorno production) y después instala `m5_notas_voz_core2` V0.1 desde el catálogo del M5-AI Builder. Se necesita el Core2 con UIFlow2, el Builder con microSD montable y una tarjeta microSD. No se formatea la tarjeta.

## 1. Preparar Whisper (una sola vez)
- Abre en el iPhone [Whisper: Offline Transcription](https://apps.apple.com/app/id6771686580), de haruto nomura. Según su ficha y su [guía del desarrollador](https://porarrirr.github.io/app-pages/offline-whisper-transcriber-ios/es/support.html), admite WAV, texto exportable y transcripción local gratuita; requiere iOS 17 o posterior.
- Descarga el modelo Whisper **Base multilingüe** (aproximadamente 142 MB), o Tiny multilingüe si el teléfono dispone de poca memoria. Selecciona español o detección automática; desactiva traducir al inglés. Haz la descarga inicial con internet.
- Si no encuentras esta app en tu región, utiliza otra aplicación que permita importar WAV, ejecutar Whisper en el dispositivo y exportar/copiar texto. No se necesita una clave API.
- No hace falta usar un PC ni subir el audio a una nube. Para mantener los archivos solo en el teléfono, elige «En mi iPhone» al guardarlos en Archivos, en vez de iCloud Drive. Mantén desactivadas funciones de procesamiento en nube.

## 2. Grabación independiente
1. Abre Notas de voz > Nueva grabación.
2. Escribe el título (letras sin acentos, números, espacios, guion o guion bajo, máximo 32 caracteres), o confirma en blanco para usar el nombre automático Nota_0001. Cancelar vuelve al menú.
3. Pulsa Pausa / Reanudar según necesites. Pulsa Guardar al acabar. Se conserva el audio PCM mono de 16 kHz, 16 bits, en `/sd/NotasVoz`. Límite inicial: 10 minutos por nota (unos 19,2 MB).
4. En Mis notas puedes reproducir, renombrar, leer la transcripción o borrar cada nota. PEND identifica una nota pendiente; TXT una nota con texto.

## 3. Sesión de sincronización (por separado)
1. En el Core2 elige Sincronizar WiFi > Misma red WiFi si ambos dispositivos están conectados a la misma red de confianza.
2. Alternativamente, prueba «WiFi directo (sin router)»: conecta el iPhone, desde Ajustes > Wi-Fi, a la red temporal y a la clave mostrada por el Core2. Si iOS avisa que no hay internet, mantén la conexión local. Este modo necesita validación en el firmware físico.
3. Abre Safari con la dirección HTTP y el código de sesión que aparecen en la pantalla del Core2, unidos (ejemplo de formato: `http://IP_DEL_CORE2:8080/CODIGO/`). Introduce el enlace completo. No uses HTTPS: es un servidor temporal HTTP local. No compartas el código.
4. Selecciona Descargar WAV en la nota deseada y guarda el archivo en el iPhone. Puedes descargar varias notas por separado.
5. Importa el WAV en Whisper usando Seleccionar archivo o Compartir desde Archivos. Espera la transcripción, revísala, y copia el texto o expórtalo como TXT.
6. Vuelve a Safari; en la tarjeta de la **misma nota**, abre Importar transcripción, selecciona el TXT o pega el texto y pulsa Guardar TXT en Core2. Debe decir que el texto está guardado. Recarga para comprobar el estado Transcrita.
7. Si la sesión de 30 minutos caducó o cerraste la conexión, reactiva la sincronización en Core2 y usa la nueva URL. El TXT no necesita enviarse en la misma sesión en la que descargaste el WAV.
8. En Core2, Detener WiFi cierra el servidor; vuelve a Mis notas > Leer texto.

## Protección de datos
La interfaz del Core2 solo expone sus archivos WAV/TXT de notas. La URL tiene una clave aleatoria de sesión y dura hasta 30 minutos. El transporte HTTP no cifra los datos: utiliza una red privada o el modo directo WPA2, no una red pública. El TXT original no se sobrescribe: si deseas sustituirlo, guarda una copia y borra expresamente solo el TXT en el Core2. Máximo 32 KB de texto UTF-8 por nota. Se conservan por separado WAV y TXT con el mismo nombre.

## Automatización futura
La V0.1 usa Safari y una app Whisper existente; no instala ni distribuye una app iOS propia, y el usuario confirma manualmente la importación y el retorno del texto. Existe una pequeña API local para una futura integración con Atajos de iOS: `GET /CODIGO/api/notes` devuelve JSON con nombre, duración, estado, ruta WAV y ruta TXT. `GET` en la ruta WAV descarga el audio y `POST` en la ruta TXT recibe texto UTF-8 en `Content-Type: text/plain` (máximo 32 KB, exige WAV existente, rechaza sobrescritura). Las rutas incluyen la clave temporal; hay que volver a consultarlas en cada sesión. El atajo automático no está instalado ni verificado.

## Validación
Pruebas de escritorio: captura simulada por bloques y pausa/reanudación, WAV de 16 kHz mono, transferencia byte por byte de un audio de más de 3 MB, escritura UTF-8, actualización de estados, paginación, bloqueo de sobrescritura y rutas fuera de la carpeta, y rechazo de recepción incompleta. Pendiente: verificar micrófono, altavoz, WiFi directo, Safari y Whisper reales en el Core2/iPhone.


## Actualización V0.2: volumen y audio continuo
- En Mis notas > Reproducir WAV aparecen VOL − y VOL + (0–100 %, de 10 en 10). El volumen elegido se mantiene durante la sesión de Notas de voz y el volumen general del Core2 se restaura al salir del reproductor.
- La reproducción usa dos bloques PCM en la cola del altavoz y un tercero de lectura anticipada. La captura también rellena primero la cola del micrófono antes de escribir en la SD.
- Indicador «Cortes de cola»: cuenta los vaciados detectados de la cola de reproducción. Al guardar una grabación nueva, se advierte si se detectó un vaciado de la cola del micrófono. Son indicadores, no mediciones acústicas.
- Para separar problemas de captura y reproducción, descarga el mismo WAV mediante Safari y escúchalo en Archivos del iPhone. Si allí se oye bien, el problema está probablemente en el reproductor. Si también tiene cortes, estaban ya en el archivo. Las notas guardadas con la V0.1 son compatibles y no se modifican.
- Pruebas simuladas: orden PCM exacto, lectura lenta, final parcial, cancelación, volumen y restauración del volumen general, WAV, pausa/reanudación y sincronización. Falta prueba física.
