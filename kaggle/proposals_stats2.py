# Apoyo a propuestas: buckets de 15 min en mejora, dias con Asia, composicion de dias
import numpy as np
from collections import Counter

for tag, p in (("base", "/mnt/c/Users/victo/Desktop/REA/velas_rattle/v110_local.csv"),
               ("mejora", "/mnt/c/Users/victo/Desktop/REA/velas_rattle/v110_mejora_kaggle.csv")):
    d = np.genfromtxt(p, delimiter=",", names=True, dtype=None, encoding="utf-8")
    r = d["r"].astype(float)
    tm = d["minute"].astype(np.int64) % 1440
    s = d["session"].astype(np.int64)
    pts = d["net_points"].astype(float)
    day = d["minute"].astype(np.int64) // 1440
    q = tm // 15
    print(f"=== {tag}: ops={len(d)} R={r.sum():.2f} pts={pts.sum():.0f}")
    for v in sorted(set(q.tolist())):
        m = q == v
        print(f"  {v*15//60:02d}:{v*15%60:02d} ops={int(m.sum()):4d} R={r[m].sum():7.2f} pts={pts[m].sum():8.0f}")
    comp = Counter()
    days = {}
    for dd, ss in zip(day.tolist(), s.tolist()):
        days.setdefault(dd, []).append(ss)
    for dd, ss in days.items():
        comp[tuple(sorted(set(ss)))] += 1
    print("  composicion de dias (slots):", dict(comp))
    ndays_asia = sum(1 for ss in days.values() if 0 in ss)
    print("  dias con Asia:", ndays_asia, "dias totales:", len(days))
