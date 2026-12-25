# Compara un CSV de salida (Kaggle o local) con la verdad C++ v110_local.csv
import sys
import numpy as np

mine_p = sys.argv[1] if len(sys.argv) > 1 else \
    "/mnt/c/Users/victo/Desktop/REA/velas_rattle/v110_kaggle.csv"
ref_p = sys.argv[2] if len(sys.argv) > 2 else \
    "/mnt/c/Users/victo/Desktop/REA/velas_rattle/v110_local.csv"

def load(p):
    with open(p) as fh:
        lines = [ln.strip() for ln in fh if ln.strip()]
    h = lines[0].split(",")
    return h, [ln.split(",") for ln in lines[1:]]

hr, rr = load(ref_p)
hm, rm = load(mine_p)
assert hr == hm, (hr, hm)
print("ref", len(rr), "mine", len(rm), "cols", len(hr))
sr = {(b[0], b[4]): b for b in rr}
sm = {(b[0], b[4]): b for b in rm}
print("solo ref:", len(set(sr) - set(sm)), "solo mio:", len(set(sm) - set(sr)))
mism = 0
for k in sorted(sr):
    if k not in sm:
        continue
    a, b = sr[k], sm[k]
    for ci, name in enumerate(hr):
        if name == "r":
            bad = abs(float(a[ci]) - float(b[ci])) > 2e-6
        else:
            bad = a[ci] != b[ci]
        if bad:
            mism += 1
            if mism <= 8:
                print("DIF", k, name, a[ci], b[ci])
            break
print("filas con diferencias:", mism)
ri = hr.index("r")
print("suma R ref:", sum(float(b[ri]) for b in rr), "mine:", sum(float(b[ri]) for b in rm))
