# De las clases a una señal que se puede auditar

**Will Street · USTEC · Versión 1.10**  
Las referencias numéricas siguen el orden de [la tabla de fuentes](estudio/fuentes.csv). El inventario capturado contiene 89 registros del catálogo, 59 vídeos locales en MP4 y 59 transcripciones únicas. Coinciden imagen y texto en 52 registros. Se indexaron 342.065 palabras tras eliminar solapamientos de subtítulos automáticos. Se contrastaron secciones concretas de las clases y fotogramas de los vídeos 6, 8, 12, 40, 43, 61 y 63 a 67, incluidos los siete que carecen de transcripción. El inventario no implica que se haya visionado íntegramente cada vídeo. Los títulos del catálogo pueden estar traducidos. Para localizar el original sirven el identificador de YouTube, la ruta y el minuto.

## 1. Qué intenta capturar la estrategia

Una vela de una hora puede contener una caída inicial por debajo de un mínimo, una recuperación y una subida final. En el gráfico de una hora solo se ve la mecha y el cuerpo. Las velas de un minuto permiten comprobar el orden de los hechos. El método trata de entrar cuando el precio ya ha empezado a girar y aún tiene recorrido hacia el extremo contrario.

**Liquidez y CRT.** El máximo y el mínimo de una vela terminada forman el rango. Si la siguiente perfora únicamente el mínimo y vuelve dentro, se plantea una compra hacia el máximo. Para una venta se invierte la lectura. Cuando se cruzan los dos extremos, el objetivo opuesto ya se consumió. Un cierre fuera del rango puede representar continuación de la ruptura. El precio por sí solo no permite observar directamente las órdenes de terceros.

**Dos momentos de entrada.** En el inicio se busca la recuperación del nivel durante la segunda vela. En la continuación se espera que la segunda cierre dentro y que la tercera todavía tenga camino libre. Esta distinción cambia el grado de confirmación, dónde queda la invalidación y cuánto beneficio cabe antes del siguiente objetivo.

**Power of Three o PO3.** El precio abre, explora el lado contrario y después puede expandirse en la dirección buscada. En compras interesa una incursión por debajo de la apertura. En ventas interesa una incursión por encima. Se interpreta como una hipótesis sobre el desarrollo de una vela. No hay una secuencia garantizada.

**Breaker.** En una caída se vigila el máximo local de una reacción. Para comprar se exige que una vela cierre por encima de ese máximo. Una mecha no basta. En una subida se usa el mínimo local para vender. En las clases antiguas también aparecen anticipaciones y entradas en la mecha. Esta implementación sigue la confirmación de las clases más recientes. Espera al cierre M1 y ejecuta al siguiente precio disponible, con el consiguiente retraso respecto de una orden stop en el propio nivel.

## 2. Evidencias principales

| Clase y minuto | Lo que se puede verificar | Traducción al asesor |
|---|---|---|
| 1 · 03:40–07:20 | Barrer un máximo o mínimo necesita contexto e intención posterior. | Se separan recuperación y ruptura. |
| 2 · 20:40–22:20 y 24:00–24:40 | Al reducir el marco temporal el objetivo puede quedar demasiado cerca para una protección técnica. La continuación tiene una invalidación propia. | Se distingue el extremo que valida el patrón local del nivel al que se envía la salida. |
| 6 · 01:40–05:20, 07:20–10:40, 13:20–15:40 | H1 para el contexto, M1 para ejecutar y franja de 09:30 a 10:30 en Nueva York. Hay reversiones y continuaciones. | Primera oportunidad después de la apertura. Se descartan rupturas tardías. |
| 8 · 02:00, 05:00–08:40 | El esquema separa D1, H3 y M5. En 08:23 se ven la vela interior, la falta de alineación y la ausencia de ruptura. | Lectura en varios marcos. La comprobación de intención se refina en M1 con el modelo de la clase 6. |
| 12 · 05:40–09:40, 13:20 y 17:40 | Giro inicial, continuación, riesgo mínimo frente al objetivo. | Una operación requiere espacio para 1R en la planificación. |
| 21 · 05:20–07:00, 11:20, 35:40 y 49:00 | Se distingue entrar por tiempo, continuar una expansión y salir por tiempo u objetivo. | Ventanas limitadas, objetivo y salida horaria. |
| 26 · 08:20–12:40 | Primera mitad de la vela de tres horas, refinamiento de M5 a M1 y ejemplo de protección a 1R. | H3 anclada en Nueva York. Esta versión conserva el stop inicial durante toda la operación. |
| 31 · 04:00–05:40 | Las velas de Forex y las de índices pueden comenzar a horas diferentes. | Se construye H3 desde M1 con ancla propia. |
| 33 · 02:20, 04:20–04:40 | Acercar el stop solo para subir el ratio puede dejar la operación sin protección estructural. | Se respeta el extremo horario y se rechaza una distancia excesiva. |
| 40 · 01:20–02:40 | Formación de dos o tres velas y extremo pendiente. | Funciones `Crt`, `Reversal` y `Third`. |
| 41 · 01:40–02:40 | Para índices se propone acotar el trabajo a la apertura de las 09:30 de Nueva York. | Fija el ancla de la primera entrada estadounidense. |
| 43 · 08:30, 16:30 y 25:20 | El ejercicio de EURUSD delimita una zona en H4 y trabaja extremos y subdivisiones en M15. | Se distinguen marco de contexto y marco de ejecución. La división en cuartos no es un filtro del EA. |
| 47 · 07:00–08:40 y 17:40 | En máximos puede faltar un objetivo superior visible y una barrida de máximos puede continuar. | Hay salida temporal. Se evita vender solo por tocar un máximo. |
| 48 · 00:40–03:00 y 35:40 | Adaptación a sesiones y activos. Se advierte que no hay oportunidad buena todos los días. | Se miden los días sin operaciones. No hay una orden incondicional de fin de día. |
| 50 · 02:20–03:20 | La preparación de la sesión incorpora el calendario macroeconómico y la zona horaria. | Se usan los horarios del servidor. El riesgo de noticias se mantiene en los datos y sin filtro discrecional. |
| 52 · 16:00, 21:40–24:40 y 33:20 | Una nueva vela puede ofrecer una incorporación sin perseguir el impulso. | Segunda oportunidad tras abrir la H1 de las 11 de Nueva York. |
| 53 · 13:20–18:00 y 55 · 44:40–54:40 | Entradas al inicio de vela, tomas de extremos y salida en otra ventana. | Se limita la vida de cada señal. |
| 57 · 15:20 y 21:40–22:20 | El ejemplo anticipa la venta por encima de la apertura de H4 tras una toma de máximo en una vela menor. | El EA espera la ruptura por cierre. Puede vender ya por debajo de la apertura, con menos recorrido. |
| 58 · 37:00 y 38:20 | En una continuación el movimiento ya está en marcha, pero falta alcanzar el objetivo y empieza otra vela. | La tercera vela debe respetar el extremo de la segunda y no haber agotado el objetivo. |
| 61 · 03:16, 11:40 y 39:20 | Se contraponen la vela agrupada y el recorrido interior. Hay ejemplos con caída, recuperación y expansión. | PO3 se reconoce por una mecha opuesta y una ruptura posterior en M1. |
| 63 · 20:01, 39:50 y 1:15:00 | Se ven H4, H1 y M5 de EURUSD, dos marcas de protección y una hora de salida parcial. | Contexto anidado. En el EA la salida temporal es total y no hay piramidación. |
| 64 · 18:25 y 31:14, 65 · 27:10, 48:30 y 1:28:40 | En la venta del 14 de octubre se distingue el nivel superior barrido, el stop, el mínimo horario parcial y el objetivo inferior. Se compara con DXY. | El stop respeta el extremo horario. Se prescinde de correlación intermercado y de gestión parcial. |
| 66 · 02:19, 21:30 y 52:10 | El dibujo separa la mecha inicial del impulso. En el ejemplo alcista de M5 se ve una incorporación tras retroceso, con el máximo anterior aún por delante. | El tercer tramo exige un objetivo pendiente y respeta el extremo de la segunda vela. |
| 67 · 03:14, 14:40, 21:07 y 34:12 | Los dibujos y gráficos de GBPUSD y EURUSD muestran el extremo, la protección y el recorrido. | Referencia visual para distinguir la entrada temprana de la entrada confirmada. |

## 3. Contrato exacto de la versión 1.10

El símbolo de trabajo es **USTEC de IC Markets EU con dos decimales**. Es el CFD del índice tecnológico estadounidense. Las clases también usan futuros y divisas. La cotización, el spread y las horas de cada producto pueden diferir. El asesor se bloquea en otros símbolos para evitar transportar parámetros en puntos de USTEC a otro contrato.

Se usan minutos de servidor del bróker. La relación operativa comprobada para estos datos es Nueva York más siete horas. La hora del ordenador en Madrid no participa. H3 empieza a las 01:00, 04:00, 07:00, 10:00, 13:00, 16:00, 19:00 y 22:00 del servidor. H4 se alinea a medianoche. D1 reúne los minutos del día de servidor. Los huecos se respetan. Una barra superior en curso se reconstruye únicamente hasta el último M1 cerrado.

| Código | Hora de entrada del servidor | Sesgo y requisitos | Salida máxima prevista |
|---|---|---|---|
| WS0 | 05:00–06:29 | Solo compras tras un D1 bajista. Se exige recuperación activa o tercera vela válida en H1, H3, H4 o D1, además de la señal local. | 17:00 |
| WS1 | 10:00–11:29 | Solo en Viernes Santo con mercado abierto. Si no hubo entrada asiática, se usa Londres y la dirección respecto a la apertura diaria. | 15:00, también para WS0 ese día |
| WS2 | 16:31–17:29 | Sin entrada previa. Precio por encima de la apertura de las 16:30 y de H3 para largos, por debajo de ambas para cortos. | 19:00 |
| WS2 | 18:01–18:29 | Si aún no se entró, se vuelve a evaluar el cuerpo de H3 en la H1 nueva. | 19:00 |
| WS3 | 21:00–21:59 | Continuación en la mitad superior o inferior del rango D1 formado hasta ese momento, del mismo lado de la apertura H3. | 22:30 |

En WS2 se conoce la primera vela de apertura cuando termina el minuto 16:30. Si faltase, se usa la primera disponible en esa franja. Se permite una única entrada entre WS0, WS1 y WS2. WS3 admite otra si hay nueva señal y la posición anterior está cerrada. La hora final se ejecuta en el primer tick disponible. Un cierre inesperado del mercado puede aplazarla.

El sufijo de cada orden identifica la activación local. El programa comprueba las condiciones en orden.

1. **Barrida en un marco superior**. Se recupera el rango de la vela anterior en H1, H3 o H4. La recuperación puede darse durante la vela actual. Un cierre posterior puede deshacerla.
2. **Barrida corta**. Se recupera el rango anterior de M5 o M15.
3. **Tercera vela**. En M5, M15 o H1, la segunda vela cerró dentro tras barrer un lado. La actual aún respeta el extremo barrido y no alcanzó el objetivo.
4. **PO3**. Solo para WS1 y WS2. H1 o M15 exploró el lado opuesto de su apertura. Es una confirmación más permisiva. Puede activarse sin una formación CRT completa. Se desglosa por separado en la auditoría.

Todas las entradas exigen además un pivote de tres velas M1 confirmado por el cierre de la vela de la derecha. Un máximo es mayor o igual al izquierdo y estrictamente mayor al derecho. Se invierte para mínimos. Caduca a los 30 minutos. Se requiere cruce por cierre respecto al minuto anterior y cuerpo del mismo signo. Se excluyen minutos obsoletos, más de 15 segundos de retraso en el tick de decisión y saltos adversos superiores al 10 % de la distancia de riesgo.

## 4. Riesgo, ejecución y diferencias respecto al curso

**R** designa la distancia de entrada al stop inicial. Para fijarla se toma el mayor valor entre la distancia al extremo de la H1 en curso más el spread y una protección del 40 % del rango D1 anterior acotada entre 1/300 y 1/80 del precio. Si el extremo horario exige más de 1/80, se deja pasar la señal. El spread máximo son 450 puntos del símbolo, equivalentes a 4,50 puntos de índice. También se exige que R sea al menos cuatro spreads.

El objetivo inicial es 2R. Si el extremo del día anterior está pendiente y queda entre 1R y 2R, se usa ese nivel. Si queda a menos de 1R, se toma como referencia intermedia y se mantiene el objetivo de expansión de 2R. Se puede cerrar antes por tiempo. El resultado realizado puede ser inferior a 1R incluso en una ganadora. No se mueve el stop al punto de equilibrio, no se hacen cierres parciales y no se aumenta el riesgo después de perder.

El volumen se redondea hacia abajo al paso del símbolo. El presupuesto previsto es 0,40 % del patrimonio por operación, con una reserva para dimensionar de 1 USD por lote. Esa reserva no se descuenta del beneficio. Se comprueba el margen de un lote con el terminal y se limita el total de la nueva operación al 50 % del patrimonio y al 90 % del margen libre. Si el lote mínimo excede el presupuesto se omite la orden. El deslizamiento, un hueco o un cierre de mercado pueden superar la pérdida prevista.

**Decisiones de programación.** La selección de USTEC, el sesgo asiático después de D1 rojo, los umbrales de distancia, la definición discreta del pivote, la ventana de continuidad de tarde, la gestión de Viernes Santo y los horarios exactos de salida son hipótesis comprobadas en histórico. El curso no presenta este conjunto como un algoritmo único. Tampoco se replica la selección visual de noticias, la comparación discrecional entre activos, la lectura de todos los gaps semanales ni el modelo de fallo de swing. El 50 % de D1 en curso solo organiza la sesión tardía. No anticipa el máximo o mínimo final.

## 5. Cómo leer operaciones concretas

Estos ejemplos proceden de [la simulación ampliada](resultados/mt5/WS_Reciente.htm). Se pueden localizar por fecha de servidor en [el visor](Informe.html), con **Contexto** y **Ruptura M1** para estudiar la entrada y **Recorrido** para revelar el desenlace. La [tabla de señales](resultados/senales.csv) permite repetir la comprobación con el minuto exacto.

**2 de enero de 2024, 16:35. Venta WS2-1.** El máximo de la H1 previa estaba en 16.669,00. La nueva H1 lo superó hasta 16.691,20 y volvió dentro, sin haber alcanzado todavía el mínimo previo de 16.630,20. Las aperturas de las 16:30 y H3 estaban en 16.676,90 y 16.666,80. El pivote de las 16:30 fue 16.655,00. El cierre pasó de 16.662,40 a 16.645,80, por debajo de las tres referencias. La entrada a 16.646,30 se protegió a 16.722,42. La salida de las 19:00 a 16.603,70 aportó 21,30 USD con 0,5 lotes. La operación avanzó más allá del mínimo local. El programa no cerró en ese mínimo porque el objetivo de ejecución se calcula con D1 y R.

**3 de enero de 2024, 05:11. Compra WS0-1.** Tras un día bajista, H3 barrió 16.531,70 hasta 16.524,40. El minuto volvió a cerrar por encima de 16.532,20, pero solo con medio punto de diferencia. El precio de entrada fue 16.534,90 y el objetivo 16.850,60, máximo del día anterior. El precio se debilitó. A las 17:00 la salida fue 16.434,30 y la pérdida alcanzó 20,12 USD. Ilustra por qué una recuperación válida puede fracasar y por qué una vela superior abierta todavía puede cambiar.

**8 de mayo de 2024, 16:31. Compra WS2-4.** La apertura H1 de 17.991,17 tenía una mecha hasta 17.979,67. Al cierre de las 16:30 el precio pasó de 17.982,42 a 17.997,42, cruzando el pivote de 17.994,04. Ninguno de los tres primeros patrones fue suficiente. Se aceptó el patrón PO3 con entrada a 17.996,89, stop en 17.936,91 y objetivo en 18.116,85. La ejecución de salida fue a 18.116,89, con 72,00 USD de beneficio. El código comprueba que la mecha exista al cierre de confirmación. Cuando ambos hechos aparecen en un mismo minuto, el OHLC por sí solo no permite conocer la trayectoria exacta dentro de él.

**5 de marzo de 2025, 16:33. Venta WS2-3.** En M15 la segunda vela superó 20.399,60, alcanzó 20.423,50 y terminó de nuevo dentro. En la tercera, el extremo opuesto de 20.337,60 seguía libre cuando se perdió el pivote de 20.358,40 al cierre. La salida temporal dejó 6,08 USD. El mínimo del primer rango sirve para descartar una incorporación tardía. El objetivo D1 que quedó fijado al abrir la orden estaba en 20.032,90.

### Una jornada posterior a la fijación de las reglas

El [15 de diciembre de 2026](resultados/mt5/WS_Posterior.htm) se dieron ambos sentidos en una misma jornada. La prueba aislada arranca en 10.000 USD y usa ticks reales. Los precios de los ejemplos son de servidor.

**05:04. Compra WS0-1.** Tras una D1 bajista, la H3 en curso perforó 25.966,50 hasta 25.960,40. El máximo de referencia de 26.154,00 seguía pendiente. El pivote de las 05:00 quedó en 26.068,60. El cierre pasó de 26.053,60 a 26.073,30. La compra se ejecutó en 26.074,00 con stop en 25.751,60 y objetivo en 26.698,80. La orden de cierre de las 17:00 se ejecutó a 26.023,90. Con 0,1 lotes perdió 5,01 USD.

**21:28. Venta WS3-2.** El cierre quedó por debajo del centro de la jornada disponible, 26.073,20, y de la apertura H3, 26.044,80. En M5 se barrió 26.033,20 hasta 26.052,10. El cierre M1 pasó de 26.004,20 a 25.993,20, atravesando el pivote de 25.998,20. La venta se ejecutó a 25.994,60 con el mismo volumen de 0,1 lotes. La salida temporal a 25.909,60 aportó 8,50 USD. El balance del día fue +3,49 USD. La segunda entrada obedece a otra franja y a una señal nueva. El cálculo del volumen usa el patrimonio disponible después de la pérdida.

### Por qué un día con poco horario sí cuenta

El 9 de enero de 2025 el [calendario del servidor](resultados/calendario.csv) tiene 931 barras, de 01:00 a 16:30. La primera entrada estadounidense admisible sería a las 16:31. Ya no hubo cotizaciones. La versión completa había comprado a las 05:12. La señal usó una tercera vela H3, la barrida del mínimo de 21.106,74 en M15 hasta 21.104,62 y un cierre de 21.107,99, por encima del pivote de 21.107,87. El cierre por stop a las 10:04:06 perdió 33,86 USD. El [control sin Asia](resultados/controles/mt5/PruebaSinAsia.htm) se quedó sin entrada ese día. Esta comparación muestra el coste de exigir cobertura incluso en una jornada con horario reducido. No se programó una excepción para esa fecha.

## 6. Qué se comprobó

El [protocolo](estudio/protocolo.md) conserva la prueba inicial que perdió dinero. Los resultados incluyen las sesiones malas, y la revisión se identifica como posterior a la inspección de 2026. La [ficha de índices de IC Markets EU](https://www.icmarkets.eu/en/trading-markets/indices) explica las condiciones del CFD. El [horario del bróker](https://www.icmarkets.eu/en/trading-pricing/trading-hours) puede cambiar. La [documentación del probador sobre ticks](https://www.metatrader5.com/en/terminal/help/algotrading/tick_generation) explica la diferencia entre precios generados y reales. Los importes de esta entrega salen de los informes locales del Probador.
