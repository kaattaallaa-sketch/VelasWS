# Atribucion del filo de la replica C++ (lab/v110.csv): sesion, patron, anio, lado, hora, duracion.
import sys
import numpy as np
import collections

path = sys.argv[1] if len(sys.argv) > 1 else \
    "/mnt/c/Users/victo/Desktop/VELAS/VelasWS/lab/v110.csv"
d = np.genfromtxt(path, delimiter=",", names=True, dtype=None, encoding="utf-8")
print("ops:", len(d), "campos:", d.dtype.names)

minute = d["minute"].astype(np.int64)
exitm = d["exit"].astype(np.int64)
r = d["r"].astype(np.float64)
session = d["session"].astype(np.int64)
model = d["model"].astype(np.int64)
side = d["side"].astype(np.int64)
reason = d["reason"].astype(np.int64) if "reason" in d.dtype.names else None
year = 1970 + (minute // 1440) * 400 // 146097

SNAME = {0: "Asia", 1: "LondresVS", 2: "NY/ap+2a", 3: "Tarde"}
MNAME = {1: "barrida H1/H3/H4", 2: "barrida M5/M15", 3: "tercera", 4: "PO3"}

def stats(m):
    n = int(m.sum())
    rr = r[m]
    pos = rr[rr > 0].sum(); neg = -rr[rr <= 0].sum()
    pf = pos / neg if neg > 0 else float("inf")
    wr = 100.0 * (rr > 0).mean() if n else 0.0
    eq = np.cumsum(rr)
    dd = float(np.max(np.maximum.accumulate(eq) - eq)) if n else 0.0
    return n, float(rr.sum()), pf, dd, wr

def line(label, m, w=18):
    n, sr, pf, dd, wr = stats(m)
    print(f"{label:{w}s} ops={n:5d} R={sr:8.2f} R/op={sr/n if n else 0:6.3f} "
          f"PF={pf:6.3f} ddR={dd:6.2f} wr={wr:5.1f}%")

print("\n== por sesion")
for s in sorted(set(session.tolist())):
    line(SNAME.get(int(s), str(s)), session == s)

print("\n== por patron (model)")
for mo in sorted(set(model.tolist())):
    line(MNAME.get(int(mo), str(mo)), model == mo)

print("\n== por lado")
for sd in sorted(set(side.tolist())):
    line("dir=%+d" % sd, side == sd)

print("\n== sesion x patron: ops / R / R-op")
for s in sorted(set(session.tolist())):
    parts = []
    for mo in sorted(set(model.tolist())):
        m = (session == s) & (model == mo)
        n = int(m.sum())
        parts.append(f"{mo}:{n:4d}/{r[m].sum():7.2f}/{r[m].sum()/n if n else 0:5.2f}")
    print(f"{SNAME.get(int(s), str(s)):10s} " + "  ".join(parts))

print("\n== anio: total y por sesion (R)")
for y in sorted(set(year.tolist())):
    my = year == y
    n, sr, pf, dd, wr = stats(my)
    parts = "  ".join(f"{SNAME.get(int(s), str(s))[:5]}:{r[my & (session == s)].sum():7.2f}"
                      for s in sorted(set(session.tolist())))
    print(f"{int(y)} ops={n:4d} R={sr:8.2f} PF={pf:6.3f} ddR={dd:6.2f} wr={wr:5.1f}%  {parts}")

print("\n== anio x patron (R)")
for y in sorted(set(year.tolist())):
    my = year == y
    parts = "  ".join(f"{int(mo)}:{r[my & (model == mo)].sum():7.2f}"
                      for mo in sorted(set(model.tolist())))
    print(f"{int(y)} {parts}")

print("\n== sesion x patron x lado: ops / R")
for s in sorted(set(session.tolist())):
    for mo in sorted(set(model.tolist())):
        parts = []
        for sd in sorted(set(side.tolist())):
            m = (session == s) & (model == mo) & (side == sd)
            parts.append(f"dir{sd:+d}:{int(m.sum()):4d}/{r[m].sum():7.2f}")
        print(f"{SNAME.get(int(s), str(s)):10s} m{mo} " + "  ".join(parts))

print("\n== hora de entrada (tm//60): ops / R / R-op")
hh = (minute % 1440) // 60
for h in sorted(set(hh.tolist())):
    m = hh == h
    n = int(m.sum())
    print(f"h={h:02d} ops={n:4d} R={r[m].sum():8.2f} R/op={r[m].sum()/n if n else 0:6.3f}")

print("\n== duracion (min) buckets: ops / R")
dur = exitm - minute
buckets = [(1, 5), (6, 15), (16, 30), (31, 60), (61, 120), (121, 240), (241, 9999)]
for a, b in buckets:
    m = (dur >= a) & (dur <= b)
    n = int(m.sum())
    print(f"dur {a:4d}-{b:4d} ops={n:4d} R={r[m].sum():8.2f} R/op={r[m].sum()/n if n else 0:6.3f}")

if reason is not None:
    print("\n== motivo de salida (reason): ops / R")
    rn = {-2: "stop open", -1: "stop intrabar", 0: "cierre/cut", 1: "objetivo intrabar", 2: "objetivo open"}
    for rs in sorted(set(reason.tolist())):
        m = reason == rs
        n = int(m.sum())
        print(f"{rn.get(int(rs), str(rs)):16s} ops={n:4d} R={r[m].sum():8.2f}")

print("\n== concentracion")
srt = np.sort(r)[::-1]
tot = srt.sum()
for k in (5, 10, 25, 50, 100):
    print(f"top {k:3d} ops aportan {srt[:k].sum():8.2f} R ({100*srt[:k].sum()/tot:5.1f}% del total)")
# sin los 5/10 mejores dias
byday = collections.defaultdict(float)
for mnt, rv in zip(minute.tolist(), r.tolist()):
    byday[mnt // 1440] += rv
dl = sorted(byday.values())
for k in (5, 10):
    print(f"R sin {k} mejores dias: {sum(dl[:-k]):8.2f}")

print("\n== peores/mejores dias (R):")
d_sorted = sorted(byday.items(), key=lambda kv: kv[1])
print("peores :", [(int(k), round(v, 2)) for k, v in d_sorted[:8]])
print("mejores:", [(int(k), round(v, 2)) for k, v in d_sorted[-8:]])

print("\n== por anio y sesion detalle ops/R")
for y in sorted(set(year.tolist())):
    my = year == y
    parts = []
    for s in sorted(set(session.tolist())):
        m = my & (session == s)
        parts.append(f"{SNAME.get(int(s), str(s))[:5]}:{int(m.sum()):3d}/{r[m].sum():7.2f}")
    print(f"{int(y)} " + "  ".join(parts))
