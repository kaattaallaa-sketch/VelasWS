#!/usr/bin/env python3
# Protocolo #7 para los 3 ganadores de sweep5: combos + estres de costes + serie anual.
import os, re, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXP = os.path.join(WS, "lab", "bin", "exp")
B = {"RULE": "m0,m2", "CAP_DIV": "60", "OBJCAP": "0", "FLOOR_DIV": "500"}
VARS = {
    "B":          dict(B),
    "room25":     {**B, "ROOM_NUM": "5", "ROOM_DEN": "2"},
    "bd70":       {**B, "BASE_DIV": "70"},
    "chase30":    {**B, "CHASE_DIV": "30"},
    "room25_bd70":     {**B, "ROOM_NUM": "5", "ROOM_DEN": "2", "BASE_DIV": "70"},
    "room25_chase30":  {**B, "ROOM_NUM": "5", "ROOM_DEN": "2", "CHASE_DIV": "30"},
    "bd70_chase30":    {**B, "BASE_DIV": "70", "CHASE_DIV": "30"},
    "all3":       {**B, "ROOM_NUM": "5", "ROOM_DEN": "2", "BASE_DIV": "70", "CHASE_DIV": "30"},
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
        out = p.stdout
    finally:
        try: os.unlink(path)
        except OSError: pass
    return name, c, e, out

with ThreadPoolExecutor(max_workers=4) as ex:
    res = list(ex.map(run, JOBS))

head = re.compile(r"N (\d+) days (\d+) PF ([\d.]+) R (-?[\d.]+) dd ([\d.]+) wr ([\d.]+)% pts (\d+) ddPts (\d+)"
                  r" \| tr R (-?[\d.]+) pts (\d+) \| te R (-?[\d.]+) pts (\d+)")
for name, c, e, out in res:
    line = (out.splitlines() or [""])[0]
    m = head.search(line)
    if not m:
        print(f"{name:18s} c={c:3d} e={e:3d} FAIL {line}")
        continue
    v = m.groups()
    print(f"{name:18s} c={c:3d} e={e:3d} N {v[0]:>5s} PF {v[2]:>5s} R {v[3]:>7s} dd {v[4]:>5s} wr {v[5]:>4s}%"
          f" pts {v[6]:>8s} | trR {v[8]:>6s} teR {v[10]:>6s}")

print("\n--- serie anual (c=0 e=0) ---")
for name in ("B", "room25", "all3"):
    out = next(o for n, c, e, o in res if n == name and c == 0 and e == 0)
    print(f"[{name}]")
    for ln in out.splitlines():
        if ln.startswith("Y "):
            print(" ", ln)
