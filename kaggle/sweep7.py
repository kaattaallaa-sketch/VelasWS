#!/usr/bin/env python3
# Conceptos del curso no replicados (ep. 3 failure swing, clase 63 parcial, gaps):
# palancas sueltas sobre B, criterio #7 (train y test, R y pts).
import os, re, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXP = os.path.join(WS, "lab", "bin", "exp")
B = {"RULE": "m0,m2", "CAP_DIV": "60", "OBJCAP": "0", "FLOOR_DIV": "500"}

CFG = [("B", {})]
def add(n, **kw): CFG.append((n, {k: str(v) for k, v in kw.items()}))
add("fs1", FS=1)
add("fs2", FS=2)
add("partial1", PARTIAL=1)
for v in (100, 150, 200, 300, 500): add(f"gap{v}", GAPDIV=v)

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
    d = dict(n=int(v[0]), pf=float(v[2]), R=float(v[3]), dd=float(v[4]), wr=float(v[5]),
             pts=int(v[6]), trR=float(v[8]), trPts=int(v[9]), teR=float(v[10]), tePts=int(v[11]))
    return name, d, line

with ThreadPoolExecutor(max_workers=4) as ex:
    res = list(ex.map(run, CFG))

b = next(d for n, d, _ in res if n == "B")
print(f"{'cfg':10s} {'N':>5s} {'R':>7s} {'dR':>7s} {'PF':>6s} {'dd':>5s} {'wr':>5s} {'pts':>9s}"
      f" {'trR':>6s} {'teR':>6s} {'tepts':>9s}  ambos")
for name, d, line in res:
    if not d:
        print(f"{name:10s} FAIL {line}")
        continue
    both = (d["trR"] > b["trR"] and d["trPts"] > b["trPts"]
            and d["teR"] > b["teR"] and d["tePts"] > b["tePts"])
    print(f"{name:10s} {d['n']:5d} {d['R']:7.2f} {d['R']-b['R']:+7.2f} {d['pf']:6.3f} {d['dd']:5.2f}"
          f" {d['wr']:5.1f} {d['pts']:9d} {d['trR']:6.2f} {d['teR']:6.2f} {d['tePts']:9d}"
          f"  {'YES' if both else 'no'}")
