# Velas WS · Asesor experto para MetaTrader 5

**Versión 1.10 · USTEC · 17 de diciembre de 2026**

[Ver el informe interactivo](Informe.html) · [Estudiar el método](METODO.md) · [Revisar las 32 pruebas](resultados/resumen.csv) · [Consultar los 6 controles](resultados/controles/resumen.csv) · [Reproducir la investigación](estudio/LEEME.md)

El EA obtuvo un beneficio neto de **1.609,87 USD** con una o dos entradas en **cada una de las 766 jornadas cotizadas** del 1 de enero de 2024 al 16 de diciembre de 2026. El capital simulado pasó de 10.000,00 a 11.609,87 USD. Es un resultado histórico después de ajustar las reglas. Sigue pendiente demostrar una ventaja en operativa futura.

El robot combina una barrida o una mecha opuesta a la expansión con la ruptura de un pivote de un minuto por cierre. Se ejecuta al siguiente precio disponible. Tiene salidas por stop, objetivo y tiempo. Evita la martingala, el aumento de volumen para recuperar pérdidas y las entradas de relleno. Si el mercado no da una señal válida puede pasar una jornada sin operar.

## Cómo usar los archivos

- [Informe.html](Informe.html) funciona sin servidor y sin conexión en un navegador moderno. Elige la prueba en la parte superior. Pulsa una fecha en la curva o selecciona una franja. En **Contexto** y **Ruptura M1** el resultado permanece oculto. En **Recorrido** se muestra la ejecución, el stop, el objetivo y la salida.
- [WS_Velas.ex5](WS_Velas.ex5) es el programa compilado para MT5. [WS_Velas.mq5](WS_Velas.mq5) gestiona datos, permisos, tamaño y órdenes. [WSCore.mqh](WSCore.mqh) define la estrategia y las ventanas horarias. Los tres archivos van juntos en `MQL5\Experts\VelasWS`.
- [WS_Velas.set](WS_Velas.set) contiene los parámetros de las pruebas. En el equipo de origen está instalado como `MQL5\Profiles\Tester\VelasWS_USTEC.set`.
- [METODO.md](METODO.md) enlaza las clases con las reglas y desarrolla ejemplos concretos. [El protocolo](estudio/protocolo.md) identifica la versión que perdió en la reserva, cuándo se revisó y qué datos quedaron disponibles después.

El asesor ya está copiado en la carpeta de datos del MT5 de este equipo. **Permiso = 0** lo restringe al Probador. No se conectó a un gráfico en vivo ni se activó el trading algorítmico. Se usaron terminales portátiles separados, con [acceso de inversor de solo lectura](https://www.metatrader5.com/es/terminal/help/startworking/authorization), para descargar cotizaciones y probar la estrategia.

### Repetir el resultado principal

1. En MetaTrader 5 abre el Navegador. Actualiza la lista de asesores y selecciona **VelasWS → WS_Velas**. Si acabas de instalar los archivos en otro equipo puedes reiniciar el terminal.
2. Abre el Probador de Estrategias con **Ctrl+R**. Elige una prueba individual, símbolo **USTEC** de IC Markets EU con dos decimales y periodo **M1**.
3. Selecciona **Cada tick basado en ticks reales**, desde el **01/01/2024** hasta el **17/12/2026**. La fecha final en la configuración es exclusiva. Así se incluye el 16 de diciembre completo.
4. Usa depósito inicial de **10.000 USD**, apalancamiento **1:30**, retraso cero y optimización desactivada. Carga el archivo de parámetros o conserva los predeterminados. Comprueba que `Permiso` siga en 0.
5. Inicia la prueba. Contrasta los datos con [el informe original de MT5](resultados/mt5/WS_Reciente.htm), [las operaciones](resultados/auditoria/WS_Reciente_operaciones.csv) y [el calendario diario](resultados/auditoria/WS_Reciente_dias.csv). Una revisión posterior del histórico o de la ficha del contrato por parte del bróker puede alterar las cifras.

La divisa y el apalancamiento de las pruebas coinciden con los del acceso de lectura. El depósito es una hipótesis de trabajo. Los resultados se expresan en USD y no representan el saldo ni la actividad de la cuenta del usuario.

## Resultados del Probador

Cada fila comienza de nuevo en 10.000 USD. Los intervalos se solapan y **no se suman**. El factor de beneficio se calcula con las ganancias y las pérdidas netas de las operaciones cerradas. La caída es la reducción relativa máxima de patrimonio del Probador, que incluye posiciones abiertas.

| Periodo y prueba | Beneficio neto | Factor | Caída | Entradas | Días cubiertos |
|---|---:|---:|---:|---:|---:|
| [2024–16 dic 2026 · ticks reales](resultados/mt5/WS_Reciente.htm) | +1.609,87 | 1,131 | 4,21 % | 1.256 | 766 / 766 |
| [Mismas fechas · 150 ms](resultados/mt5/WS_Reciente_150ms.htm) | +1.601,56 | 1,131 | 4,26 % | 1.256 | 766 / 766 |
| [Mismas fechas · 1 s](resultados/mt5/WS_Reciente_1s.htm) | +1.405,43 | 1,115 | 4,55 % | 1.256 | 766 / 766 |
| [Mismas fechas · 5 s](resultados/mt5/WS_Reciente_5s.htm) | +1.324,90 | 1,109 | 4,87 % | 1.256 | 766 / 766 |
| [Mismas fechas · OHLC M1](resultados/mt5/WS_Reciente_M1.htm) | +1.616,32 | 1,132 | 4,18 % | 1.256 | 766 / 766 |
| [2026 hasta 16 dic · ticks reales](resultados/mt5/WS_Anual.htm) | +374,60 | 1,107 | 3,15 % | 398 | 249 / 249 |
| [2024–2025 · ticks reales](resultados/mt5/WS_2024_2025.htm) | +1.182,89 | 1,143 | 4,21 % | 858 | 517 / 517 |
| [2018–16 dic 2026 · OHLC M1](resultados/mt5/WS_Largo.htm) | +10.829,24 | 1,193 | 6,66 % | 3.875 | 2.315 / 2.315 |
| [2018 · control anterior OHLC M1](resultados/mt5/Control_2018.htm) | +255,19 | 1,053 | 4,61 % | 438 | 258 / 258 |
| [14 dic 2026 · sesión adicional](resultados/mt5/WS_Diciembre.htm) | −18,12 | 0,000 | 0,46 % | 1 | 1 / 1 |
| [15 y 16 dic 2026 · tras fijar las reglas](resultados/mt5/WS_Posterior.htm) | +12,25 | 3,445 | 0,30 % | 4 | 2 / 2 |
| [v1.00 · reserva 2026 hasta 11 dic](resultados/v100/mt5/Reserva_2026.htm) | −141,23 | 0,965 | 5,59 % | 452 | 246 / 246 |

En la prueba principal, 276 jornadas tuvieron una entrada y 490 tuvieron dos. Una jornada es una fecha del servidor con al menos una barra M1 de USTEC, incluidos cierres tempranos. Una apertura y su cierre forman una sola operación. Los festivos sin barras y los fines de semana sin mercado quedan fuera del denominador.

El [desglose anual](resultados/anual.csv) muestra unos beneficios de 768,44 USD en 2024, 414,45 en 2025 y 426,98 en 2026 dentro de la misma prueba. Al reiniciar 2026 con 10.000 USD, aportó 374,60 USD. El tamaño depende del patrimonio y del paso de volumen de 0,1 lotes.

### Qué ocurrió después de fijar la estrategia

El 15 de diciembre se guardó una copia del asesor, los ajustes y los resultados hasta el 14. Al repetir la prueba desde 2024 coinciden íntegramente las 1.252 operaciones anteriores al día 15. Las cuatro adicionales aportaron 12,94 USD con el saldo acumulado. Con 10.000 USD iniciales, el 15 y el 16 aportaron respectivamente +3,49 y +8,76 USD. La prueba aislada sumó +12,25 USD también con [150 ms](resultados/mt5/WS_Posterior_150ms.htm) y +12,12 USD con [un segundo](resultados/mt5/WS_Posterior_1s.htm). Son simulaciones con precios posteriores a la fijación de las reglas. Cuatro operaciones son insuficientes para demostrar rentabilidad futura. [Comparar con los libros anteriores](resultados/comparacion_cortes.csv).

### Cuándo falla la frecuencia diaria

Pruebas de 2026 al 16 de diciembre con ticks reales, sin retraso añadido y manteniendo el riesgo en el 0,40 %.

| Depósito | Neto USD | Retorno | Entradas | Media diaria | Jornadas operadas | Sin entrada |
|---|---:|---:|---:|---:|---:|---:|
| [5.000 USD](resultados/mt5/WS_Capital5000.htm) | +134,01 | 2,68 % | 201 | 0,81 | 125 / 249 | 124 |
| [7.500 USD](resultados/mt5/WS_Capital7500.htm) | +36,28 | 0,48 % | 321 | 1,29 | 198 / 249 | 51 |
| [10.000 USD](resultados/mt5/WS_Anual.htm) | +374,60 | 3,75 % | 398 | 1,60 | 249 / 249 | 0 |
| [20.000 USD](resultados/mt5/WS_Capital20000.htm) | +824,94 | 4,12 % | 398 | 1,60 | 249 / 249 | 0 |

El 5 de enero, con 4.988,50 USD de saldo en la primera simulación, el presupuesto para una entrada era de 19,954 USD. La señal de las 16:36 exigía 20,776 USD incluso con el lote mínimo. En cada jornada sin operar de las dos pruebas menores, todas las entradas de referencia de 10.000 USD superaban el presupuesto del saldo de apertura. La prueba con 5.000 USD encontró una hora alternativa el 29 de octubre. Se puede [comprobar el cálculo diario](resultados/capital_diario.csv) y navegar por las ausencias en el visor. No se ha aumentado el riesgo para forzar la frecuencia.

## De dónde viene el beneficio

Las tablas agrupan las mismas 1.256 operaciones de la prueba de 2024 al 16 de diciembre de 2026 de dos maneras distintas. Esta atribución indica qué operaciones ganaron. Para estimar qué ocurre si se elimina una regla hay que volver a ejecutar la prueba, ya que el EA puede encontrar otra entrada.

| Franja | Operaciones | Neto USD |
|---|---:|---:|
| Asia | 241 | −360,74 |
| Londres en Viernes Santo | 1 | −1,33 |
| Apertura y segunda ventana de Nueva York | 524 | +1.259,46 |
| Tarde de Nueva York | 490 | +712,48 |

| Patrón de activación | Operaciones | Neto USD |
|---|---:|---:|
| Barrida de H1, H3 o H4 | 446 | +278,33 |
| Barrida de M5 o M15 | 270 | −89,32 |
| Tercera vela | 233 | +67,14 |
| PO3 | 307 | +1.353,72 |

El mayor aporte llegó de la confirmación PO3, que no requiere un CRT completo. De las 1.256 operaciones, 943 salieron por tiempo, 230 por stop y 83 por objetivo. Las 778 compras aportaron 479,41 USD y las 478 ventas, 1.130,46 USD.

### Comparación de reglas

Se recompilaron seis programas para el Probador y se repitieron con el mismo historial de ticks, sin demora y con 10.000 USD. El primer control reprodujo todas las operaciones del EA original. Los demás son variantes para estudiar el método. Ninguna está instalada en el terminal habitual.

| Prueba de 2024 al 16 de diciembre de 2026 | Neto USD | Factor | Caída | Entradas | Días sin entrada |
|---|---:|---:|---:|---:|---:|
| [Control completo](resultados/controles/mt5/PruebaBase.htm) | +1.609,87 | 1,131 | 4,21 % | 1.256 | 0 |
| [Sin pivote, cuerpo ni confirmación local](resultados/controles/mt5/PruebaSinLocal.htm) | +827,55 | 1,061 | 6,82 % | 1.427 | 0 |
| [Sin admisión por mecha PO3](resultados/controles/mt5/PruebaSinPO3.htm) | +268,51 | 1,024 | 8,01 % | 1.225 | 11 |
| [Sin la franja de Asia](resultados/controles/mt5/PruebaSinAsia.htm) | +2.330,62 | 1,190 | 4,65 % | 1.255 | 1 |
| [Sin la entrada de tarde](resultados/controles/mt5/PruebaSinTarde.htm) | +883,25 | 1,094 | 5,12 % | 766 | 0 |
| [Solo 09:31–10:29 de Nueva York](resultados/controles/mt5/PruebaApertura.htm) | +1.716,62 | 1,187 | 5,25 % | 762 | 4 |

Conservar Asia permite operar el 9 de enero de 2025, cuya última barra fue la de las 16:30 del servidor. La entrada de ese día perdió 33,86 USD. Al retirar la tarde siguió habiendo una señal en cada jornada y se perdió parte del beneficio. Al retirar PO3 aumentaron tanto la caída de patrimonio como el número de días sin operar. El resultado depende especialmente de este patrón. Los [libros diarios emparejados](resultados/controles/diario.csv) y los [días sin entrada](resultados/controles/sin_entrada.csv) permiten comprobar esas diferencias.

La restricción a la apertura que se estudia en las clases 6 y 41 habría dejado cuatro días sin entrada. El asesor completo cubrió esas fechas con una señal de Asia, una de Londres por Viernes Santo y dos entradas en la segunda ventana estadounidense. En la última jornada hubo además una operación de tarde. En los [intervalos de diferencias diarias](resultados/controles/resumen.csv), cuatro de los cinco cambios son compatibles con un efecto de ambos signos. Son pruebas sobre histórico ya estudiado, sin corrección por el número de variantes.

La [réplica rápida](resultados/controles_R.csv) permite repetir la simulación desactivando partes de la lógica. En 2019–2026 hasta el 11 de diciembre la estrategia completa sumó 194,09 R. Quitar el pivote y la confirmación local dejó 142,27 R. Prescindir de la sesión asiática mejoró el tramo reciente, pero redujo el resultado de todo el periodo a 167,42 R y dejó el 9 de enero de 2025 sin entrada. Sin PO3 hubo 34 jornadas sin entrada. Sin la franja de tarde se cubrieron todos los días con una sola entrada y se obtuvieron 146,76 R. Una R es la distancia inicial al stop de cada operación. Estos ensayos usan un spread aproximado por minuto y miden la suma de resultados normalizados. La contabilidad en dólares se toma exclusivamente de MT5.

## Qué podría salir mal

- **Sesgo de ajuste.** El primer modelo perdió en la reserva de 2026. La versión entregada se modificó después de observar esa pérdida. El control de 2018 se calculó después de congelar el código y fue positivo por un margen estrecho. Quitar sus cinco mejores jornadas invierte el signo. En 2017 el Probador no produjo informe utilizable. En la réplica con spread disponible, del 11 de mayo a diciembre, hubo 278 entradas en 166 jornadas y se perdieron 7,67 R. El 14 de diciembre de 2026 se midió fuera del corte inicial y perdió 18,12 USD. Los controles posteriores se muestran por separado.
- **Rachas.** La prueba ampliada acertó el 48,33 % de las entradas. Hubo ocho pérdidas consecutivas, una jornada de −87,57 USD y 130 jornadas seguidas por debajo del máximo del saldo diario. El 58,63 % de las [ventanas de 20 días](resultados/ventanas.csv) fue positivo. El peor tramo de 60 jornadas perdió un 3,51 %.
- **Incertidumbre.** La media diaria observada fue +2,10 USD. En 20.000 remuestreos por bloques de cinco días, el intervalo central del 95 % para la media fue de −0,35 a +4,56 USD. Incluye cero y no corrige la selección de las reglas. Tampoco constituye una predicción. Al quitar los cinco mejores días quedaron +1.105,91 USD sin cambiar el tamaño de las operaciones posteriores.
- **Costes.** El Probador usó los precios de compra y venta del histórico. En la prueba ampliada reportó cero comisiones y cero swaps. A volumen fijo, sumar 1 USD por lote de ida y vuelta deja +1.268,77 USD. Con 5 USD adicionales pasa a −95,63 USD. El punto de equilibrio son 4,720 USD adicionales por lote. Hay más escenarios en [sensibilidad](resultados/sensibilidad.csv).
- **Calidad de datos.** El informe principal muestra un 99 % de calidad. El [diario](resultados/verificacion/Probador.txt) registra 19 minutos regenerados del 30 de julio de 2025 sobre 1.048.587 minutos del periodo ampliado. Al restar el resultado de ese día quedan +1.596,79 USD. Los OHLC M1 no capturan el mismo recorrido intraminuto que los ticks. [MetaTrader explica la diferencia](https://www.metatrader5.com/en/terminal/help/algotrading/tick_generation).
- **Ejecución.** El 5 de diciembre de 2018 el mercado cerró antes de la salida prevista. La posición se cerró el 6 a la 01:00 y hubo un cargo de financiación. En las pruebas de uno y cinco segundos de retraso, el 31 de marzo de 2026 una orden de cierre llegó después de que se alcanzara el objetivo. Cada libro registra una única salida. Los avisos y los resultados se conservan.

## Límites operativos

El EA usa la hora del servidor, un símbolo USTEC con dos decimales y el contrato que se detalla en [la ficha local](resultados/verificacion/contrato.json). Su protección se calcula a partir de un presupuesto del 0,40 % de patrimonio por entrada. El stop se envía al abrir. Un hueco de precio o el retraso de ejecución pueden superar ese presupuesto. En la prueba de un segundo el riesgo nominal tras la ejecución superó el 0,40 % ocho veces, hasta un 0,494 %. En dos entradas, el objetivo quedó por debajo de 1R respecto al precio finalmente ejecutado. Con cinco segundos de retraso hubo 29 entradas por encima del presupuesto. No hay un límite de pérdida diaria garantizado. Véanse [el análisis de ejecución](resultados/ejecucion.csv) y [los precios de cada par de órdenes](resultados/ejecucion_detalle.csv).

El asesor redondea hacia abajo, comprueba el margen y descarta la señal si el mínimo del contrato excede el presupuesto. Una cuenta más pequeña podría operar con menor frecuencia. Por ejemplo, el 22 de septiembre de 2026 a las 16:31, la distancia al stop fue de 380,28 puntos. Sumada la reserva de 1 USD por lote, el mínimo de 0,1 lotes requería un presupuesto de 38,128 USD. Al 0,40 % esa entrada concreta exigía un patrimonio de 9.532 USD, antes de comprobar el margen. Es un umbral de esa señal y no una recomendación de depósito.

El EA no abre una segunda posición si ya hay una en USTEC. No se debe mezclar su gestión con otras operaciones de USTEC en una cuenta de compensación. Usa un identificador de operaciones propio que debe ser único.

La opción `Permiso=0` restringe el EA al Probador. `Permiso=1` solo permite una cuenta de demostración fuera del Probador. `Permiso=2` permite ejecución fuera del Probador, también en cuenta real, sujeta a permisos del terminal y del servidor. La entrega conserva el valor 0. Los CFD apalancados implican riesgo de pérdida. La [ficha del bróker](https://www.icmarkets.eu/en/trading-markets/indices) y [sus horarios](https://www.icmarkets.eu/en/trading-pricing/trading-hours) pueden cambiar.
