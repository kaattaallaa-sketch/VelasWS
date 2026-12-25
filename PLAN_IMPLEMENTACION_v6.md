# Plan de implementacion metodologica VELAS — revision 6
## Objetivo rector
Comprender el trabajo pendiente del precio y construir mejores operaciones. El patron es evidencia, no la unidad de decision. V1.11 congelada como referencia economica.
## Fuentes y contrato
- Clase 52 (7xd4rlHTCCk), 03:06–04:13: inicio, continuacion y ultimo tramo; el objetivo superior pendiente permite nuevas incorporaciones; extremos de velas y escalas fractales. https://www.youtube.com/watch?v=7xd4rlHTCCk
- Clase 58 (qrSb4Cjlgo8), 03:01–04:16: interpretar precio, manipulacion y nuevas oportunidades; 10:03–12:47: no aferrarse al destino final (pasaje localizado en ronda anterior).
- Clase 57 (754dbhz7hEU), 03:13–04:18: fractalidad no equivale a mismos horarios para todos los activos.
- Capitulo 5 del autor, contraste publico: https://en.rattibha.com/thread/1845088287477645518 ; versiones de continuacion: barrida local en PO3 nuevo; barrida al final de vela anterior; ultimo tramo tras barrida previa. Verificar detalles contra transcripcion antes de codificar. No exigir nueva barrida universal.
- METODO.md y VelasFX/metodo/06_Recorrido_y_riesgo.md y 14_Contexto_y_descartes.md: contexto, proteccion y destino; ejemplos Forex no trasladan automaticamente parametros a USTEC.
## Modelo minimo de decision
1. Identificar origen, direccion hipotetica, trabajo realizado y pendiente, invalidacion y escala. Conservar identidad al cambiar vela o cerrar trade. Distinguir destino estructural de objetivo monetizable. PO3 sin CRT explicito no se elimina.
2. Observar apertura nueva y secuencia de incursiones; distinguir barrida anterior de barrida nueva y confirmacion posterior. No usar OHLC futuro ni inventar orden intraminuto.
3. Construir oportunidad: inicio, continuacion o tramo final. Elegir escala segun papel (orientacion, recorrido, ejecucion), no votacion de temporalidades. Un obstaculo local no equivale a inversion superior.
4. Evaluar recorrido restante y proteccion propia de la incorporacion; no imponer 2R ni recortar automaticamente al primer extremo. Mantener ejecucion base cuando no exista alternativa defendible. Separar hechos de hipotesis de ingenieria.
5. Gestionar consumo de referencias y cambio de contexto sin ampliar riesgo inicial. No confundir cierre de trade con fin del movimiento.
## Orden de implementacion
A. Primera prioridad: oportunidad de continuacion dentro de idea persistente. Reutilizar V47/V49/V50/V51 y shadow_renewal; registrar cronologia de barrida, apertura y confirmacion. Comparar oportunidades adicionales y sustituidas frente a V1.11; mantener riesgo y ventanas inicialmente.
B. Proteccion y recorrido conjuntamente, a partir de casos concretos; medir cambios aislados y combinados.
C. Gestion durante operacion y nuevas incorporaciones; una posicion simultanea inicialmente.
D. Robustez transversal, no proyecto separado: adversariales variados, simetria, prefijos causales, ejemplos de clases, costes, frecuencia y periodos; MT5 ticks reales para candidatos.
## Protocolo obligatorio
Fuente y pasaje -> discrepancia -> hipotesis -> cambio aislado -> ejecucion completa -> comparacion -> decision registrada. No cerrar por mero lanzamiento. No afirmar resultados sin salida verificable. Si hay bloqueo registrar evidencia. No crear observadores o filtros sin utilidad operativa definida.
## Referencia congelada
C++ 3425 operaciones, 242.02R, PF 1.268, DD 13.86R, 2050 dias; 2019-23 164R, 2024-26 78.02R. MT5 2024-26: 1248 operaciones, 2732.24 USD, PF 1.223, DD equidad 455.06 USD. Verificar informes antes de promocion. Todo 2019-2026 es investigacion ya inspeccionada, no muestra independiente.
## Criterio de avance
Comparar beneficio, expectativa, frecuencia, DD, costes y estabilidad; no promocionar por mejora agregada aislada. Conservar originales. No confundir pruebas sinteticas con rentabilidad.
## Registro
R0: plan inicial. R1: lectura directa de pasajes clases 52, 58, 57; contraste publico capitulo 5. Reformulacion hacia continuacion causal y distincion destino/objetivo. Pendiente verificar variantes completas en transcripcion y videos 61/66; no se ha cambiado motor operativo en esta ronda.

## Contrato de traduccion: intencion, confirmacion y ejecucion
Fuentes locales: METODO.md secciones 1-4; ../VelasFX/metodo/05_Confirmacion.md y 06_Recorrido_y_riesgo.md. Los numeros de clase de cada inventario deben verificarse antes de cruzarlos.
- La direccion se formula antes de bajar al marco de ejecucion. Un breaker aislado no crea ni revoca la tesis superior.
- Registrar incursiones pertinentes y el giro contrario que precede al extremo; actualizar el disparador si aparece otro extremo y otro giro. No reutilizar cruces anteriores al armado.
- Separar recuperacion del rango, evidencia de intencion y disparo ejecutable. Comparar cierre M1 (base) con orden stop causal tras barrida; no asumir que el profesor exige siempre cierre del disparador. Resolver orden intraminuto mediante ticks; si no existe orden verificable, diferir.
- Elegir M5 o M1 antes del cruce segun recorrido y proteccion disponibles. Nunca reclamar retrospectivamente una entrada anterior.
- La ventana de entrada no es necesariamente la ventana de salida. Conservar ambas como conceptos separados.
- Tras un intento fallido, una nueva incursión y señal pueden justificar otro intento si la tesis sigue valida. No promediar perdidas ni aumentar exposicion; mantener limites de riesgo inicialmente.
## Continuacion: condiciones y contraejemplos
Capitulo 5 del autor, apartados 6, 12-18: https://threadreaderapp.com/thread/1845088287477645518
A: nueva vela, barrida local pertinente, incorporacion posterior. B: barrida al final de vela previa, fallo de swing en nueva vela, sin exigir barrida duplicada. C: tramo avanzado con barrida previa pertinente y destino pendiente; el ejemplo de 1R es contextual, no regla universal. Si faltan barrida previa y nueva, no declarar A/B validas. No generalizar C para justificar cualquier PO3.
Capitulo 2: https://en.rattibha.com/thread/1830611775068213306 ; capitulo 7: https://en.rattibha.com/thread/1899842715778499053 . Aperturas y tiempo organizan la oportunidad; las ventanas Forex no se copian a USTEC. Las afirmaciones de frecuencia del profesor son hipotesis a contrastar, no probabilidades certificadas.
## Primera entrega operativa y criterios verificables
1. Reconstruir en el motor existente la secuencia origen -> barrida -> giro conocido -> disparo -> ejecucion, con marcas temporales y referencias de precio. Usar ejemplos USTEC de METODO.md y el caso EURUSD 2025-06-03 como control conceptual, no calibracion USTEC.
2. Implementar continuacion A/B primero, C despues de verificar evidencia especifica. Medir señales nuevas, sustituidas, perdidas y motivos de rechazo. No exigir confluencia M5/M15 universal ni eliminar PO3 base.
3. Comparar ejecucion confirmada base con disparo stop causal en rama independiente. Medir mejora de precio, riesgo estructural, recorrido restante, costes y resultados; conservar el presupuesto monetario.
4. Adversariales minimos: barrida posterior al cruce, giro no confirmado, doble toque intraminuto, destino consumido, cambio de vela con barrida previa, intento fallido con tesis valida, simetria. Pruebas como control transversal.
5. C++ para cribado; MT5 ticks reales para validar cambios de ejecucion intrabar y candidatos economicos. No afirmar mejora por simulacion OHLC que no pueda reproducir la secuencia.
## Registro R2
Revisadas secciones de METODO.md y documentos 05/06, y capitulos publicos 2/5/7. Se incorpora contrato de confirmacion y ejecucion y contraejemplos. No se ha modificado el EA ni ejecutado backtest: ronda documental. Pendiente lectura directa completa de videos 61/66 y contraste de numeracion entre inventarios.

## R3: direccion, geometria del movimiento y seleccion contextual
Fuentes: ../VelasFX/metodo/04_Direccion.md (clases 45 y 40), 14_Contexto_y_descartes.md (casos 38,39,40,41,42,65); capitulo 4 original https://threadreaderapp.com/thread/1837851757650608569.html ; capitulos 5 y 7. Los casos Forex son controles conceptuales, no calibracion USTEC.
- Inventariar referencias vivas por identidad y genealogia. Separar rango original, extremo real de incursión, apertura y cierre de confirmacion. No contar niveles coincidentes como votos independientes. Conservar referencias antiguas validas, no solo a/b/c. Una vela interior no aporta direccion por si sola.
- Distinguir hipotesis provisional, retorno confirmado, retorno invalidado y destino consumido. Cierre exterior se evalua en el marco pertinente; un stop local no invalida necesariamente la tesis superior. Si ambos extremos fueron consumidos retirar esa referencia, no toda la direccion del mercado.
- Seleccionar escalas por funcion y evidencia disponible antes de entrar. Si H4 no aclara el recorrido, H3 puede aportar una alternativa; no buscar retrospectivamente el marco ganador. Un obstaculo contrario puede exigir esperar, no invertir automaticamente. La resolucion general de conflictos no esta completamente documentada por el profesor.
- Capitulo 4: el autor favorece primer y ultimo cuarto, advierte del tramo medio y distingue proteccion de inicio y continuacion. No convertir esto en filtro universal de 25/75: primero reproducir la geometria que realmente usa. Capitulo 5: continuacion con destino superior pendiente; capitulo 7: apertura, excursion contraria y expansion. Los porcentajes temporales son afirmaciones didacticas a verificar, no probabilidades demostradas.
- Medir por separado posicion dentro del rango de referencia, avance desde extremo real hasta destino y tiempo transcurrido de la vela de ejecucion. Nunca sustituir una medida por otra. Caso 40, 24 octubre 2025: 14.4% en rango original frente a 36.9% desde incursión real. Una nueva apertura puede crear una zona local distinta sin reiniciar avance superior.
- Cada candidato debe producir una accion explicable: incorporar, esperar nueva apertura/giro, mantener idea sin operar, revisar destino, o retirar referencia. No reducir la salida a permitir/prohibir. Conservar la V1.11 cuando la nueva lectura no sea concluyente durante comparacion experimental.
## Casos de aceptacion R3
38 (11 dic 2025): compra perdida y avance 45.4%; esperar sin convertirla en venta. 39 (17 nov 2025): avance 61.6%, esperar nueva evidencia de la madre. 41 (3 oct 2025): H3 alternativa cuando H4 no aclara. 42 (14 oct 2025): continuacion avanzada con destino mas antiguo y proteccion propia; no bloquear solo por avance. 40 (24/27 oct 2025): conservar origen D1 a traves de velas y fin de semana. 65 (14 oct 2024): distinguir barrida hija dentro de madre de salida efectiva. Verificar con datos disponibles en cada instante.
## Entrega siguiente
Antes de ampliar memoria, auditar DecideK/WSCore y trazar una operacion base y una oportunidad omitida con las tres coordenadas anteriores y referencias conocidas. Implementar una alternativa de incorporacion concreta, no un clasificador independiente. Comparar nuevas/sustituidas/perdidas, frecuencia por dia elegible, expectativa, beneficio y DD por periodo; mantener presupuesto de riesgo y no forzar entradas. Si el cambio es intrabar, validar secuencia en MT5 ticks reales. No promover por concordancia con seis casos ni por rentabilidad agregada.
## Registro R3
Revisados documentos 04/14 y capitulos publicos 4/5/7. Se incorpora geometria contextual y persistencia de referencias. Sin cambios de EA ni backtest en esta ronda documental. Pendiente verificar videos 61/66 directamente.

## R4: evidencia visual directa y economia de la lectura
Se inspeccionaron los ocho JPG de estudio/v39. El nombre de carpeta no certifica el numero de clase en otro inventario.
- 00-14-20: DXY mensual, anotacion literal "Solo necesitamos direccion 1 activo y 1 tf". Una referencia clara puede bastar para orientar; no exigir consenso de marcos. No implica ignorar obstaculos ni ejecutar en ese mismo marco.
- 00-15-00 y 00-25-00: DXY y EURUSD mensuales. El cambio de activo y escala es parte de la exploracion visual; no prueba correlacion fija ni autoriza importar DXY a USTEC como filtro.
- 00-34-40: EURUSD M5, zonas anidadas y trayectoria dibujada de retroceso y expansion. Separar escenario proyectado de precio observado; el dibujo no demuestra una entrada ni su resultado.
- 00-36-20 y 00-38-00: EURUSD D1 con referencia 1M superior; en la segunda aparece zona 1D y nivel intermedio. Mantener referencias de origen y destino aunque cambie la escala de visualizacion. Distinguir niveles intermedios de destino final.
- 00-55-00: EURUSD D1, referencia marcada 2D; 01-05-40: futuro 6B, varios extremos horizontales historicos. Los marcos personalizados y referencias antiguas son opciones de lectura, no obligacion de ampliar indiscriminadamente el universo.
## Traduccion operativa prioritaria
Una idea debe tener una referencia principal explicable y una ruta de ejecucion, no una puntuacion de confluencia. Usar marcos ya disponibles primero. Mantener referencias alternativas independientes cuando exista conflicto; no fusionarlas ni escoger retrospectivamente la ganadora. Registrar nivel, marco, origen, instante conocido, consumo e invalidacion. Al cambiar de escala conservar identidad y distinguir obstaculo intermedio, objetivo de trade y destino superior. Si falta claridad, esperar sin invertir automaticamente.
Prueba de aceptacion: una referencia superior valida con marco local contrario no debe desaparecer por votacion; un nivel repetido no suma evidencia independiente; al pasar de D1 a M5 no se pierde el destino conocido. Probar luego una incorporacion adicional concreta con el motor base y comparar economia, no solo etiquetas. No usar fotogramas posteriores como datos disponibles antes de entrada.
## Registro R4
Ocho capturas vistas directamente; evidencia visual separada de inferencias de ingenieria. No se verifico audio ni cronologia completa de la clase; no se atribuyen precios exactos ni ejecuciones. Sin cambio EA ni backtest en esta ronda documental.

## R5: estudiar ganadores y reconstruir decisiones, no copiar resultados
Fuente ../VelasFX/metodo/12_Historial_y_cartera.md y Historial_cTrader_64.csv; capturas vistas directamente en ../VelasFX/lab/imagenes.
- 60-8420-752.jpg y 60-9520-752.jpg: estructuras anidadas y zonas de incorporacion. 60-9552-1918.jpg confirma dos compras GBPUSD abiertas, 3 lotes +655.10 USD y 4 lotes +1489.52 USD, total flotante +2144.62 USD, no cierre certificado. Documentacion clase 60: 11 marzo 2025, H4 01:00 incursión 1.28732 a 01:48; H1 03:00 cierre 1.29092 sobre maximo 02:00 1.29034; maximo lunes 1.29466 pendiente durante retroceso H4 05:00; nueva incursión H1 07:00 bajo 1.29237 a 07:00:17.226. Cada incorporacion tiene su propia proteccion. No inferir tickets exactos del dibujo ni copiar lotes.
- 64-5549-830.jpg y 64-5711-tv840.png: EURUSD M5 18 octubre 2024; primer dibujo de venta y posterior compra dibujada desde aproximadamente 06:20 hasta 08:40, objetivo 16.7 pips, stop 5.1 pips, ratio 3.27. La trayectoria alcanza la zona objetivo en el grafico; no es prueba de cierre real. Contrastar secuencia previa sin usar velas posteriores. No atribuir el dibujo a un ticket del historial.
- Historial clase 64: 67 filas, 9 negativas, neto 10696.11 USD; GBPUSD 41 compras neto 8215.76, EURUSD 21 compras 2801.36, 4 ventas -115.51, USDCAD 1 compra -205.50. Filas pueden ser parciales; no inferir tasa de acierto por trade ni riesgo. Clase 64 44:40-47:20: referencia local completada y espera nueva hora manteniendo idea superior. Clase 60 48:00-49:30: proteccion cerca de 1R y realizacion frecuente de al menos 80% cerca de 2.5R o mas son ejemplos contextuales, no reglas universales.
## Contrato de aprendizaje economico
Separar evidencia de cierre realizado, beneficio flotante, dibujo y simulacion. Reconstruir cada ganador con informacion anterior a entrada: origen, destino libre, apertura, incursión, giro, precio ejecutable, invalidacion y recorrido; luego revelar desenlace. Incluir perdedores y oportunidades omitidas comparables. No convertir una caracteristica de ganadores en filtro sin contraste.
Primera entrega: reproducir continuidad del 11 marzo como control conceptual Forex y buscar analogos USTEC sin fechas codificadas. Comparar incorporacion nueva frente a base, conservando presupuesto 0.4% y una posicion simultanea inicialmente; ampliacion simultanea solo en experimento posterior con riesgo agregado explicito. Probar proteccion/cobro contextual por separado. Medir beneficio incremental, operaciones sustituidas/perdidas, frecuencia, DD, costes y estabilidad; MT5 para candidato. No usar importes del profesor como objetivo economico de USTEC.
## Registro R5
Cinco capturas nuevas inspeccionadas y documento 12 revisado. Dos posiciones flotantes positivas verificadas visualmente y un recorrido ganador dibujado; historial realizado disponible como transcripcion, no conciliado ticket por ticket. Sin cambio EA ni backtest en ronda documental.