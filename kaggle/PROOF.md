# Prueba matemática de la traducción VelasWS → Rattle

Ámbito: el núcleo puro `WSCore.mqh` más el dimensionamiento de `WS_Velas.mq5`.
La capa MT5 (ticks, `CopyRates`, `CTrade`, `OrderCalc*`) queda fuera: Rattle
verifica el core; MT5 se trata como entrada fiable que alimenta minutos
cerrados válidos en orden creciente. **No se prueba rentabilidad**: se prueban
los invariantes internos de la lógica traducida.

Notación: `D(dir,a,b) := dir·(a−b)`, con `dir ∈ {1,−1}` (largo/corto).
Precios en puntos enteros, `0 ≤ p < 10^8`; tiempos en minutos `< 10^8`.
Vela válida: `l ≤ o ≤ h ∧ l ≤ c ≤ h` (predicado `valid`).

## Lema 1 (CRT correcto y completo)

`crt(r,s)=1 ⇒ s.l<r.l ∧ s.h<r.h ∧ r.l<s.c<r.h`, y simétricamente para `−1`;
además `crt=1` resp. `−1` ocurre siempre que esas condiciones se den.

*Prueba.* Por inspección de las tres ramas (el `if/else if` es disjunto):
la primera rama devuelve `0` si `s.c≤r.l ∨ s.c≥r.h`; luego en las demás
ramas se cumple `r.l<s.c<r.h` por negación. La segunda rama exige
`s.l<r.l ∧ s.h<r.h` y devuelve `1`; la tercera, las desigualdades inversas y
devuelve `−1`. Son casos exhaustivos y mutuamente excluyentes. ∎

## Lema 2 (Breaker)

`breaks(dir,before,after,line)=true ⇒ dir·(before−line)≤0 ∧ dir·(after−line)>0`.

*Prueba.* Dos casos. Si `dir=1`: `before≤line<after`, cruce alcista por
cierre. Si `dir=−1`: multiplicar por `−1` invierte: `before≥line>after`.
`breaker` añade ⋀ `level>0 ∧ a.t−t≤30`: pivote de ≤30 min roto por cierre. ∎

## Lema 3 (Room = ≥1R)

`room(dir,entry,stop,goal)=true ⇔ D(entry,stop)>0 ∧ D(goal,entry)≥D(entry,stop)`.

*Prueba.* Definición directa con `risk:=D(entry,stop)`; el `ensures` del
contrato es exactamente el lado derecho. ∎

## Lema 4 (Third y Reversal)

`third(f,dir)=true ⇒ crt(f.c,f.b)=dir ∧ dir·(target(f.c)−target(f.a))>0
∧ dir·(edge(f.a)−edge(f.b))>0`.

*Prueba.* Es la conjunción definicional (`&&`); `reversal(f,dir)` es
`crt(f.b,f.a)=dir` por definición. Con el Lema 1: la 2ª vela barrió un solo
extremo y cerró dentro, la 3ª respeta ese extremo y el objetivo opuesto
sigue pendiente. ∎

## Lema 5 (Ventanas disjuntas)

`slot(t)∈{−1,0,1,2,3}` y las franjas son disjuntas:
WS0 `[300,390)`, WS1 `[600,690)`, WS2 `[991,1050)∪[1081,1110)`, WS3 `[1260,1320)`.

*Prueba.* Cadena `if/else if` sobre intervalos que no se solapan; el bit de
ocupación (`match`, igual a `1<<slot` para `slot∈{0,1,2,3}`) impide repetir
ventana, y `slot<3 ∧ occupied≠0 ⇒ None` deja a lo sumo una entrada WS0–WS2
más una WS3 posterior. ∎

## Teorema 6 (riesgo, stop y objetivo de `decide`)

Si `decide(…)=Some(s)`, entonces, con `risk` el valor interno:

1. `dir∈{1,−1}`, `base≤entry/80`, `risk=max(base, min(2/5·(D1prev.h−D1prev.l), entry/60), entry/500)`,
   `risk≥1`, `risk≥4·spread`, `dir·(bid−close)≤risk/10`.
2. `dir·(entry−stop)=risk` (distancia al stop = `risk`).
3. `dir·(goal−entry) = 2·risk` (objetivo exactamente 2R; sin tope por objetivo).

Además, la política de producción (mejora B) rechaza en el slot 0 todo lo que no sea
estructura (`higher`) y en el slot 2 todo lo que no sea estructura o PO3
(`!higher ∧ (raid ∨ next)`), tras la guarda de `wick`; son sólo filtros de entrada y no
alteran (1)–(3).

*Prueba.* `dir` nace `1` y solo se reasigna a `±1` en los selectores por
slot; luego `dir²=1`. Cada `return None` es la contrapositiva de (1): si
`base>entry/80`, o `risk<1`, o `risk<4·spread`, o el salto adverso supera
`risk/10`, el código sale — por tanto en `Some` ninguna ocurre. Para (2):
`stop=entry−dir·risk ⇒ entry−stop=dir·risk ⇒ dir·(entry−stop)=dir²·risk=risk`.
Para (3): `amt=2·risk`, luego `goal=entry+dir·amt` y
`dir·(goal−entry)=amt=2·risk`. El filtro final
`room(dir,entry,stop,goal)` es redundante dado (2)–(3) y queda como guarda
de defensa. ∎

## Lema 7 (agregación de `Frame.push` por inducción)

Invariante tras alimentar minutos cerrados en orden creciente: `a` es el
agregado (o=máx temprano… en concreto `o`=apertura del primer minuto,
`h`=máx, `l`=mín, `c`=cierre del último) de todos los minutos del cubo
`[a.t, a.t+size)`; `b,c,d` son los tres cubos anteriores consecutivos.

*Prueba.* Inducción sobre la secuencia alimentada. Base: `count=0`.
Paso: si `start≠a.t` (o `count=0`), el cubo se desplaza
`d←c←b←a` y `a` nace con el nuevo minuto: refleja un solo minuto del nuevo
cubo. Si `start=a.t`, solo cambian `h,l,c`: `h=max(h,k.h)`, `l=min(l,k.l)`,
`c=k.c`, que preserva el agregado del cubo. `start=k.t−(k.t−offset)%size`
parte la recta temporal en cubos disjuntos que la cubren (requiere
`size>0`), luego ningún minuto se pierde ni se cuenta dos veces. ∎

## Lema 8 (dimensionamiento `lots_floor`)

Sean `budget≥0`, `per_lot>0`, `step>0`, `q=⌊budget/per_lot⌋`,
`n=⌊q/step⌋`, `r=n·step`. Entonces `r·per_lot≤budget` y `r` es el mayor
múltiplo de `step` con esa propiedad.

*Prueba.* División con resto: `budget=q·per_lot+rem₁`, `0≤rem₁<per_lot`;
`q=n·step+rem₂`, `0≤rem₂<step`. Luego `r=n·step≤q` y
`r·per_lot≤q·per_lot≤budget`. Si un múltiplo mayor `r+step` cumpliera la
cota, `r+step≤q`, contradicción con `rem₂<step` (pues `r+step=q−rem₂+step>q`).
∎

## Límites honestos

- `good_friday`: se verifica que el *cómputo* no desborda (todas las
  magnitudes ≪ `i64::MAX` con `day<10^8`) y que `day%7=1` selecciona
  viernes (época 1970-01-01 = jueves). Que el algoritmo de Meeus da la
  Pascua gregoriana se cita, no se demuestra aquí.
- Sin desbordamiento en el core: sumas/productos de precios `<10^8` y
  diferencias `dir·(a−b)` quedan `<2·10^8`; los `requires` de cota son
  exactamente las obligaciones que Rattle exige probar (`*`, `/`, `%`).
- Capas no probadas: generación de ticks, fills/deslizamiento de MT5,
  `OrderCalc*` (sustituido por `lots_floor` con pérdida/margen por lote
  como datos), y —repetido a propósito— la rentabilidad futura.
