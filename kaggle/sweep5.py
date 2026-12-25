#!/usr/bin/env python3
# Barrido fino de los limites de proteccion del metodo (prof.:
# proteccion = 40% rango D1 previo acotada a [precio/300, precio/80])
# alrededor del paquete B (v1.11), en train 2019-2023 y test 2024-2026.
import os, re, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXP = os.path.join(WS, "lab", "bin", "exp")
B = {"RULE": "m0,m2", "CAP_DIV": "60", "OBJCAP": "0", "FLOOR_DIV": "500"}

CFG = [("B", {})]
def add(n, **kw): CFG.append((n, {k: str(v) for k, v in kw.items()}))
for v in (45, 50, 55, 65, 70, 80): add(f"cap{v}", CAP_DIV=v)
for v in (350, 400, 450, 550, 600, 700): add(f"fl{v}", FLOOR_DIV=v)
for n, d in ((1, 3), (1, 2), (3, 5)): add(f"w{n}_{d}", WIDTH_NUM=n, WIDTH_DEN=d)
for v in (70, 90): add(f"bd{v}", BASE_DIV=v)
for v in (5, 20, 30): add(f"chase{v}", CHASE_DIV=v)
for n, d in ((3, 2), (5, 2)): add(f"room{n}_{d}", ROOM_NUM=n, ROOM_DEN=d)

PAT = re.compile(r"N (\d+) days (\d+) PF ([\d.]+) R (-?[\d.]+) dd ([\d.]+) wr ([\d.]+)% pts (\d+) ddPts (\d+)"
                 r" \| tr R (-?[\d.]+) pts (\d+) \| te R (-?[\d.]+) pts (\d+)")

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
    m = PAT.search(line)
    if not m:
        return name, None, line
    v = m.groups()
    d = dict(n=int(v[0]), days=int(v[1]), pf=float(v[2]), R=float(v[3]), dd=float(v[4]),
             wr=float(v[5]), pts=int(v[6]), ddPts=int(v[7]), trR=float(v[8]),
             trPts=int(v[9]), teR=float(v[10]), tePts=int(v[11]))
    return name, d, line

with ThreadPoolExecutor(max_workers=4) as ex:
    res = list(ex.map(run, CFG))

b = next(d for n, d, _ in res if n == "B")
print(f"{'cfg':10s} {'N':>4s} {'R':>7s} {'dR':>7s} {'PF':>6s} {'dd':>5s} {'pts':>9s} {'dPts%':>7s}"
      f" {'trR':>6s} {'teR':>6s} {'tepts':>9s}  both")
ok = []
for name, d, line in sorted(res, key=lambda x: -x[1]["R"] if x[1] else 0):
    if not d:
        print(f"{name:10s} FAIL {line}")
        continue
    both = (d["trR"] > b["trR"] and d["trPts"] > b["trPts"]
            and d["teR"] > b["teR"] and d["tePts"] > b["tePts"])
    if both and name != "B": ok.append(name)
    print(f"{name:10s} {d['n']:4d} {d['R']:7.2f} {d['R']-b['R']:+7.2f} {d['pf']:6.3f} {d['dd']:5.2f}"
          f" {d['pts']:9d} {100*(d['pts']-b['pts'])/b['pts']:+7.2f} {d['trR']:6.2f} {d['teR']:6.2f}"
          f" {d['tePts']:9d}  {'YES' if both else 'no'}")
print("GANA train+test (R y pts):", ok or "ninguna")
