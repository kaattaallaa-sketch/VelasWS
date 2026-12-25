#!/usr/bin/env python3
# #5/#6: filtros de features y re-ablaciones de celdas sobre B (RULE=m0,m2 cap60 obj0 fl500).
import os, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXP = os.path.join(WS, "lab", "bin", "exp")
B = {"RULE": "m0,m2", "CAP_DIV": "60", "OBJCAP": "0", "FLOOR_DIV": "500"}
CFG = [("B", {})]
def add(n, **kw): CFG.append((n, {k: str(v) for k, v in kw.items()}))
add("B_minbr10", MIN_BR_DIV=10)
add("B_maxbage8", MAX_BAGE=8)
add("B_ms50", MIN_SPREAD=50)
add("B_minbr10_ms50", MIN_BR_DIV=10, MIN_SPREAD=50)
add("B_minbr12", MIN_BR_DIV=12)
add("B_minbr8", MIN_BR_DIV=8)
for cell in ("3:1", "3:1:1", "3:1:-1", "2:1:-1", "2:1:1", "3:2:1", "3:2:-1",
             "3:3:1", "3:3:-1", "2:4:1", "2:4:-1", "0:1"):
    add("B_drop_" + cell.replace(":", "_"), DROP_CELLS=cell)

def run(item):
    name, extra = item
    env = os.environ.copy(); env.update(B); env.update(extra)
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as tf:
        path = tf.name
    try:
        p = subprocess.run([EXP, "USTEC", "2019", "2026", "0", "0", path],
                           cwd=WS, env=env, capture_output=True, text=True, timeout=180)
        line = (p.stdout.splitlines() or [""])[0]
    finally:
        try: os.unlink(path)
        except OSError: pass
    return name, line

with ThreadPoolExecutor(max_workers=4) as ex:
    res = list(ex.map(run, CFG))
for name, line in res:
    print(f"{name:20s} {line}")
