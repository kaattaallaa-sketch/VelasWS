#!/usr/bin/env python3
# Barrido de parametros (#4): cada config corre /tmp/exp con RULE=m0,m2 (mejora) u otro fijo.
import os, subprocess, tempfile, re, sys
from concurrent.futures import ThreadPoolExecutor

EXP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bin", "exp")
BASE = {"RULE": "m0,m2"}
CONFIGS = [("base", {})]

def add(name, **kw):
    CONFIGS.append((name, {k: str(v) for k, v in kw.items()}))

for n, d in [(3, 2), (5, 2), (3, 1), (4, 1)]:
    add(f"room_{n}_{d}", ROOM_NUM=n, ROOM_DEN=d)
for n, d in [(1, 3), (1, 2), (3, 5)]:
    add(f"width_{n}_{d}", WIDTH_NUM=n, WIDTH_DEN=d)
for v in (60, 100):
    add(f"cap_{v}", CAP_DIV=v)
for v in (250, 400, 500):
    add(f"floor_{v}", FLOOR_DIV=v)
for v in (5, 20):
    add(f"chase_{v}", CHASE_DIV=v)
for v in (60, 100):
    add(f"basediv_{v}", BASE_DIV=v)
for v in (-30, -15, 15, 30):
    add(f"end_{v}", END_DELTA=v)
add("objcap_0", OBJCAP=0)
for v in (50, 70, 80, 95):
    add(f"minsp_{v}", MIN_SPREAD=v)

def run(item):
    name, cfg = item
    env = os.environ.copy(); env.update(BASE); env.update(cfg)
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as tf:
        path = tf.name
    try:
        p = subprocess.run([EXP, "USTEC", "2019", "2026", "0", "0", path],
                           cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                           env=env, capture_output=True, text=True, timeout=120)
        line = (p.stdout.splitlines() or [""])[0]
        if not line and p.returncode != 0:
            line = "ERR " + (p.stderr.strip().splitlines() or ["?"])[0]
    except Exception as e:
        line = "ERR " + str(e)
    finally:
        try: os.unlink(path)
        except OSError: pass
    return name, line

with ThreadPoolExecutor(max_workers=4) as ex:
    results = list(ex.map(run, CONFIGS))

for name, line in results:
    print(f"{name:14s} {line}")
    sys.stdout.flush()
