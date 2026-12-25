# Contextual engine - phase 1 contract
Scope: USTEC research, separate from production. Forex examples are semantic controls, not transferable parameters.
Sources: METODO.md classes 2, 6, 40, 52, 58, 61, 66; VelasFX/metodo/LEER_PRIMERO.md and 14_Contexto_y_descartes.md.
1. Keep a movement identity (origin timeframe, origin timestamp, side, destination, invalidation). New candle or closed trade does not reset it.
2. A destination once consumed is terminal for that identity. A new hypothesis requires new evidence and identity.
3. Local confirmation must occur after activation and after any prior entry for that identity. A continuation needs a fresh pullback and trigger, not a fresh higher-timeframe sweep.
4. Distinguish provisional intrabar recovery from closed recovery. Ambiguous OHLC event ordering cannot authorize entry.
5. Opposite local evidence is not automatically a reversal. Preserve parent context until its own invalidation or destination; allow waiting.
6. Plan from known pending destination and structural invalidation, then compute net reward/risk. No fabricated 2R target.
7. Session is contextual evidence, not a quota. Keep execution and exposure safeguards separate.
Acceptance: replay labelled examples without future bars; log movement ID, origin, destination, invalidation, trigger timestamp, rejection reason and source class. Rattle contracts for temporal order, terminal states and fresh trigger; differential tests against C++/NumPy; Kaggle replay with frozen rules; MT5 real ticks. 2019-2026 is research, not independent holdout. No production replacement until validated.
