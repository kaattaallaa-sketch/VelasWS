import numpy as np
p = "/mnt/c/Users/victo/Desktop/REA/velas_rattle/v110_mejora_kaggle.csv"
d = np.genfromtxt(p, delimiter=",", names=True, dtype=None, encoding="utf-8")
s = d["session"].astype(int); m = d["model"].astype(int); r = d["r"].astype(float)
bad = ((s == 0) & (m != 1)) | ((s == 2) & (m != 1) & (m != 4))
print("rows", len(d), "R", round(float(r.sum()), 4), "celdas prohibidas:", int(bad.sum()))
yr = 1970 + (d["minute"].astype(np.int64) // 1440) * 400 // 146097
for y in sorted(set(yr.tolist())):
    mk = yr == y
    print(int(y), int(mk.sum()), round(float(r[mk].sum()), 2))
