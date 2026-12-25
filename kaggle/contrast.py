import numpy as np

ref = np.genfromtxt("/mnt/c/Users/victo/Desktop/VELAS/VelasWS/lab/v110.csv",
                    delimiter=",", names=True, dtype=None, encoding="utf-8")
mine = np.genfromtxt("/mnt/c/Users/victo/Desktop/REA/velas_rattle/v110_kaggle.csv",
                     delimiter=",", names=True, dtype=None, encoding="utf-8")
print("ref", len(ref), "mine", len(mine))
keys_r = (ref["minute"], ref["side"])
keys_m = (mine["minute"], mine["side"])
sr = set(zip(*keys_r)); sm = set(zip(*keys_m))
only_r = sorted(sr - sm); only_m = sorted(sm - sr)
print("solo ref:", len(only_r), "solo mio:", len(only_m))
print("primeras solo ref:", only_r[:8])
print("primeras solo mio:", only_m[:8])
# primera divergencia en orden temporal
both = sorted(sr & sm)
rt = {int(m): i for i, m in enumerate(ref["minute"])}
mt = {int(m): i for i, m in enumerate(mine["minute"])}
for m, s in both:
    a = ref[rt[m]]; b = mine[mt[m]]
    diffs = [c for c in ref.dtype.names
             if str(a[c]) != str(b[c])]
    if diffs:
        print("primera divergencia fila ref:", m)
        for c in diffs:
            print(f"  {c}: ref={a[c]} mio={b[c]}")
        break
else:
    print("todas las comunes identicas")
# por anio
ry = ref["minute"] // 1440; yy = 1970 + ry * 400 // 146097
my = mine["minute"] // 1440; yy2 = 1970 + my * 400 // 146097
import collections
c1 = collections.Counter(yy); c2 = collections.Counter(yy2)
for y in sorted(c1 | c2):
    print(y, "ref", c1.get(y, 0), "mio", c2.get(y, 0))
