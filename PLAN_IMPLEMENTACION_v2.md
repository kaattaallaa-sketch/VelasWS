# Plan de implementacion metodologica VELAS — revision 2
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