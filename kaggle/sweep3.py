#!/usr/bin/env python3
# #3: estrés de costes sobre las variantes seleccionadas (y chequeo minsp).
import os, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXP = os.path.join(WS, "lab", "bin", "exp")
MEJ = {"RULE": "m0,m2"}
VARS = {
    "mejora": dict(MEJ),
    "A_cap60_obj0": {**MEJ, "CAP_DIV": "60", "OBJCAP": "0"},
    "B_A_fl500": {**MEJ, "CAP_DIV": "60", "OBJCAP": "0", "FLOOR_DIV": "500"},
    "C_A_bd100": {**MEJ, "CAP_DIV": "60", "OBJCAP": "0", "BASE_DIV": "100"},
    "D_C_fl500": {**MEJ, "CAP_DIV": "60", "OBJCAP": "0", "BASE_DIV": "100", "FLOOR_DIV": "500"},
    "A_ms50": {**MEJ, "CAP_DIV": "60", "OBJCAP": "0", "MIN_SPREAD": "50"},
    "B_ms50": {**MEJ, "CAP_DIV": "60", "OBJCAP": "0", "FLOOR_DIV": "500", "MIN_SPREAD": "50"},
}
COSTS = [(0, 0), (25, 25), (50, 0), (0, 50), (50, 50), (100, 100)]
JOBS = [(n, c, e, env) for n, env in VARS.items() for c, e in COSTS]

def run(job):
    name, c, e, env0 = job
    env = os.environ.copy(); env.update(env0)
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as tf:
        path = tf.name
    try:
        p = subprocess.run([EXP, "USTEC", "2019", "2026", str(c), str(e), path],
                           cwd=WS, env=env, capture_output=True, text=True, timeout=180)
        line = (p.stdout.splitlines() or [""])[0]
    finally:
        try: os.unlink(path)
        except OSError: pass
    return name, c, e, line

with ThreadPoolExecutor(max_workers=4) as ex:
    res = list(ex.map(run, JOBS))
for name, c, e, line in res:
    print(f"{name:16s} c={c:3d} e={e:3d} {line}")
