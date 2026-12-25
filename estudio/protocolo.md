# Protocolo de la versión 1.00

Se fijaron las reglas el 14 de diciembre de 2026 antes de medir el resultado de 2026. La fecha de corte de las cotizaciones locales es el viernes 11 de diciembre de 2026, último día completo de la semana anterior. Los ficheros de precios y los recuentos de barras ya se habían descargado para revisar disponibilidad y formato.

- Desarrollo exploratorio de 2019 a 2023. Se compararon símbolos, franjas, filtros de dirección y riesgo. Las combinaciones de la exploración se solapan y se escoge una de ellas. Sus estadísticas tienen sesgo de selección.
- Validación de 2024 y 2025. Se usó para simplificar las sesiones, fijar la distancia de protección y comprobar el efecto de las horas de entrada y salida. Se considera parte del ajuste.
- Reserva temporal desde el 1 de enero al 11 de diciembre de 2026 inclusive. No se usa para escoger las reglas. Las pruebas adicionales sobre este tramo se identifican como tales.
- USTEC, minuto, capital hipotético de 10 000 USD, apalancamiento nominal 1 a 30, riesgo máximo previsto por entrada del 0,40 %, una posición a la vez. Sin martingala, máximo dos entradas por día. Se informan por separado los días con barras y los días con entradas. El corte final del Probador es exclusivo.
- Se contrasta el cálculo rápido con el Probador de Estrategias, diferenciando OHLC de un minuto de ticks reales. En la réplica rápida una vela que alcanza stop y objetivo se resuelve en contra de la posición. Se evalúan costes extra y un control horario sin filtrado de ruptura y barrida.
- Criterio de la prueba histórica para el periodo reservado con ejecución de MT5. Beneficio neto positivo y al menos una apertura cada día con cotización de USTEC. Se muestran también las medias y las excepciones. En caso de fallo se conserva el resultado y cualquier modificación se identifica como investigación posterior.

| Fichero | SHA-256 previo a la prueba reservada |
|---|---|
| WSCore.mqh | 6AF56FE2159BA06CA5860648B8471925E4E70D9F5137B0C526329D45AED56025 |
| WS_Velas.mq5 | C4B7B972D15CFA268745D218D07B606DEBCA6A881C071D0334A4BDD1F30281D0 |
| WS_Velas.ex5 | B61CFAE28D2A71A40A48DB9B74BB80DE4311FC502FE63E2C044EFDA1430C8A70 |

## Revisión 1.10

El primer resultado con ticks de la reserva de 2026 fue de −141,23 USD en la versión 1.00. Se revisó la exigencia de confirmación superior, se limitó la distancia al extremo de la hora y se admitió una segunda oportunidad en la hora siguiente si faltaba la ruptura de apertura. Desde ese momento **2019–2026 forma parte de la investigación**. Las pruebas sobre esos datos miden el comportamiento histórico tras ajustar. No constituyen una validación independiente.

Se fijó esta revisión antes de medir 2017 y 2018. Diciembre de 2018 también aporta el arranque de la prueba de 2019. El control es retrospectivo y no demuestra una ventaja futura. El bróker facilita ticks en este entorno a partir del 27 de noviembre de 2023.

El primer intento desde enero de 2017 se interrumpió. La exportación muestra unas 23 barras por día al principio de 2017, una por hora. El 3 de abril tiene 133 y desde el 4 de abril hay datos de minuto. El primer spread distinto de cero está en el minuto del 10 de mayo a las 08:40. Por tanto se muestra la réplica desde el 11 de mayo, primer día completo después de ese cambio. Se conserva el [inventario de todas las jornadas](../resultados/calendario.csv), también las descartadas.

El Probador de MT5 volvió a generar gigabytes de archivos temporales sin producir un informe al empezar el 10 de abril y el 11 de mayo de 2017. Se interrumpió para proteger el espacio en disco. En las comprobaciones adicionales de mayo y agosto el último punto registrado fue la inicialización, antes de la primera señal. No se conoce la causa exacta. **El resultado de MT5 para el control corresponde solo al año 2018**. El resultado parcial de 2017 en la réplica fue negativo y se informa aparte en unidades de riesgo. No se imputan operaciones de la réplica al Probador.

La extensión del 14 de diciembre se calculó después, con el mismo ejecutable. El EA no se reajustó. Es una fecha posterior al corte de datos, con una única entrada. Se muestran por separado la ejecución desde 2024 hasta ese día y el día aislado con 10.000 USD iniciales. Los dos ensayos originales con retraso terminaron el día 11.

| Fichero | SHA-256 previo al control anterior |
|---|---|
| WSCore.mqh | 7D1E7454B054B433CE4F2F76F5B1DF22AAEE59AB98BE16ADA33BEA1D5583924F |
| WS_Velas.mq5 | 8792D279139BB44C85FCAE77126E6EA6E652E187900BA030BC4B9685126CB2EB |
| WS_Velas.ex5 | D65DE3412CDA64B8F79507B78821462E0341ADFD07FCB2E2AA6AD0E78CC5F66F |

## Seguimiento de la versión fijada

El paquete del 15 de diciembre, conservado en el equipo de origen, tiene la huella SHA-256 `8A3D43C4129F7C0DE74EB777FDA6F3B83A347B6AA9CA169347F254CA80DBEE37`. El 17 se comprobaron el código, el ejecutable y los parámetros contra esa copia. Se volvió a consultar el histórico desde una copia portátil distinta, con permiso de inversor. Los 6.380 minutos solapados con las últimas barras conservadas coincidieron en fecha, OHLC y spread. Las nuevas sesiones del 15 y del 16 aportaron 1.380 y 1.378 minutos.

Se midieron por separado las dos sesiones del 15 y el 16 con 10.000 USD, sin retraso adicional, con 150 ms y con un segundo. Se repitieron también las pruebas desde 2024, desde 2026 y desde 2018 con la nueva fecha final, el 17 de diciembre a las 00:00 del servidor, exclusiva. Se contrastaron depósitos de 5.000, 7.500, 10.000 y 20.000 USD en 2026 con el mismo 0,40 %. Los depósitos son escenarios para medir el efecto del mínimo de lote. El resultado de la estrategia se conserva con 10.000 USD.

En las cuatro comparaciones con ticks se repitieron todas las filas anteriores hasta su respectivo corte. En OHLC M1 se repitieron las 3.871 ejecuciones previas. En el cargo por la noche del 5 de diciembre de 2018, MT5 pasó de −2,88 a −2,84 USD. La diferencia se trasladó al saldo desde la operación 408, por lo que solo las 407 primeras filas son idénticas en todos los campos. Véanse [el contraste de cortes](../resultados/comparacion_cortes.csv) y [el programa de comprobación](cortes.py).

Los controles del 17 utilizan copias específicas del Probador. Uno recompila la lógica completa. Los demás comprueban qué cambia al quitar la confirmación local, prescindir de la mecha PO3, omitir Asia, omitir la tarde o restringir la negociación a la primera hora estadounidense. Se mantienen los mismos ticks, saldo inicial, costes del Probador y fechas. Las intervenciones se usan para interpretar la estrategia. Ninguna sustituye al ejecutable publicado. Se contrastan también la generación OHLC y una demora adversa de cinco segundos.

### Criterio para la jornada siguiente

Se fija antes de la apertura estadounidense del 17 de diciembre de 2026, sin haber leído las cotizaciones de ese día para el estudio. Se mantendrá el mismo ejecutable y el mismo archivo SET. Una vez terminada la sesión se probará por separado el 17 y, de forma acumulada, el periodo del 15 al 17, con 10.000 USD, riesgo del 0,40 %, ticks reales y retraso adicional cero. Se comprobarán también 150 ms y un segundo para el tramo de tres días. Se publicarán las pérdidas o ausencias si las hubiera. El día ya había empezado al redactar esta previsión. Será una simulación histórica posterior al cierre, sin órdenes en mercado, y no se contará como una jornada completa el 18 mientras esté en curso.
