# R por celda slot x model x dir en dos mitades temporales
import numpy as np
d = np.genfromtxt("/mnt/c/Users/victo/Desktop/REA/velas_rattle/v110_local.csv",
                  delimiter=",", names=True, dtype=None, encoding="utf-8")
minute = d["minute"].astype(np.int64)
r = d["r"].astype(np.float64)
s = d["session"].astype(np.int64)
mo = d["model"].astype(np.int64)
dr = d["side"].astype(np.int64)
yr = 1970 + (minute // 1440) * 400 // 146097
A = yr <= 2023
B = yr >= 2024
print("celda            train(2019-23) ops/R      test(2024-26) ops/R")
for sv in sorted(set(s.tolist())):
    for mv in sorted(set(mo.tolist())):
        for dv in sorted(set(dr.tolist())):
            m = (s == sv) & (mo == mv) & (dr == dv)
            if not m.any():
                continue
            ma = m & A; mb = m & B
            print(f"slot{sv} m{mv} dir{dv:+d}   {int(ma.sum()):4d} / {r[ma].sum():7.2f}      "
                  f"{int(mb.sum()):4d} / {r[mb].sum():7.2f}")
print("\nagregado slot x model (sin dir):")
for sv in sorted(set(s.tolist())):
    for mv in sorted(set(mo.tolist())):
        m = (s == sv) & (mo == mv)
        if not m.any():
            continue
        ma = m & A; mb = m & B
        print(f"slot{sv} m{mv}        {int(ma.sum()):4d} / {r[ma].sum():7.2f}      "
              f"{int(mb.sum()):4d} / {r[mb].sum():7.2f}")
