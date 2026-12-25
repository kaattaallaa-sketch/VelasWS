# Reproducción del estudio

La carpeta raíz es `VelasWS`. Ejecuta los comandos de esta página desde ella. Para manejar el EA basta con MT5 y los cuatro archivos `WS*` de la raíz. Los programas de esta carpeta permiten auditar las cifras o volver a construir la investigación.

## Comprobar la entrega sin conectarse a un bróker

En el equipo de origen se usaron Windows, Python 3.11.9, NumPy 2.4.6, MetaTrader 5 y MetaEditor de 64 bits, compilación 6411. El enlace Python con el terminal fue MetaTrader5 5.0.6090. El núcleo C++ se comprobó con Zig 0.13.0. El visor se probó con Playwright y Chromium.

```powershell
python estudio/verificar.py --huellas
python estudio/comprobar_web.py
```

El primer programa requiere Python y NumPy. Compara los informes originales con las operaciones, los costes, los saldos, los días con cotización y los datos del HTML. Verifica los hashes de las dos versiones, los precios previos y los pivotes de las 3.876 señales distintas de 1.10. El segundo programa necesita Playwright y un navegador compatible con Chromium. Si la instalación no se detecta, configura la variable `WS_CHROMIUM` con la ruta del ejecutable. Ejecuta las pruebas en un perfil temporal sin cuentas ni navegación externa y escribe capturas de control en `lab`.

La opción `--huellas` comprueba cada fichero del paquete contra [SHA256.txt](../SHA256.txt). Omítela si estás modificando los programas o reconstruyendo los informes con otros datos. La comparación solo detecta diferencias respecto al manifiesto incluido.

La suma de las señales distintas es menor que la suma de las operaciones de las pruebas, porque los periodos se solapan. El libro [WS_Largo](../resultados/auditoria/WS_Largo_operaciones.csv) contiene 3.875 entradas entre 2018 y el 16 de diciembre de 2026. La señal adicional es la del 29 de octubre de 2026 a las 17:10 en la prueba con 5.000 USD. Las pruebas de ticks se utilizan para confirmar las señales recientes, con precios de ejecución diferentes. Hay además seis controles nativos separados que se verifican contra sus propios libros.

## 1. Recorrer las fuentes

```powershell
python estudio/corpus.py
python estudio/corpus.py 2,6,8,12,26,52,57 "apertura|continuación|objetivo|breaker"
```

El índice adjunto [fuentes.csv](fuentes.csv) tiene una fila por elemento de `../catalogo.csv`. El script busca los vídeos y transcripciones originales en la carpeta del proyecto que contiene `VelasWS`. Prefiere el subtítulo original en español. Retira palabras repetidas entre fragmentos consecutivos, agrupa bloques de veinte segundos y crea `lab/indice.csv` y `lab/texto`. Los tiempos de las citas de texto indican el comienzo del bloque, sujetos a errores de transcripción. Los minutos de imagen se refieren al MP4. Los medios originales se conservan en su ubicación y no se incluyen en el paquete.

## 2. Datos de precios

En el ordenador de origen, `lab/USTEC` conserva la exportación local M1 y la ficha del símbolo. El paquete de entrega omite esas barras en bruto y las copias temporales del terminal. El visor incorpora el contexto necesario para inspeccionar las señales sin conexión. [calendario.csv](../resultados/calendario.csv) permite repetir la auditoría de las operaciones incluso sin las barras.

Los ficheros NumPy contienen seis enteros de 32 bits por fila. El primero es el minuto de servidor desde el 1 de enero de 1970. Los siguientes son los precios bid de apertura, máximo, mínimo y cierre, y el spread, todos en puntos de 0,01. El archivo de 2026 llega hasta el viernes 11 de diciembre. `extra.npy` contiene la sesión del lunes 14 y `post.npy` contiene los días 15 y 16. Se interpretan como marcas de reloj de servidor sin convertirlas a la hora local del PC. Se guarda una [huella SHA-256 por archivo](../resultados/verificacion/barras.sha256).

La reexportación es opcional. Se necesita una copia portátil y separada de MT5, con suficientes barras M1 cargadas, una sesión ya abierta en modo inversor y el trading automático desactivado. La variable de entorno `WS_MT5` debe apuntar al `terminal64.exe` de esa copia. El script evita sobrescribir los años que ya están guardados. Para obtener una descarga independiente, usa una copia nueva de la carpeta de estudio.

```powershell
python estudio/historial.py
```

Las revisiones del proveedor pueden cambiar el histórico, el spread o las propiedades del contrato. Revisa las fechas de inicio y fin, las huellas y el [calendario](../resultados/calendario.csv) antes de comparar cifras.

## 3. Repetir una simulación MT5

La [guía principal](../LEEME.md) describe la ejecución desde el Probador. Para ejecutar por línea de comandos, `probar.ps1` requiere una copia portátil de pruebas cerrada y configurada que pueda iniciar sesión con acceso de lectura. No lo uses sobre el terminal habitual. El programa copia los fuentes a la carpeta de expertos de la copia, compila mediante MetaEditor, arranca el Probador con los agentes locales y cierra ese terminal al terminar. No incluye credenciales. Si la copia no conserva sesión, usa la interfaz del Probador en el terminal autorizado.

```powershell
$directorio = Split-Path -Parent $env:WS_MT5
./estudio/probar.ps1 -DirectorioMT5 $directorio -Etiqueta WS_Repeticion -Modelo 4 -Inicio 2024.01.01 -Fin 2026.12.17 -Deposito 10000 -Ajustes "$PWD\WS_Velas.set"
python estudio/auditar.py WS_Repeticion
```

Los modos 4 y 1 indican ticks reales y OHLC de un minuto respectivamente. La opción `-Retraso 150` introduce 150 milisegundos. La opción `-Deposito 5000` cambia el capital inicial simulado a 5.000 USD. La fecha final es exclusiva. Las pruebas publicadas usan los parámetros predeterminados que recoge el archivo SET. Las configuraciones INI están al lado de cada informe nativo en [mt5](../resultados/mt5/) y en [v100/mt5](../resultados/v100/mt5/). Abre los informes junto a sus cuatro imágenes PNG. Las etiquetas que empiezan por `WS_` o `Control_` se identifican con 1.10.

El extractor espera la salida HTML en castellano de MT5, depósito en USD, USTEC, una única posición simultánea y cierres totales. La hoja diaria asigna todo el resultado de cada posición a su fecha de entrada. En una operación que cruce medianoche puede diferir en un día de la fecha contable. Los informes originales y [las líneas relevantes de los diarios](../resultados/verificacion/Probador.txt) conservan los eventos del terminal. La única noche abierta en el periodo largo corresponde al 5 de diciembre de 2018. El cargo fue de 2,84 USD al volver a medir el periodo largo el 17 de diciembre, de 2,88 USD en la versión anterior del informe y de 2,90 USD en el control aislado. Es el único cambio en las operaciones previas al ampliar el histórico OHLC hasta el día 16.

## 4. Replicar decisiones y controles

```powershell
./estudio/replicar.ps1 -Compilador clang++
python estudio/informe.py
python estudio/verificar.py
```

Con Zig también se admite `./estudio/replicar.ps1 -Compilador zig -Zig`. Hace falta la exportación M1. La réplica no inicia MT5. Compila el mismo [núcleo de señales](../WSCore.mqh) en C++ y ejecuta [81 comprobaciones](pruebas.cpp). El simulador considera la barra anterior y la apertura y spread del minuto de entrada. Si stop y objetivo caen en la misma barra sin trayectoria observada, imputa primero el stop. Las compras salen al bid y las ventas al ask aproximado. Se penalizan los huecos adversos y se limita el beneficio en un hueco favorable. El precio y el spread intraminuto del Probador pueden ser distintos.

Para el contraste con coste, la variable de spread se amplía en 50 puntos del símbolo, equivalentes a 0,50 puntos de índice. También se descuentan 50 puntos del resultado de cada operación. El coste extra total del escenario es aproximadamente un punto de índice por lote. Esta simulación vuelve a evaluar las señales. El deslizador de costes del visor trabaja sobre operaciones ya ejecutadas y mantiene sus lotes constantes.

[control.py](control.py) genera cuatro copias temporales que excluyen condiciones concretas. El control sin pivote conserva el sesgo horario, la condición asiática de marco superior y los límites de riesgo. Elimina las condiciones locales del pivote, cuerpo, barrida, tercera vela y PO3. Los otros tres ensayos excluyen Asia, PO3 o la segunda entrada de tarde. No se usan para seleccionar las reglas del asesor instalado. Los resultados se expresan en R en [controles_R.csv](../resultados/controles_R.csv). El registro de [ausencias](../resultados/ausencias_controles.csv) enumera los días perdidos al quitar filtros o ventanas. La cifra global de 2017–2018 en la salida de consola del programa rápido lee también los primeros días sin spread o con datos horarios. [contraste.py](contraste.py) calcula por separado el tramo utilizable desde el 11 de mayo de 2017.

[senales.py](senales.py) implementa por separado la reconstrucción en Python. Usa hasta 4.600 barras anteriores a la orden, comprueba los pivotes y las condiciones de cada patrón e identifica el primer marco válido. La vista de contexto se detiene antes del minuto de entrada. La vista de recorrido se calcula después y termina en la barra que contiene la salida, que puede incluir precios posteriores al cierre dentro del mismo minuto. En el periodo de ticks hasta el 11 de diciembre la réplica y MT5 coincidieron en 1.251 de 1.251 minutos, sentidos, sesiones y patrones. El precio de entrada coincidió en 1.170 y los niveles SL y TP, en 1.169. Véase [coincidencias.csv](../resultados/coincidencias.csv).

## 5. Comparar las reglas en el Probador de MT5

Las [seis pruebas de control](../resultados/controles/resumen.csv) se ejecutaron con los mismos ticks, de 2024 al 16 de diciembre de 2026. Se preserva el número de entradas que resulta de cada modificación. La confirmación local incluye el pivote M1, el cuerpo de la vela y la condición de alguno de los cuatro patrones. Al quitarla, la columna `patron` vale 0. En las demás variantes se sigue asignando 1 a 4 como en el EA.

En la copia portátil de pruebas se necesita el `WS_Velas.ex5` original en `MQL5\Experts` y las bibliotecas estándar de MetaEditor. El generador [variantes.py](variantes.py) añade un bloqueo que rechaza cualquier ejecución fuera del Probador. La primera compilación mantiene todas las reglas para comprobar equivalencia. La carpeta de instalación del EA se mantiene separada de estos controles.

```powershell
$directorio = Split-Path -Parent $env:WS_MT5
./estudio/compilar_controles.ps1 -DirectorioMT5 $directorio
foreach ($nombre in 'Base','SinLocal','SinPO3','SinAsia','SinTarde','Apertura') {
    $id = "Prueba$nombre"
    ./estudio/probar.ps1 -DirectorioMT5 $directorio -YaCompilado -Nombre $id -Etiqueta $id -Modelo 4 -Inicio 2024.01.01 -Fin 2026.12.17 -Ajustes "$PWD\WS_Velas.set"
    python estudio/auditar.py $id
}
```

El comando anterior genera archivos en `lab/informes` y libros de control en `resultados/controles/auditoria`. Haz las repeticiones en otra copia del proyecto para preservar el paquete de referencia. Los informes publicados se conservan en [controles/mt5](../resultados/controles/mt5/). El [registro](../resultados/controles/verificacion.txt) contiene las huellas SHA-256 de los fuentes y ejecutables generados, la salida de compilación y los fragmentos de los diarios. Los controles incluyen las instrucciones para regenerar los ejecutables. En otro equipo, el fichero binario del compilador podría diferir.

[controles.py](controles.py) contrasta la compilación base con cada fila de la prueba principal. Comprueba los mismos minutos disponibles en todas las variantes, vuelve a leer las órdenes y reconstruye los saldos. Para cada día se resta el neto del EA completo al neto del control. Al faltar entradas se asigna cero al control en esa fecha. Se calculan el acumulado y el intervalo de la media por bloques utilizando las mismas fechas y la misma semilla de las pruebas principales. Es una comparación después de examinar los datos, sin corrección por el número de contrastes.

## 6. Reconstruir las estadísticas y el visor

- `python estudio/metricas.py` analiza las 32 pruebas, concilia operaciones y saldos, genera los CSV y escribe datos de trabajo en `lab`. En ausencia de barras locales, usa el calendario incluido para las sesiones. Para escribir de nuevo las coincidencias se necesita `lab/v110.csv`, que produce el paso anterior.
- `python estudio/informe.py` vuelve a ejecutar las métricas y necesita las barras M1 para producir el contexto de cada operación. Después se puede usar `python estudio/informe.py --rapido` para cambiar solo la presentación en [plantilla.html](plantilla.html).
- [rachas.py](rachas.py) calcula el rendimiento de todas las ventanas consecutivas de 20, 60, 120 y 252 jornadas usando como base el saldo antes del primer día de cada ventana. Cuenta el número máximo de días consecutivos bajo el máximo histórico de saldo, incluidos los días sin operaciones si los hubiese.
- Para la incertidumbre de la media diaria, [metricas.py](metricas.py) toma bloques circulares de cinco días al azar con reposición, recorta a la duración original y obtiene los percentiles 2,5 y 97,5 de 20.000 medias. La semilla es 180110 y no se vuelve a optimizar la estrategia. Las cifras reflejan el historial observado, incluidos el tamaño variable y la dependencia intrabloque. No corrigen el sesgo de búsqueda de reglas.
- [capital.py](capital.py) reconstruye con decimales el volumen que corresponde al 0,40 % de saldo, la distancia al stop, la reserva de 1 USD y el paso de 0,1. En las cuatro pruebas anuales sin demora cada volumen ejecutado coincide con el redondeo por riesgo. Compara los días vacíos con las distancias de las entradas de la referencia de 10.000 USD y el saldo de apertura de cada prueba. Las mismas fechas pueden aparecer en varios depósitos.
- [ejecucion.py](ejecucion.py) empareja en orden todas las señales por minuto, sentido, sesión y patrón. A precios de ejecución, el riesgo al stop es la distancia por el volumen dividida por el saldo anterior. Para atribuir el cambio en dólares se comparan primero los precios de entrada y salida manteniendo el volumen de referencia. Después se mide el efecto de variar ese volumen con los precios del otro ensayo. El residuo refleja el redondeo de los importes de MT5 a centavos. Las series se encuentran en [ejecucion.csv](../resultados/ejecucion.csv) y [ejecucion_detalle.csv](../resultados/ejecucion_detalle.csv).
- [cortes.py](cortes.py) compara cinco pares de libros al ampliar la fecha final. Si existe la copia local del ZIP del 15 de diciembre también lee directamente de ella el código, el perfil, los informes y los libros correspondientes a la fecha anterior.
- [verificar.py](verificar.py) vuelve a conciliar las salidas desde los archivos originales. Las pruebas deben ejecutarse sin la opción de Python que desactiva las aserciones.

## Convenciones

Los horarios de las barras y operaciones son del servidor. Las columnas `primer_minuto` y `ultimo_minuto` cuentan minutos desde medianoche. En el libro, `sesion` vale 0 para Asia, 1 para Londres reducido, 2 para apertura o segunda oportunidad en Nueva York y 3 para tarde. Los valores 1 a 4 de `patron` indican barrida de H1/H3/H4, barrida de M15/M5, tercera vela y PO3. En el CSV de señales, `ancla_direccion` contiene el cierre diario anterior en Asia, la apertura diaria en Londres, la apertura estadounidense o H3 en WS2 y el centro del rango diario disponible en WS3. En el patrón 4, `extremo_referencia` es la apertura de la vela y `nivel_opuesto` queda vacío. Los CSV están codificados en UTF-8 con BOM, con coma de separación y punto decimal.
