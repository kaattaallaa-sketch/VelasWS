# Puerto numpy vectorizado del nucleo VelasWS (WSCore.mqh via replica.cpp).
# Reproduce lab/v110.csv y las estadisticas de controles_R.csv sin MT5.
import sys, time, os
import numpy as np

BASE = os.environ.get("USTEC_BASE", "/mnt/c/Users/victo/Desktop/VELAS/VelasWS")
A = int(os.environ.get("A", "2019"))
Z = int(os.environ.get("Z", "2026"))
COST = int(os.environ.get("COST", "0"))
EXTRA = int(os.environ.get("EXTRA", "0"))
CAP_DIV = int(os.environ.get("CAP_DIV", "80"))
FLOOR_DIV = int(os.environ.get("FLOOR_DIV", "300"))
OBJCAP = int(os.environ.get("OBJCAP", "1"))
ROOM_NUM = int(os.environ.get("ROOM_NUM", "2"))
ROOM_DEN = int(os.environ.get("ROOM_DEN", "1"))
BASE_DIV = int(os.environ.get("BASE_DIV", "80"))
MIN_SPREAD = int(os.environ.get("MIN_SPREAD", "0"))
MIN_BR_DIV = int(os.environ.get("MIN_BR_DIV", "0"))
_rule = os.environ.get("RULE", "")
_toks = [t.strip() for t in _rule.split(",") if t.strip()]
R_M0 = ("m0" in _toks) or (_rule == "mejora")
R_M2 = ("m2" in _toks) or (_rule == "mejora")

def load_rows(a, z):
    arrs = []
    for y in range(a - 1, z + 1):
        arr = np.load(f"{BASE}/lab/USTEC/{y}.npy")
        if arr.dtype.names:  # structured: t,o,h,l,c,spread
            m = {n: i for i, n in enumerate(arr.dtype.names)}
            order = [m['t'], m['o'], m['h'], m['l'], m['c'], m['spread']]
            arrs.append(np.stack([arr[arr.dtype.names[i]] for i in order], axis=1))
        else:
            arrs.append(arr.astype(np.int64).reshape(-1, 6))
    r = np.concatenate(arrs)
    assert (np.diff(r[:, 0]) > 0).all(), "orden"
    return r

def good_friday(day):
    if day % 7 != 1:
        return False
    y = 1970 + day * 400 // 146097
    a = y % 19; b = y // 100; c = y % 100
    d = b // 4; e = b % 4
    f = (b + 8) // 25; g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4; k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    z = h + l - 7 * m + 114
    first = 365 * (y - 1970) + (y - 1) // 4 - (y - 1) // 100 + (y - 1) // 400 - 477
    leap = 1 if (y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)) else 0
    easter = first + leap + (59 if z // 31 == 3 else 90) + z % 31
    return day == easter - 2

def frames(t, o, h, l, c, size, offset):
    """Agregados por cubo, indexados por posicion de barra (estado hasta esa barra)."""
    start = t - (t - offset) % size
    ub, bi = np.unique(start, return_inverse=True)
    M = np.int64(1) << 40
    a_h = np.maximum.accumulate(h + M * bi) - M * bi
    a_l = np.minimum.accumulate(l - M * bi) + M * bi
    fst = np.searchsorted(start, ub)
    nxt = np.append(fst[1:], len(t))
    b_o = o[fst]; b_h = np.maximum.reduceat(h, fst)
    b_l = np.minimum.reduceat(l, fst); b_c = c[nxt - 1]
    def prev(arr, k):
        out = np.zeros(n, np.int64)
        ok = bi >= k
        out[ok] = arr[bi[ok] - k]
        return out
    n = len(t)
    d = {
        "a_t": start, "a_o": b_o[bi], "a_h": a_h, "a_l": a_l, "a_c": c,
        "b_t": prev(ub, 1), "b_o": prev(b_o, 1), "b_h": prev(b_h, 1),
        "b_l": prev(b_l, 1), "b_c": prev(b_c, 1),
        "c_t": prev(ub, 2), "c_h": prev(b_h, 2), "c_l": prev(b_l, 2),
        "c_o": prev(b_o, 2), "c_c": prev(b_c, 2),
        "d_o": prev(b_o, 3), "count": bi + 1,
    }
    for k2, v in d.items():
        d[k2] = np.asarray(v, dtype=np.int64)
    assert len(d["a_t"]) == n
    return d

def crt_v(rl, rh, sl, sh, sc):
    res = np.zeros(len(rl), np.int64)
    base = (sc > rl) & (sc < rh)
    res[base & (sl < rl) & (sh < rh)] = 1
    res[base & (sh > rh) & (sl > rl)] = -1
    return res

def sh1(x):
    out = np.zeros_like(x)
    out[1:] = x[:-1]
    return out

def main():
    t0 = time.time()
    rows = load_rows(A, Z)
    t, o, h, l, c, sp = (rows[:, i].astype(np.int64) for i in range(6))
    spread = sp + EXTRA
    n = len(t)
    print(f"barras={n} ({time.time()-t0:.1f}s)")

    # marcos vectorizados, estado hasta p
    F = {k: frames(t, o, h, l, c, *sz) for k, sz in
         {"m5": (5, 0), "m15": (15, 0), "m30": (30, 0), "h1": (60, 0),
          "h3": (180, 60), "h4": (240, 0), "d1": (1440, 0)}.items()}
    print(f"marcos ({time.time()-t0:.1f}s)")

    # breakers: actualizacion en Add(k=p): m1.b=p-1, m1.c=p-2, k=p
    # condicion: h[p-1] >= h[p-2] && h[p-1] > h[p]  (y l invertido)
    condH = np.zeros(n, bool); condL = np.zeros(n, bool)
    valH = np.zeros(n, np.int64); valL = np.zeros(n, np.int64)
    pkH = np.zeros(n, np.int64); pkL = np.zeros(n, np.int64)
    condH[2:] = (h[1:n-1] >= h[0:n-2]) & (h[1:n-1] > h[2:n])
    condL[2:] = (l[1:n-1] <= l[0:n-2]) & (l[1:n-1] < l[2:n])
    valH[2:] = h[1:n-1]; valL[2:] = l[1:n-1]
    pkH[2:] = t[1:n-1]; pkL[2:] = t[1:n-1]
    def ffill(cond, val):
        idx = np.where(cond, np.arange(n), -1)
        idx = np.maximum.accumulate(idx)
        return np.where(idx >= 0, val[np.maximum(idx, 0)], 0)
    brH_p = ffill(condH, valH); pkH_p = ffill(condH, pkH)
    brL_p = ffill(condL, valL); pkL_p = ffill(condL, pkL)
    brH = sh1(brH_p); pkH_d = sh1(pkH_p)
    brL = sh1(brL_p); pkL_d = sh1(pkL_p)
    print(f"breakers ({time.time()-t0:.1f}s)")

    # ny_open: primera apertura del dia en [990,1050), ffilled; 0 antes
    day = t // 1440
    inw = (t % 1440 >= 990) & (t % 1440 < 1050)
    newday = np.empty(n, bool); newday[0] = True; newday[1:] = day[1:] != day[:-1]
    # primera barra in-window por dia, via reduceat sobre limites de dia
    days_u = np.unique(day)
    dstart = np.searchsorted(day, days_u)
    dend = np.append(dstart[1:], n)
    fwin_day_v = np.minimum.reduceat(np.where(inw, np.arange(n), n), dstart)
    has_win = fwin_day_v < dend
    ny_p = np.zeros(n, np.int64)
    dio = np.searchsorted(days_u, day)
    fw = np.where(has_win[dio], fwin_day_v[dio], n)
    ny_p = np.where(np.arange(n) >= fw, o[np.minimum(fw, n - 1)], 0)
    ny = sh1(ny_p)
    print(f"ny_open ({time.time()-t0:.1f}s)")

    # decision en barra i usa estado p=i-1 -> sh1 sobre todo lo de F y m1
    m1 = {"a_t": t, "a_o": o, "a_h": h, "a_l": l, "a_c": c,
          "b_c": np.concatenate(([0], c[:-1])),
          "c_c": np.concatenate(([0, 0], c[:-2]))}
    S = {k: {kk: sh1(vv) for kk, vv in v.items()} for k, v in F.items()}
    m1S = {k: sh1(v) for k, v in m1.items()}

    tm = t % 1440
    slot = np.full(n, -1, np.int64)
    slot[(tm >= 300) & (tm < 390)] = 0
    slot[(tm >= 600) & (tm < 690)] = 1
    slot[((tm >= 991) & (tm < 1050)) | ((tm >= 1081) & (tm < 1110))] = 2
    slot[(tm >= 1260) & (tm < 1320)] = 3

    close = m1S["a_c"]                      # c[i-1]
    prev1_ok = m1S["a_t"] == t - 1          # barra anterior consecutiva
    cnt_ok = S["d1"]["count"] >= 3
    gf = np.array([good_friday(int(d)) for d in np.unique(day)])
    gf_day = gf[np.searchsorted(np.unique(day), day)]

    # dir por slot
    d1a = S["d1"]; d1b_t = S["d1"]["b_t"]
    dir_arr = np.ones(n, np.int64)
    anchor = np.where(tm >= 1081, S["h3"]["a_o"], ny)
    dir_arr = np.where(slot == 1, np.where(close >= d1a["a_o"], 1, -1), dir_arr)
    dir_arr = np.where(slot == 2, np.where(close > anchor, 1, -1), dir_arr)
    mid = (d1a["a_h"] + d1a["a_l"]) // 2
    dir_arr = np.where(slot == 3, np.where(close > mid, 1, -1), dir_arr)

    def crt_of(fk, lo_b, hi_b):
        f = S[fk]
        return crt_v(f[lo_b + "_l"], f[lo_b + "_h"], f["a_l"], f["a_h"], f["a_c"])

    # reversal(f,dir)=crt(f.b,f.a)==dir ; third(f,dir)=crt(f.c,f.b)==dir & recorridos
    def rev(fk, dr):
        r = crt_of(fk, "b", "a")
        return r == dr
    def third(fk, dr):
        f = S[fk]
        r = crt_v(f["c_l"], f["c_h"], f["b_l"], f["b_h"], f["b_c"])
        tg_c = np.where(dr > 0, f["c_h"], f["c_l"]); tg_a = np.where(dr > 0, f["a_h"], f["a_l"])
        ed_a = np.where(dr > 0, f["a_l"], f["a_h"]); ed_b = np.where(dr > 0, f["b_l"], f["b_h"])
        return (r == dr) & (dr * (tg_c - tg_a) > 0) & (dr * (ed_a - ed_b) > 0)

    brk = {}
    for dr in (1, -1):
        level = brH if dr > 0 else brL
        pk = pkH_d if dr > 0 else pkL_d
        bc = m1S["b_c"]; ac = m1S["a_c"]; at = m1S["a_t"]
        brk[dr] = (level > 0) & (at - pk <= 30) & \
                  ((dr * (bc - level) <= 0) & (dr * (ac - level) > 0))

    ok = slot >= 0
    ok &= prev1_ok & cnt_ok & (spread >= 0) & (spread <= 450) & (o > 0) & (spread >= MIN_SPREAD)

    # slot 0: D1 previo rojo + patron superior
    s0 = slot == 0
    ok &= ~s0 | (d1b_t > 0) & (S["d1"]["b_c"] < S["d1"]["b_o"]) & (
        rev("h1", 1) | third("h1", 1) | rev("h3", 1) | third("h3", 1) |
        rev("h4", 1) | third("h4", 1) | rev("d1", 1) | third("d1", 1))
    # slot 1: solo viernes santo; slot>=2: no viernes santo
    ok &= ~((slot == 1) & ~gf_day)
    ok &= ~((slot >= 2) & gf_day)
    # slot 2: ancla
    ok &= ~(slot == 2) | ((anchor != 0) & (close != anchor))
    # slot 3: mid
    ok &= ~(slot == 3) | (close != mid)
    # NY: no comprar bajo H3 ni vender sobre ella
    ok &= ~(slot >= 2) | (dir_arr * (close - S["h3"]["a_o"]) > 0)
    # breaker + cuerpo
    dr_m = dir_arr
    brk_sel = np.where(dr_m > 0, brk[1], brk[-1])
    ok &= brk_sel & (dr_m * (close - m1S["a_o"]) > 0)

    higher = rev("h1", 1) | rev("h3", 1) | rev("h4", 1)
    higher = np.where(dr_m > 0, higher, rev("h1", -1) | rev("h3", -1) | rev("h4", -1))
    raid = np.where(dr_m > 0, rev("m15", 1) | rev("m5", 1),
                    rev("m15", -1) | rev("m5", -1))
    nxt = np.where(dr_m > 0, third("m5", 1) | third("m15", 1) | third("h1", 1),
                   third("m5", -1) | third("m15", -1) | third("h1", -1))
    edge_h1 = np.where(dr_m > 0, S["h1"]["a_l"], S["h1"]["a_h"])
    edge_m15 = np.where(dr_m > 0, S["m15"]["a_l"], S["m15"]["a_h"])
    wick = (dr_m * (edge_h1 - S["h1"]["a_o"]) < 0) | \
           (dr_m * (edge_m15 - S["m15"]["a_o"]) < 0)
    ok &= higher | raid | nxt | (((slot == 1) | (slot == 2)) & wick)

    model = np.where(higher, 1, np.where(raid, 2, np.where(nxt, 3, 4)))

    # RULE=m0,m2 (o "mejora"): en Asia (slot 0) y NY (slot 2) solo estructura o PO3
    if R_M0:
        ok &= ~((slot == 0) & ~higher)
    if R_M2:
        ok &= ~((slot == 2) & ~higher & (raid | nxt))

    entry = o + np.where(dr_m > 0, spread, 0)
    ed_h1 = np.where(dr_m > 0, S["h1"]["a_l"], S["h1"]["a_h"])
    base = dr_m * (entry - ed_h1) + spread
    ok &= base <= entry // BASE_DIV
    width = np.minimum((d1a["b_h"] - d1a["b_l"]) * 2 // 5, entry // CAP_DIV)
    risk = np.maximum(base, np.maximum(width, entry // FLOOR_DIV))
    ok &= (risk >= 4 * spread) & (risk >= 1) & (dr_m * (o - close) <= risk // 10)
    if MIN_BR_DIV:
        ok &= ~(base * MIN_BR_DIV < risk)
    stop = entry - dr_m * risk
    amt = risk * ROOM_NUM // ROOM_DEN
    amt = np.where(amt < risk, risk, amt)
    obj = np.where(dr_m > 0, d1a["b_h"], d1a["b_l"])
    dist = dr_m * (obj - entry)
    if OBJCAP:
        obj_a = np.where(dr_m > 0, d1a["a_h"], d1a["a_l"])
        cut = dist >= risk
        cut &= dr_m * (obj - obj_a) > 0
        amt = np.where(cut, np.minimum(amt, dist), amt)
    goal = entry + dr_m * amt
    ok &= (dr_m * (entry - stop) > 0) & (dr_m * (goal - entry) >= dr_m * (entry - stop))

    cand = np.where(ok)[0]
    dm = os.environ.get("DEBUG_MINUTE")
    if dm:
        tgt = int(dm)
        for i in np.where((t >= tgt - 10) & (t <= tgt + 10))[0]:
            if int(slot[i]) < 0:
                continue
            print(f"i={i} t={t[i]} o={o[i]} sp={sp[i]} close={close[i]} "
                  f"ny={ny[i]} h3ao={S['h3']['a_o'][i]} d1ao={S['d1']['a_o'][i]} "
                  f"brH={brH[i]} pkH={pkH_d[i]} brL={brL[i]} pkL={pkL_d[i]} "
                  f"slot={slot[i]} dir={dir_arr[i]} ok={bool(ok[i])}")
    # solo decisiones desde el inicio del anio A (como first[a] en replica.cpp)
    # civil_from_days (Hinnant, era marzo): y=yoe+era*400; enero/febrero suman 1
    days_c = t // 1440
    z = days_c + 719468
    era = z // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    y = era * 400 + yoe
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    m = mp + np.where(mp < 10, 3, -9)
    year_arr = y + (m <= 2)
    first_a = int(np.searchsorted(year_arr, A))
    cand = cand[cand >= first_a]
    print(f"candidatos={len(cand)} first_a={first_a} ({time.time()-t0:.1f}s)")

    # simulacion por senal (igual que precios.h, con coste/imputacion stop primero)
    def simulate(i, dr, entry_i, stop_i, goal_i, cutoff):
        j0 = i
        j1 = int(np.searchsorted(t, cutoff, side="left"))  # primera barra >= cutoff
        hi = min(j1 + 1, n)  # la barra cutoff entra (razon 0 tras comprobar open)
        oo = o[j0:hi] + np.where(dr < 0, sp[j0:hi] + EXTRA, 0)
        e = np.where(dr < 0, h[j0:hi] + sp[j0:hi] + EXTRA, l[j0:hi])
        tg = np.where(dr < 0, l[j0:hi] + sp[j0:hi] + EXTRA, h[j0:hi])
        bStop = dr * (oo - stop_i) <= 0
        bGoal = dr * (oo - goal_i) >= 0
        bCut = t[j0:hi] >= cutoff
        bSE = dr * (e - stop_i) <= 0
        bGE = dr * (tg - goal_i) >= 0
        anyHit = bStop | bGoal | bCut | bSE | bGE
        if not anyHit.any():  # sin salida: ultima barra, como j==n-1 en C++
            k = len(oo) - 1
            return dr * (int(oo[k]) - entry_i), n - 1, 0
        k = int(np.argmax(anyHit))
        oo_k = int(oo[k])
        if bStop[k]:
            return dr * (oo_k - entry_i), j0 + k, -2
        if bGoal[k]:
            return dr * (goal_i - entry_i), j0 + k, 2
        if bCut[k]:
            return dr * (oo_k - entry_i), j0 + k, 0
        if bSE[k]:
            return dr * (stop_i - entry_i), j0 + k, -1
        return dr * (goal_i - entry_i), j0 + k, 1

    # aceptacion secuencial
    mask = 0; daycur = -1; lastExit = -1
    stats = {"count": 0, "days": set(), "net": 0.0, "sum2": 0.0,
             "pos": 0.0, "win": 0, "peak": 0.0, "dd": 0.0, "pts": 0}
    out = []
    for i in cand:
        ti = int(t[i]); d = ti // 1440
        if d != daycur:
            daycur = d; mask = 0
        s = int(slot[i])
        if i <= lastExit:
            continue
        bit = 1 << s
        if mask & bit:
            continue
        if s < 3 and mask != 0:
            continue
        dr = int(dir_arr[i]); e = int(entry[i]); st_ = int(stop[i]); g = int(goal[i])
        if dr * (e - st_) <= 0 or dr * (g - e) < dr * (e - st_):
            continue
        cutoff = d * 1440 + (900 if good_friday(d) else (1020 if s == 0 else 1140 if s in (1, 2) else 1350))
        pnl, jx, reason = simulate(i, dr, e, st_, g, cutoff)
        lastExit = jx; mask |= bit
        net = (pnl - COST) / abs(e - st_)
        st = stats
        st["pts"] += pnl - COST
        st["count"] += 1; st["days"].add(d); st["net"] += net; st["sum2"] += net * net
        if net > 0:
            st["win"] += 1; st["pos"] += net
        if st["net"] > st["peak"]:
            st["peak"] = st["net"]
        if st["peak"] - st["net"] > st["dd"]:
            st["dd"] = st["peak"] - st["net"]
        out.append(f"{ti},{int(t[jx])},{s},{int(model[i])},{dr},{e},{st_},{g},{int(spread[i])},{pnl-COST},{net:.8f},{reason}")

    s = stats
    pf = s["pos"] / (s["pos"] - s["net"]) if s["pos"] - s["net"] > 0 else 99
    wr = 100.0 * s["win"] / s["count"] if s["count"] else 0
    print(f"TOTAL ops={s['count']} dias={len(s['days'])} suma_R={s['net']:.2f} "
          f"PF={pf:.3f} ddR={s['dd']:.2f} wr={wr:.2f}% pts={s['pts']} ({time.time()-t0:.1f}s)")

    outpath = f"{BASE}/lab/v110_np.csv"
    with open(outpath, "w") as f:
        f.write("minute,exit,session,model,side,entry,stop,target,spread,net_points,r,reason\n")
        f.write("\n".join(out) + "\n")
    print("csv:", outpath)

    # contraste con la replica C++
    ref = f"{BASE}/lab/v110.csv"
    try:
        rv = np.loadtxt(ref, delimiter=",", skiprows=1, usecols=(0, 4, 5), dtype=np.int64)
        mine = np.loadtxt(outpath, delimiter=",", skiprows=1, usecols=(0, 4, 5), dtype=np.int64)
        if len(rv) == len(mine):
            dif = int((rv != mine).any(axis=1).sum())
            print(f"contraste v110.csv: filas={len(rv)} diferencias={dif}")
        else:
            print(f"contraste v110.csv: filas ref={len(rv)} mias={len(mine)}")
    except FileNotFoundError:
        print("v110.csv no existe; sin contraste fila a fila")

if __name__ == "__main__":
    main()
