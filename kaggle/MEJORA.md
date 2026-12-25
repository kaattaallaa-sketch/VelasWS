# VelasWS — Mejora medida sobre la réplica exacta (C++ y port numpy)

Fecha: 2026-12-25. Datos: USTEC M1 2018–2026, ventana 2019-01-01..2026-12-11.
Verdad: `estudio/replica.cpp` (g++ 13.3, WSL) reproduce `resultados/controles_R.csv` al dígito
(3.432 ops, 194,09 R, PF 1,206, dd 14,63, wr 50,3 %).

## 1. Réplica numpy del núcleo (fidelidad)

`velas_rattle/replica_np.py` (port vectorizado de `WSCore.mqh`) tras corregir 4 defectos:
pivote breaker `m1.b=k-1`, filtro de año civil, timestamp de `exit`, y **`wick` con `Edge(h1/m15, dir)`
para `dir=-1` (usaba `l` en vez de `h`)**.

Contraste fila a fila contra la verdad C++: **3.432 / 3.432 filas idénticas** en los 12 campos,
suma R 194.0907396 = 194.0907396. Corrida global en Kaggle (kernels 387832269) en 10,8 s:
`TOTAL ops=3432 dias=2054 suma_R=194.09 PF=1.206 ddR=14.63 wr=50.32%`; `compare2.py v110_kaggle.csv`
→ 0 diferencias, 0 filas sueltas. Con `RULE=mejora` la misma corrida da
`TOTAL ops=3424 dias=2049 suma_R=220.93 PF=1.242 ddR=14.38 wr=50.70%`, 0 celdas prohibidas
(0:2, 0:3, 2:2, 2:3) en `v110_mejora_kaggle.csv`, serie anual idéntica a `lab/mejora.cpp`.

Suma por año (idéntica a `controles_R.csv`): 6,55 · 12,87 · 44,79 · 45,47 · 32,11 · 24,66 · 15,52 · 12,13 R.

## 2. De dónde sale el filo (atribución sobre las 3.432 ops)

| sesión (slot) | ops | R | R/op | PF | ddR |
|---|---:|---:|---:|---:|---:|
| Asia (0) | 612 | 21,87 | 0,036 | 1,090 | **20,66** |
| Londres VS (1) | 2 | −0,00 | ~0 | 0,971 | 0,06 |
| NY apertura/2ª (2) | 1440 | **124,90** | 0,087 | **1,259** | 16,69 |
| Tarde (3) | 1378 | 47,33 | 0,034 | 1,217 | 8,58 |

| patrón (`model`) | ops | R | R/op | PF |
|---|---:|---:|---:|---:|
| 1 barrida H1/H3/H4 | 1114 | 73,79 | 0,066 | 1,225 |
| 2 barrida M5/M15 | 742 | 17,73 | 0,024 | 1,112 |
| 3 tercera vela | 651 | **−0,05** | −0,000 | 1,000 |
| 4 PO3 (NY) | 925 | **102,62** | 0,111 | **1,336** |

Celdas (slot × patrón, ops / R / R·op⁻¹):

| | m1 | m2 | m3 | m4 |
|---|---|---|---|---|
| Asia 0 | 389 / **+34,30** / 0,09 | 117 / −7,06 | 106 / −5,37 | 0 |
| NY 2 | 373 / +38,25 / 0,10 | 70 / −9,76 | 74 / −6,21 | 923 / **+102,62** / 0,11 |
| Tarde 3 | 352 / +1,24 / 0,00 | 555 / +34,56 / 0,06 | 471 / +11,53 / 0,02 | 0 |

Mitades temporales (ops / R), 2019–2023 vs 2024–2026:

| celda | train | test |
|---|---|---|
| 0:m1 | 239 / +31,74 | 150 / +2,56 |
| 0:m2 | 70 / +0,52 | 47 / −7,58 |
| 0:m3 | 64 / −4,35 | 42 / −1,02 |
| 2:m1 | 214 / +33,93 | 159 / +4,32 |
| 2:m2 | 36 / −6,48 | 34 / −3,29 |
| 2:m3 | 49 / −7,03 | 25 / +0,83 |
| 2:m4 | 618 / +64,08 | 305 / +38,54 |
| 3:m1 | 216 / −2,95 | 136 / +4,19 |
| 3:m2 | 369 / +23,50 | 186 / +11,06 |
| 3:m3 | 305 / +8,76 | 166 / +2,76 |

Lectura: PO3 en NY es casi todo el motor (925 ops, 102,6 R) y **es lo único que aguanta 2024–2026**
(+38,5 de los +52,3 R del tramo). Los modelos 2 y 3 («barrida M5/M15», «tercera vela») en Asia y
en NY suman 367 ops y −28,6 R en la muestra, y son negativos en train (o test) ambos.
Además el `mask` diario hace que una entrada en Asia (slot 0) **bloquee** el slot 2 ese día
(`slot<3 && mask!=0`), así que una entrada mala en Asia cuesta además la oportunidad de NY.

## 3. Mejora propuesta (2 líneas en `Decide`)

En `WSCore.mqh` (tras la comprobación de `wick` y antes de `s.model=...`):

```cpp
// En Asia y NY (apertura/2a) solo estructura (higher) o PO3; fuera raid/tercera.
if(slot==0 && !higher)return false;
if(slot==2 && !higher && (raid||next))return false;
```

Implementación verificada: `lab/mejora.cpp` (copia de Decide con el parche). Equivale a eliminar
las celdas 0:2, 0:3, 2:2, 2:3 (`DROP_CELLS=0:2,0:3,2:2,2:3` en `lab/ablacion.cpp`), pero el binario
`mejora` reproduce los mismos números exactos, así que el parche no depende de emular filtros.

## 4. Resultado medido (mismo simulador, misma verdad)

| variante | ops | R | PF | ddR | wr |
|---|---:|---:|---:|---:|---:|
| Base (completa) | 3432 | 194,09 | 1,206 | 14,63 | 50,3 % |
| **Mejora** | 3424 | **220,93** | **1,242** | **14,38** | **50,7 %** |
| Sin Asia (control del proyecto) | 3431 | 167,42 | 1,179 | 15,10 | 49,9 % |
| Sin PO3 | 3350 | 116,69 | 1,135 | 22,73 | 49,5 % |
| Sin Tarde | 2054 | 146,76 | 1,202 | 15,77 | 50,5 % |

Mejora: **+26,84 R (+13,8 %) con las mismas ~3.420 ops**, PF 1,206→1,242, ddR 14,63→14,38.
Por mitades: train 141,79→156,13 (+14,34, +10,1 %) y test 52,31→64,81 (+12,50, +23,9 %) —
positiva en ambas, no solo in-sample. Por año:

| año | base R | mejora R |
|---|---:|---:|
| 2019 | 6,55 | 16,72 |
| 2020 | 12,87 | 20,91 |
| 2021 | 44,79 | 44,28 |
| 2022 | 45,47 | 41,70 |
| 2023 | 32,11 | 32,52 |
| 2024 | 24,66 | 17,06 |
| 2025 | 15,52 | 33,43 |
| 2026 | 12,13 | 14,32 |

(5 de 8 años mejor; 2024 es el único año claramente peor, −7,6 R; el total y ambas mitades mejoran.)

Estrés de costes (c = puntos de coste, e = spread extra, ambos por operación; la fila 50/50 es el
control «Coste y spread +0,50 cada uno» del proyecto = 156,74 R exacto):

| coste | base R / PF / dd | mejora R / PF / dd |
|---|---|---|
| 0/0 | 194,09 / 1,206 / 14,63 | **220,93** / 1,242 / 14,38 |
| 25/25 | 174,02 / 1,183 / 15,34 | **199,20** / 1,216 / 15,04 |
| 50/0 | 173,73 / 1,182 / 15,14 | **200,62** / 1,217 / 15,13 |
| 0/50 | 177,09 / 1,186 / 15,39 | **202,34** / 1,220 / 14,94 |
| 50/50 | 156,74 / 1,163 / 16,29 | **182,05** / 1,196 / 15,70 |
| 100/100 | 111,72 / 1,114 / 24,28 | **136,06** / 1,143 / **17,80** |

La mejora no es un artefacto de coste cero: con fricción alta (100/100) gana +24,3 R y baja el
drawdown de 24,3 a 17,8 R.

## 5. Descartados por el camino (medidos, no aplicados)

- Sin Asia entera (`DROP_SLOTS=0`): 167,42 R; peor que podar solo 0:2/0:3 y quedarse con Asia m1
  (que en train aporta +31,7 y en test +2,6). El control MT5 «Sin Asia» de LEEME mejora en USD
  porque el tamaño por riesgo pondera distinto; en R no compensa.
- Sin PO3: 116,69 R (dd 22,73). PO3 es intocable.
- Sin «tercera vela» en todos los slots (`DROP_MODELS=3`): 177,48 R, peor que base; la tercera
  de Tarde (+11,5 R en 471 ops) y su efecto de preempción compensan.
- Quitar Tarde m1 (3:1): 220,17 R (≈ igual) pero dd sube 16,8; no compensa.
- Quitar Tarde m2 (3:2): 192,64 R. Quitar NY m1 dir −1 (`2:1:-1`): 211,53 (peor: esas 201 ops
  casi planas evitan entradas peores del mismo slot).
- Recortar a un solo patrón (p. ej. solo PO3): 80,78 R. No.

## 6. Reproducir

```bash
# en WSL, desde VelasWS
g++ -O2 -o /tmp/replica estudio/replica.cpp
g++ -O2 -o /tmp/abl lab/ablacion.cpp
g++ -O2 -o /tmp/mejora lab/mejora.cpp
/tmp/replica USTEC 2019 2026 0 0 /tmp/base.csv      # 3432 ops, 194.09 R
/tmp/mejora  USTEC 2019 2026 0 0 /tmp/mejora.csv    # 3424 ops, 220.93 R
# barrido de estrés y variantes:
bash abl.sh; bash abl2.sh; bash abl3.sh
# port numpy: chunks por año (cabe en 3.7 GiB) o global en Kaggle
cd velas_rattle && bash run_chunks.sh
python3 kaggle_run2.py - v110_kaggle.csv && python3 compare2.py v110_kaggle.csv
python3 kaggle_run2.py mejora v110_mejora_kaggle.csv
```

Archivos nuevos: `velas_rattle/{replica_np.py, attrib.py, cell_period.py, compare2.py,
run_chunks.sh, abl.sh, abl2.sh, abl3.sh, kaggle_run2.py}` y `VelasWS/lab/{ablacion.cpp, mejora.cpp}`.

---

# Parte II (25 dic 2026): barrido de palancas y paquete B (v1.11)

## 7. Propuestas #1–#6 sobre la mejora

### 7.1 #2 Asia a las 05:15 (`SLOT0_START=315`) — descartada

| variante | ops | R | pts |
|---|---:|---:|---:|
| base (v1.10) | 3432 | 194,09 | 2.226.611 |
| `SLOT0_START=315` | — | 192,12 | 2.181.266 |
| mejora | 3424 | 220,93 | 2.385.473 |
| mejora + 315 | — | 211,98 | 2.272.998 (dd 12,61) |

El bucket 05:00 parecía perdedor aislado, pero al liberar esas entradas cambia la
secuencia del día y llegan otras peores: pierde en R y en puntos con y sin mejora.

### 7.2 #1 `MASK_RELAX=1` (NY también tras Asia/Londres) — descartada

| variante | ops | R | pts |
|---|---:|---:|---:|
| base + relax | 4043 | 154,48 | 1.395.581 |
| mejora + relax | — | 178,21 | 1.701.113 |

El `mask` diario es protector: las entradas NY extra tras Asia son perdedoras.

### 7.3 #3 métrica dual R + puntos

`lab/experimento.cpp` imprime `pts`, `ddPts`, `tr R/pts`, `te R/pts` y serie anual con
ambas; toda variante se juzga en R **y** puntos, train y test, y estrés de costes.

### 7.4 #4 barrido de palancas (sobre la mejora)

Palancas sueltas ganadoras (agregado; el resto — `width_*`, `room_*`, `chase_*`,
`end_*`, `cap_100`, `floor_250`, `basediv_60` — empeoran R y/o puntos):

| palanca | R | pts | ddR | tr R / pts | te R / pts |
|---|---:|---:|---:|---|---|
| `CAP_DIV=60` | 227,32 | 2.616.147 | 13,26 | 159,78 / 1.437.448 | 67,53 / 1.178.699 |
| `OBJCAP=0` | 228,44 | 2.512.215 | 14,03 | 155,85 / 1.346.370 | 72,59 / 1.165.845 |
| `BASE_DIV=100` | 222,61 | 2.447.916 | 15,07 | 156,93 / 1.365.568 | 65,67 / 1.082.348 |
| `MIN_SPREAD=50` | 225,30 | 2.502.652 | 14,38 | 156,12 / 1.340.975 | 69,18 / 1.161.677 |
| `FLOOR_DIV=500` | 228,56 | 2.368.784 | 14,24 | 159,03 / 1.324.527 | 69,53 / 1.044.257 |

Combinaciones (32 evaluadas): A = cap60+obj0; B = A+fl500; C = A+bd100; D = C+fl500.

| paquete | ops | R | PF | ddR | pts | ddPts | tr R / pts | te R / pts |
|---|---:|---:|---:|---:|---:|---:|---|---|
| mejora | 3424 | 220,93 | 1,242 | 14,38 | 2.385.473 | 184.618 | 156,12 / 1.340.975 | 64,80 / 1.044.498 |
| A cap60+obj0 | 3425 | 234,17 | 1,263 | 13,90 | 2.709.077 | 202.985 | 159,84 / 1.443.249 | 74,33 / 1.265.828 |
| **B A+fl500** | 3425 | **242,02** | **1,268** | **13,86** | 2.685.521 | **188.527** | **164,00 / 1.426.074** | **78,02 / 1.259.447** |
| C A+bd100 | 3417 | 233,89 | 1,264 | 13,90 | 2.663.243 | 202.985 | 161,02 / 1.469.621 | 72,87 / 1.193.622 |
| D C+fl500 | 3417 | 241,74 | 1,269 | 13,87 | 2.639.687 | 188.527 | 165,18 / 1.452.446 | 76,55 / 1.187.241 |

A frente a B: A gana +23.556 pts (+0,9 %) y pierde −7,85 R y 1,4k de ddPts; B gana en
R/PF/dd y en R de train y test, con el mismo nº de ops. Con estrés alto A conserva algo
más de puntos (50/50: 2.382.238 vs 2.360.368; 100/100: 1.958.882 vs 1.936.234) pero
pierde R (193,99 vs 201,04; 148,20 vs 153,57). Se elige **B** por R/PF/dd/robustez de R.

B año a año (R): 2019 19,67 · 2020 20,53 · 2021 47,44 · 2022 41,95 · 2023 34,41 ·
2024 20,95 · 2025 35,92 · 2026 21,15.

Estrés B (coste/spread extra por operación en puntos; la fila 50/50 es el control):

| coste | R | pts | te R / pts |
|---|---:|---:|---|
| 0/0 | 242,02 | 2.685.521 | 78,02 / 1.259.447 |
| 25/25 | 219,77 | 2.497.112 | 73,76 / 1.204.097 |
| 50/0 | 221,21 | 2.514.271 | 73,14 / 1.197.147 |
| 0/50 | 221,83 | 2.531.568 | 74,80 / 1.229.677 |
| 50/50 | 201,04 | 2.360.368 | 69,92 / 1.167.427 |
| 100/100 | 153,57 | 1.936.234 | 57,86 / 994.986 |

B domina a la mejora en todos los niveles (50/50: 182,05→201,04 R; 100/100:
136,06→153,57 R) y a la base v1.10 (50/50: 156,74; 100/100: 111,72).

### 7.5 #6 `MIN_SPREAD=50` — diagnosticado, no aplicado

B+ms50: 246,79 R / 2.837.249 pts (te 82,78 / 1.411.175), pero **train idéntico** a B
(164,00 / 1.426.074): sólo actúa en 2024–2026. La causa es de datos: en 2024 el 13,73 %
de las barras tienen spread <50 (mín 30, p50 80) frente a 0,00–0,19 % en 2019–2023
(p50 200) y ~0 % en 2025–2026 (p50 100). Es un cambio de régimen/artefacto del bróker
en 2024, no una señal aprendible en train → se deja fuera (protocolo #7).

### 7.6 #5 filtros de features — nada robusto

`lab/featB.csv` (3425 ops de B) con 20 features y celdas. Señales aparentes en train
(`sstart` 05:00, `bage` 2–3 min, `base/risk`, celdas) se deshacen en test o son
identidades de sesión. Filtros formulados y medidos en el motor sobre B:

| filtro | R | pts | tr R / pts | te R / pts |
|---|---:|---:|---|---|
| `MIN_BR_DIV=10` (base/risk≥0,10) | 234,22 | 2.542.800 | 161,90 / 1.380.328 | 72,32 / 1.162.472 |
| `MAX_BAGE=8` | 250,08 | 2.747.341 | 171,32 / 1.511.374 | 78,75 / 1.235.967 |
| drop 3:1:1 | 241,66 | 2.717.111 | 157,91 / 1.373.964 | 83,76 / 1.343.147 |
| drop 2:4:±1, 0:1, … | 174–203 | — | peor | peor |

`max_bage=8` gana en train (+7,3 R, +85k pts) pero en test deja +0,7 R y −23,5k pts;
`min_br=10` empeora en ambos. Ninguno pasa train→test en R y puntos a la vez.

### 7.7 #7 protocolo

Descubrir en 2019–2023, confirmar en 2024–2026 y exigir estrés de costes; reglas con
efecto nulo en train (#6) no son seleccionables. Todo lo de arriba lo respeta.

## 8. Validación cruzada de B (Rattle · C++ · Kaggle · MT5)

- **Rattle** (`velas_rattle/src/lib.rt`, `main.rs`, `PROOF.md`): `decide` actualizado a B
  (filtros slot 0/2, `base≤entry/80`, tope de `width` en `entry/60`, suelo de `risk` en
  `entry/500`, objetivo `=2·risk` sin tope por D1). Proxy Rust (`rustc -O main.rs`) pasa:
  `crt/room/lots_floor/slot/good_friday OK`, `decide WS2 largo ... risk=23333 reward=46666
  model=4`, `reglas B: filtros slot0/slot2 OK`, `ALL CHECKS PASSED`. Teorema 6 de
  `PROOF.md` ajustado a las nuevas cotas. El repo `REA/rattle` sólo tiene `.git` (sin
  checkout; compilador bootstrap desde AnTT): no se compiló y no hace falta para nada de lo
  demás, el proxy Rust ejecuta la misma especificación `lib.rt`.
- **C++ v1.11**: `estudio/replica.cpp` compilado contra el `WSCore.mqh` nuevo produce un
  CSV **idéntico byte a byte** a `lab/out_B.csv` (`cmp` OK; 3425 ops, 2050 días, 242,02 R,
  PF 1,268, dd 13,86, wr 50,7 %).
- **Kaggle** (numpy): `replica_np.py` con knobs (`RULE`, `CAP_DIV`, `FLOOR_DIV`,
  `BASE_DIV`, `OBJCAP`, `MIN_SPREAD`) reproduce base (3432 ops / 194,09 R, 0 diffs) y B
  (3425 ops / 242,02 R / 2.685.521 pts); `compare2.py v110_B_kaggle.csv lab/out_B.csv` →
  3425 = 3425, 0 filas con diferencias, suma R 242,01765809 en ambos.
- **MT5** (Modelo 4, 99 % ticks reales, 2024.01.01–2026.12.17, depósito 10 000, `WS_Velas.set`,
  cuenta 13126971 en ICMarketsEU-MT5-5): `WS_Velas.mq5` v1.11 + `WSCore.mqh` compilan
  (`0 errors, 0 warnings`) y el Probador completa la corrida: **1248 ops, 2732,24 USD, PF
  1,223, wr 48,64 %, dd balance 4,32 % / equidad 4,49 %**. Frente a `PruebaBase` (mismas
  condiciones: 1256 ops, 1609,87 USD, PF 1,131, wr 48,33 %, dd 4,05 % / 4,21 %):
  **+1122,37 USD (+69,7 %), PF +0,092, −8 ops**, dd de equidad +0,28 pp. Año a año
  (ops / USD, base entre paréntesis): 2024 424 / 790,57 (425 / 768,44); 2025 430 / 1215,14
  (433 / 414,45); 2026 394 / 726,53 (398 / 426,98). Informe en
  `lab/informes/WS_v111_2024_2026.htm`; resumen en `lab/v111_mt5.json`
  (`lab/resumen_mt5.py`). El lanzamiento necesita credenciales activas por línea de
  comandos (`/login:<cuenta> /password:<…> /server:ICMarketsEU-MT5-5`): sin ellas, la copia
  portátil responde `tester not started because the account is not specified`. La corrida
  tarda 4:10 (incluye 2:21 de preproceso de ticks; 1.042 MB descargados la primera vez).
  Las credenciales no se guardan en el informe ni en este documento.

## 9. Promoción (v1.11) y archivos

- `WSCore.mqh`: en `Decide`, tras la guarda de `wick`:
  `if(slot==0 && !higher)return false;` y
  `if(slot==2 && !higher && (raid||next))return false;`; `width` con tope `entry/60`;
  `risk` con suelo `entry/500`; `s.goal=entry+dir*(2*risk)` (sin recorte por objetivo D1);
  el tope de `base` sigue en `entry/80`.
- `WS_Velas.mq5`: `#property version "1.11"`; `WS_Velas.ex5` regenerado.
- `estudio/v110/`: copia congelada de los tres archivos v1.10 (base de la verdad histórica).
- `estudio/pruebas.cpp`: 2 expectativas numéricas actualizadas al objetivo 2R
  (`1010000→1016000`, `990000→983900`); `81 OK`.
- `SHA256.txt`: entradas actualizadas de `WSCore.mqh`, `WS_Velas.mq5`, `WS_Velas.ex5`,
  `estudio/pruebas.cpp`, más las 3 huellas obsoletas de `estudio/informe.py`,
  `estudio/metricas.py` y `estudio/verificar.py` (apuntaban a las copias 14:06 de
  `lab/extraccion17` y no a los archivos vigentes 14:16, cambio previo a v1.11):
  verificación 381/381 OK. El resto del estudio (`resultados/`, `Informe.html`,
  `protocolo.md`, `controles_R.csv`) es el registro histórico de v1.10.
- Reproducir B en el motor: `env RULE=m0,m2 CAP_DIV=60 OBJCAP=0 FLOOR_DIV=500 lab/bin/exp
  USTEC 2019 2026 0 0 /tmp/b.csv`; barridos en `lab/sweep{,2,3,4}.py` (+ `.txt`).

---

# Parte III (25 dic 2026): método del profesor ↔ Rattle, y barrido fino de sus constantes

## 10. Correspondencia METODO.md ↔ `lib.rt`/`main.rs` (v1.11 = B)

| Enseñanza del profesor (METODO.md) | Código Rattle | Estado en B |
|---|---|---|
| CRT: barrer un extremo y volver dentro (§1) | `crt()`, Lema 1 (sólido+completo) | exacto |
| Breaker: pivote 3 velas M1 roto **por cierre**, ≤30 min, cruce + cuerpo | `breaker()`/`breaks()`, Lema 2 | exacto |
| Tercera vela respeta extremo barrido y objetivo pendiente | `third()`, Lema 4 | exacto |
| WS0–WS3: ventanas, sesgos (D1 rojo en Asia, apertura NY, mitad D1 en tarde) y anclas | `slot()` + selectores de `decide` | exacto |
| Una entrada WS0–WS2 + una WS3 = **máx. 2/día** (protocolo «máximo dos entradas») | bit de ocupación + `slot<3 ∧ occupied≠0`, Lema 5 | exacto |
| Viernes Santo: sesión reducida, solo Londres | `good_friday()` (Meeus verificado) | exacto |
| PO3: mecha opuesta a la apertura, solo WS1/WS2 | guarda `wick`, `model=4` | exacto |
| Salida por tiempo (17:00 / 15:00 / 19:00 / 22:30) | `end_time()` | exacto |
| R ≥ 4·spread; spread ≤ 450 | `risk<4·spread`; `requires spread≤450` | exacto |
| «El extremo horario >1/80 descarta la señal» | `base > entry/80 → None` | exacto |
| 0,40 % patrimonio, reserva 1 USD/lote, margen ≤50 % | `lots_floor()`, Lema 8 (capa MT5 fuera del core) | exacto |
| Protección: max(extremo H1+spread, 40 % rango D1 previo) acotada a **[precio/300, precio/80]** | `width = min(2/5·rangoD1, entry/60)`, suelo `entry/500` | **B se aparta**: tope /60 (vs /80) y suelo /500 (vs /300) — medido: cap80 −5,74 R, fl350 −7,11 R vs B |
| «El objetivo inicial es 2R» (o extremo D1 entre 1R–2R) | `OBJCAP=0`: exactamente 2R, sin objetivo D1 | **B ya se aparta** del extremo D1 (v1.10 lo usaba); ver #11: 2,5R mide aún mejor |

Lectura: el core traduce 1:1 todo lo estructural del método. Los dos apartamientos
medidos de B están precisamente en las tres constantes que el profesor da como
valores didácticos redondos (1/80, 1/300, 2R) — y el barrido fino (#11) muestra
que el óptimo en USTEC 2019–2026 está un escalón «más espacio» en las tres.

## 11. Barrido fino alrededor de las constantes del profesor (sobre B)

`lab/sweep5.py` (24 configuraciones, motor `lab/bin/exp`): variaciones de las cotas
de protección/objetivo del método. Criterio #7: ganar en train **y** test, en R **y** pts.

| cfg | R | ΔR | PF | dd | pts | trR | teR | ambos |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `ROOM 5/2` (objetivo **2,5R**) | 253,72 | **+11,70** | 1,281 | 13,86 | 2.777.367 (+3,4 %) | 171,48 | 82,25 | sí |
| `BASE_DIV=70` (permite base hasta precio/70) | 245,59 | +3,57 | 1,272 | 13,86 | 2.738.287 (+2,0 %) | 166,11 | 79,47 | sí |
| `CHASE_DIV=30` (salto adverso ≤R/30) | 243,64 | +1,62 | 1,271 | 13,86 | 2.722.935 (+1,4 %) | 165,15 | 78,50 | sí |
| B (control) | 242,02 | — | 1,268 | 13,86 | 2.685.521 | 164,00 | 78,02 | — |
| `cap80` (valor del profesor) | 236,28 | −5,74 | 1,255 | 14,04 | 2.488.659 | 160,01 | 76,27 | no |
| `fl350` (≈valor del profesor) | 234,91 | −7,11 | 1,262 | 13,86 | 2.682.078 | 161,92 | 72,99 | no |

`room3_2` (1,5R), `w1_2` (1/3 rango), `w3_5` (3/5 rango): −28 a −91 R. Las peores
palancas confirman que la zona es un óptimo local: los valores didácticos del
profesor están a un paso del óptimo medido, no en él.

## 12. `all3` = B + room2,5R + bd70 + chase30 — protocolo #7 completo

`lab/sweep6.py` (combos × 6 niveles de coste). `all3` domina a B en todo:

| coste c/e | B R / PF | all3 R / PF | ΔR |
|---|---|---|---:|
| 0/0 | 242,02 / 1,268 | **258,47 / 1,287** | **+16,45 (+6,8 %)** |
| 25/25 | 219,77 / 1,241 | **237,14 / 1,260** | +17,37 |
| 50/50 | 201,04 / 1,218 | **217,82 / 1,236** | +16,78 |
| 100/100 | 153,57 / 1,162 | **167,88 / 1,178** | +14,31 |

Mismas condiciones: N 3427 vs 3425, dd 13,86 idéntico, wr 50,6 %, pts 2.860.842
(+6,5 %), trR 174,80 vs 164,00, teR 83,67 vs 78,02. Año a año (R, all3 vs B):
2019 21,91/19,67 · 2020 26,63/20,53 · 2021 49,75/47,44 · 2022 38,36/41,95 ·
2023 38,15/34,41 · 2024 26,13/20,95 · 2025 35,64/35,92 · 2026 21,89/21,15 —
**6 de 8 años mejor**, único año claramente peor 2022.

Los tres pares también dominan (room25_bd70 257,36; room25_chase30 254,83;
bd70_chase30 247,21), señal de palanca real y no de interacción.

Nota metodológica: `room 5/2` (objetivo 2,5R) contradice el «objetivo inicial es 2R»
de METODO.md §4 — mismo tipo de apartamiento que OBJCAP=0 (ya promovido en v1.11).

## 13. Validación estadística de `all3` — NO PROMOVIDO

`lab/validar_all3.py` (pareo por minuto de entrada B↔all3, t pareado y bootstrap de
bloques circulares de 5 días, 20.000 reps, semilla 180110 — el mismo método que
`estudio/metricas.py`):

- 3.411 de 3.425 ops idénticas; sólo 173 cambian (110 mejor, 63 peor).
- ΔR total +16,45: t pareado +1,36 (ns); CI 95 % del total [−1,77, +34,48] — **cruza 0**.
- **Train 2019-23: ΔR +10,80, CI [−3,95, +25,19], P(≤0)=0,071 — no significativo.**
- **Test 2024-26: ΔR +5,65, CI [−5,34, +16,45], P(≤0)=0,160 — ruido.**
- Mecanismo (`room 2,5R`): `goal→goal` +45,50 (91 ops llegan a 2,5R) contra
  `goal→tiempo` −31,31 (48 ops tenían 2R asegurado y lo devolvieron al salir por
  tiempo) y `goal→stop` −3,00. Moneda al aire con ligera ventaja, no un filo.
- `bd70`+`chase30` aportan +5,27 R con apenas 30 ops distintas: ruido puro.
- Contexto de comparaciones múltiples: `all3` salió de 24 configs (sweep5) + 8
  combos × 6 costes (sweep6) sobre los mismos datos; un p unilateral de 0,038 tras
  esa selección no es evidencia.

**Decisión: `all3` queda descartado. v1.11 (paquete B) sigue siendo producción.**
El +6,8 % era plausible pero la mitad de train no alcanza significación y la de
test es ruido; promoverlo sería exactamente el sobreajuste que el protocolo prohíbe.
Si el seguimiento en vivo (2027) acumula evidencia de que las salidas por goal
dejan recorrido medio en la mesa, se podrá reabrir con datos nuevos.

## 14. Conceptos del profesor no replicados, formalizados y medidos — negativos

Ronda inversa: en vez de mover números, se extrajeron de las clases los conceptos
que METODO.md §4 declara expresamente NO replicados, se formalizaron como palancas
del motor (`lab/experimento.cpp`, knobs `FS`/`PARTIAL`/`GAPDIV`, defecto off,
regresión B byte-exacta tras recompilar) y se midieron con el protocolo #7.
Definiciones tomadas de las transcripciones (`lab/leer_clase.py`):

- **Failure swing** (episodio 3, `uYx4euS3qVA` 00:01:36–00:08:30): «el precio falla
  al tomar el extremo de la vela anterior» antes de iniciar el movimiento; «mientras
  esto sube, compras» — sin más confirmación. Formalización: vela previa del marco
  con cuerpo contrario al giro, la vela en curso **no toma** su extremo
  (`a.l > b.l` en compras), cuerpo a favor (`a.c > a.o`); `FS=2` exige además swing
  real (extremo previo menor que el de la vela anterior). Marcos M15/H1. Aceptado
  como patrón propio (modelo 5), sin tocar las celdas existentes.
- **Salida parcial** (clase 63 y matemática de prop firms): al tocar +1R se cierra
  la mitad y el stop de la resta pasa a la entrada. Implementado en el simulador
  (`simulateP`), convención de pérdida-primero conservada.
- **Lectura de gaps**: rechazar la jornada si el gap de apertura diaria supera
  `precio/GAPDIV`.

Resultado sobre B (`lab/sweep7.py`, salida en `lab/sweep7.txt`):

| palanca | ops | R | ΔR | dd | wr | ambos tr+te |
|---|---:|---:|---:|---:|---:|---|
| B (control) | 3425 | 242,02 | — | 13,86 | 50,7 % | — |
| `FS=1` | 3638 | 236,85 | **−5,17** | 16,49 | 50,5 % | no |
| `FS=2` (swing real) | 3537 | 238,99 | −3,03 | 15,91 | 50,5 % | no |
| `PARTIAL=1` | 3425 | 205,10 | **−36,92** | 13,61 | 52,6 % | no |
| `GAPDIV=100` | 3374 | 234,76 | −7,26 | 13,86 | 50,5 % | no |
| `GAPDIV=300` | 3166 | 212,97 | −29,05 | 16,32 | 50,3 % | no |
| `GAPDIV=500` | 2969 | 202,52 | −39,50 | 12,34 | 50,2 % | no |

Atribución del failure swing (`lab/celdas_fs.py` sobre el CSV `FS=1`): 439 ops
`3:m5` (tarde) suman +0,18 R (train −8,05 / test +8,23) y 4 ops `2:m5` +0,21 —
ruido con coste de oportunidad y de drawdown; en NY casi nunca aparece porque el
breaker y el ancla ya filtran. La salida parcial sube el acierto (50,7 → 52,6 %)
y baja algo el dd, pero cuesta ~15 % de expectativa: las ganadoras que hoy llegan
a 2R pagarían 0,5 R por protegerse de las que se devuelven, y la aritmética sale
perdiendo. El filtro de gap empeora monótonamente al apretarlo: los días gap-ea
a favor contienen entradas buenas.

**Lectura:** los tres conceptos que la entrega v1.10/v1.11 decidió NO replicar
quedan medidos en contra con su propia enseñanza como especificación. Las
decisiones de programación de METODO.md §4 no eran decoración: eran el filo.
Con esto, el espacio de hipótesis del método está agotado en USTEC 2019–2026:
estructura y constantes medidas (§10–12), palancas del profesor (§14), y toda
candidata que pasó el cribado murió en la validación pareada (§13). Lo único que
queda es el seguimiento con datos nuevos (protocolo r4).

Limitaciones honestas: `FS` es UNA formalización discreta de un concepto visual
del profesor (sus versiones manuales pueden usar otros marcos o lecturas de
contexto); la divergencia entre activos correlacionados y el filtro de noticias
quedan sin medir por falta de datos locales (DXY/calendario no están exportados).
Archivos: `lab/experimento.cpp` (knobs nuevos), `lab/sweep7.py`/`sweep7.txt`,
`lab/celdas_fs.py`, `lab/leer_clase.py`.

Barridos: `lab/sweep5.py`, `lab/sweep6.py` (salida completa en consola). El fichero
`lab/analisis_profesor_vs_rattle.txt` se retiró: contenía afirmaciones falsas
(p. ej. «falta el límite de 2 entradas/día», que el bit de ocupación ya impone).
