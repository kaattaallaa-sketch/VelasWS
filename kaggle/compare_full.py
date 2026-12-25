# Contraste global de la salida por anios (out_*.csv) con la verdad C++ (v110_local.csv)
import glob
import numpy as np

D = "/mnt/c/Users/victo/Desktop/REA/velas_rattle"
ref_p = "/mnt/c/Users/victo/Desktop/REA/velas_rattle/v110_local.csv"
gnames = None
rows = []
for p in sorted(glob.glob(f"{D}/out_20*.csv")):
    with open(p) as fh:
        lines = [ln.strip() for ln in fh if ln.strip()]
    head, body = lines[0].split(","), lines[1:]
    if gnames is None:
        gnames = head
    rows.extend([ln.split(",") for ln in body])

def load(p, header_expected):
    with open(p) as fh:
        lines = [ln.strip() for ln in fh if ln.strip()]
    h = lines[0].split(",")
    body = [ln.split(",") for ln in lines[1:]]
    return h, body

hr, rr = load(ref_p, None)
hm, rm = load(f"{D}/out_2019.csv", None)
print("header ref :", hr)
print("header mine:", gnames)
print("rows ref", len(rr), "mine", len(rows))
keys_idx = [0, 4]
sr = {(b[0], b[4]): b for b in rr}
sm = {(b[0], b[4]): b for b in rows}
print("solo ref:", len(set(sr) - set(sm)), "solo mio:", len(set(sm) - set(sr)))
order = sorted(sr.keys())
mism = 0
for k in order:
    if k not in sm:
        continue
    a, b = sr[k], sm[k]
    diffs = []
    for ci, name in enumerate(hr):
        if name == "r":
            if abs(float(a[ci]) - float(b[ci])) > 2e-6:
                diffs.append((name, a[ci], b[ci]))
        elif a[ci] != b[ci]:
            diffs.append((name, a[ci], b[ci]))
    if diffs:
        mism += 1
        if mism <= 10:
            print("DIF", k, diffs)
print("filas con diferencias:", mism, "de", len(order))
# orden temporal de 'exit' y suma R
print("suma R ref:", sum(float(b[hr.index('r')]) for b in rr),
      "mio:", sum(float(b[gnames.index('r')]) for b in rows))
