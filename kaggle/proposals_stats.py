# Estadisticas para elegir las siguientes palancas: riesgo, spread, hora fina, dia, USD-proxy (puntos)
import numpy as np

def load(p):
    d = np.genfromtxt(p, delimiter=",", names=True, dtype=None, encoding="utf-8")
    return d

base = load("/mnt/c/Users/victo/Desktop/REA/velas_rattle/v110_local.csv")
mej = load("/mnt/c/Users/victo/Desktop/REA/velas_rattle/v110_mejora_kaggle.csv")

def col(d, n):
    return d[n].astype(np.int64)

for tag, d in (("BASE", base), ("MEJORA", mej)):
    np_ = col(d, "net_points").astype(float)
    r = d["r"].astype(float)
    risk = np.abs(col(d, "entry") - col(d, "stop"))
    print(f"== {tag}: ops={len(d)} R={r.sum():.2f} net_points={np_.sum():.0f} "
          f"risk_med={np.median(risk):.0f}")

d = base
r = d["r"].astype(float)
np_ = col(d, "net_points").astype(float)
risk = np.abs(col(d, "entry") - col(d, "stop"))
sp = col(d, "spread")
tm = col(d, "minute") % 1440
day = col(d, "minute") // 1440
slot = col(d, "session")
model = col(d, "model")
side = col(d, "side")
yr = 1970 + day * 400 // 146097

print("\n== riesgo (puntos): ops / R / R-op / net_points / net_pts-op / coste 50 en R")
edges = [0, 1000, 1500, 2000, 2500, 3000, 4000, 6000, 10**9]
for a, b in zip(edges, edges[1:]):
    m = (risk >= a) & (risk < b)
    if not m.any():
        continue
    print(f"risk {a:5d}-{b:5d} ops={int(m.sum()):4d} R={r[m].sum():8.2f} R/op={r[m].sum()/m.sum():6.3f} "
          f"pts={np_[m].sum():9.0f} pts/op={np_[m].sum()/m.sum():8.1f} cost50_R={-50*m.sum()/np.mean(risk[m]):7.1f}")

print("\n== spread: ops / R / R-op")
for v in sorted(set(sp.tolist())):
    m = sp == v
    print(f"sp={v:4d} ops={int(m.sum()):4d} R={r[m].sum():8.2f} R/op={r[m].sum()/m.sum():6.3f}")

print("\n== hora fina 15 min (solo donde hay ops): ops / R / R-op / pts")
q = tm // 15
for v in sorted(set(q.tolist())):
    m = q == v
    print(f"{v*15//60:02d}:{v*15%60:02d} ops={int(m.sum()):4d} R={r[m].sum():8.2f} R/op={r[m].sum()/m.sum():6.3f} pts={np_[m].sum():8.0f}")

print("\n== dia de semana (0=dom): ops / R / R-op / pts")
wd = (day + 4) % 7
for v in sorted(set(wd.tolist())):
    m = wd == v
    print(f"wd={v} ops={int(m.sum()):4d} R={r[m].sum():8.2f} R/op={r[m].sum()/m.sum():6.3f} pts={np_[m].sum():8.0f}")

print("\n== dia de semana x sesion: ops / R")
for sv in sorted(set(slot.tolist())):
    row = []
    for v in range(7):
        m = (slot == sv) & (wd == v)
        if m.any():
            row.append(f"{v}:{int(m.sum())}/{r[m].sum():6.1f}")
    print(f"slot{sv} " + " ".join(row))

print("\n== MEJORA vs BASE: net_points total y por sesion")
for tag, dd in (("base", base), ("mejora", mej)):
    p = col(dd, "net_points").astype(float)
    s = col(dd, "session")
    print(tag, "pts total", round(p.sum()), " ".join(f"s{sv}:{p[s==sv].sum():.0f}" for sv in sorted(set(s.tolist()))))

print("\n== R y pts por anio base/mejora")
for tag, dd in (("base", base), ("mejora", mej)):
    rr = dd["r"].astype(float); pp = col(dd, "net_points").astype(float)
    y = 1970 + (col(dd, "minute") // 1440) * 400 // 146097
    print(tag, " ".join(f"{int(yy)}:{rr[y==yy].sum():6.1f}/{pp[y==yy].sum():8.0f}" for yy in sorted(set(y.tolist()))))
