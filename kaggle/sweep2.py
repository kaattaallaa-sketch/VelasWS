#!/usr/bin/env python3
# #4 etapa 2: todas las combinaciones de las 5 palancas ganadoras del barrido.
import os, subprocess, tempfile, itertools
from concurrent.futures import ThreadPoolExecutor

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXP = os.path.join(WS, "lab", "bin", "exp")
BASE = {"RULE": "m0,m2"}
KNOBS = [
    ("cap60", {"CAP_DIV": "60"}),
    ("obj0", {"OBJCAP": "0"}),
    ("bd100", {"BASE_DIV": "100"}),
    ("ms50", {"MIN_SPREAD": "50"}),
    ("fl500", {"FLOOR_DIV": "500"}),
]
CONFIGS = []
for r in range(len(KNOBS) + 1):
    for combo in itertools.combinations(KNOBS, r):
        name = "+".join(k for k, _ in combo) or "base"
        env = dict(BASE)
        for _, e in combo:
            env.update(e)
        CONFIGS.append((name, env))

def run(item):
    name, env = item
    ef = os.environ.copy(); ef.update(env)
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as tf:
        path = tf.name
    try:
        p = subprocess.run([EXP, "USTEC", "2019", "2026", "0", "0", path],
                           cwd=WS, env=ef, capture_output=True, text=True, timeout=180)
        line = (p.stdout.splitlines() or [""])[0]
    finally:
        try: os.unlink(path)
        except OSError: pass
    return name, line

with ThreadPoolExecutor(max_workers=4) as ex:
    results = list(ex.map(run, CONFIGS))
for name, line in results:
    print(f"{name:32s} {line}")
