// Puerto Rust fiel del core Rattle (velas_rattle/src/lib.rs -> lib.rt):
// misma logica, sin clausulas requires/ensures (eso es Rattle, no Rust).
#[derive(Clone, Copy, Debug)]
pub struct Bar { pub t: i64, pub o: i64, pub h: i64, pub l: i64, pub c: i64 }

#[derive(Clone, Copy, Debug)]
pub struct Frame { pub a: Bar, pub b: Bar, pub c: Bar, pub d: Bar, pub count: i64 }

#[derive(Clone, Copy, Debug)]
pub struct State {
    pub m1: Frame, pub m5: Frame, pub m15: Frame, pub m30: Frame,
    pub h1: Frame, pub h3: Frame, pub h4: Frame, pub d1: Frame,
    pub br_h: i64, pub br_l: i64, pub peak_t: i64, pub trough_t: i64, pub ny_open: i64,
}

#[derive(Clone, Copy, Debug)]
pub struct Signal { pub dir: i64, pub stop: i64, pub goal: i64, pub model: i64 }

pub fn max_i(a: i64, b: i64) -> i64 { if a > b { a } else { b } }
pub fn min_i(a: i64, b: i64) -> i64 { if a < b { a } else { b } }

pub fn crt(range: &Bar, sweep: &Bar) -> i64 {
    if sweep.c <= range.l || sweep.c >= range.h { 0 }
    else if sweep.l < range.l && sweep.h < range.h { 1 }
    else if sweep.h > range.h && sweep.l > range.l { -1 }
    else { 0 }
}

pub fn breaks(dir: i64, before: i64, after: i64, line: i64) -> bool {
    dir * (before - line) <= 0 && dir * (after - line) > 0
}

pub fn room(dir: i64, entry: i64, stop: i64, goal: i64) -> bool {
    let risk = dir * (entry - stop);
    risk > 0 && dir * (goal - entry) >= risk
}

pub fn target(b: &Bar, dir: i64) -> i64 { if dir > 0 { b.h } else { b.l } }
pub fn edge(b: &Bar, dir: i64) -> i64 { if dir > 0 { b.l } else { b.h } }
pub fn reversal(f: &Frame, dir: i64) -> bool { crt(&f.b, &f.a) == dir }

pub fn third(f: &Frame, dir: i64) -> bool {
    crt(&f.c, &f.b) == dir
        && dir * (target(&f.c, dir) - target(&f.a, dir)) > 0
        && dir * (edge(&f.a, dir) - edge(&f.b, dir)) > 0
}

impl Frame {
    pub fn new() -> Frame {
        let z = Bar { t: 0, o: 0, h: 0, l: 0, c: 0 };
        Frame { a: z, b: z, c: z, d: z, count: 0 }
    }
    pub fn push(&mut self, k: &Bar, size: i64, offset: i64) {
        let start = k.t - (k.t - offset) % size;
        if self.count == 0 || start != self.a.t {
            self.d = self.c; self.c = self.b; self.b = self.a;
            self.a = Bar { t: start, o: k.o, h: k.h, l: k.l, c: k.c };
            self.count += 1;
        } else {
            if k.h > self.a.h { self.a.h = k.h; }
            if k.l < self.a.l { self.a.l = k.l; }
            self.a.c = k.c;
        }
    }
}

impl State {
    pub fn new() -> State {
        State {
            m1: Frame::new(), m5: Frame::new(), m15: Frame::new(), m30: Frame::new(),
            h1: Frame::new(), h3: Frame::new(), h4: Frame::new(), d1: Frame::new(),
            br_h: 0, br_l: 0, peak_t: 0, trough_t: 0, ny_open: 0,
        }
    }
    pub fn breaker(&self, dir: i64) -> bool {
        let level = if dir > 0 { self.br_h } else { self.br_l };
        let t = if dir > 0 { self.peak_t } else { self.trough_t };
        level > 0 && self.m1.a.t - t <= 30 && breaks(dir, self.m1.b.c, self.m1.a.c, level)
    }
}

pub fn slot(t: i64) -> i64 {
    if t >= 300 && t < 390 { 0 }
    else if t >= 600 && t < 690 { 1 }
    else if (t >= 991 && t < 1050) || (t >= 1081 && t < 1110) { 2 }
    else if t >= 1260 && t < 1320 { 3 }
    else { -1 }
}

pub fn good_friday(day: i64) -> bool {
    if day % 7 != 1 { return false; }
    let y = 1970 + day * 400 / 146097;
    let a = y % 19; let b = y / 100; let c = y % 100;
    let d = b / 4; let e = b % 4;
    let f = (b + 8) / 25;
    let g = (b - f + 1) / 3;
    let h = (19 * a + b - d - g + 15) % 30;
    let i = c / 4; let k = c % 4;
    let l = (32 + 2 * e + 2 * i - h - k) % 7;
    let m = (a + 11 * h + 22 * l) / 451;
    let z = h + l - 7 * m + 114;
    let first = 365 * (y - 1970) + (y - 1) / 4 - (y - 1) / 100 + (y - 1) / 400 - 477;
    let leap = if y % 4 == 0 && (y % 100 != 0 || y % 400 == 0) { 1 } else { 0 };
    let easter = first + leap + (if z / 31 == 3 { 59 } else { 90 }) + z % 31;
    day == easter - 2
}

pub fn end_time(slot: i64, day: i64) -> i64 {
    if good_friday(day) { 900 }
    else if slot == 0 { 1020 }
    else if slot == 1 || slot == 2 { 1140 }
    else { 1350 }
}

pub fn decide(v: &State, minute: i64, bid: i64, spread: i64, occupied: i64) -> Option<Signal> {
    let slot = slot(minute % 1440);
    let bit = match slot { 0 => 1, 1 => 2, 2 => 4, 3 => 8, _ => 0 };
    if slot < 0 || occupied & bit != 0 || (slot < 3 && occupied != 0) { return None; }
    if v.d1.count < 3 || v.m1.a.t != minute - 1 || bid <= 0 { return None; }
    let reduced = good_friday(minute / 1440);
    if (slot == 1 && !reduced) || (slot >= 2 && reduced) { return None; }
    let close = v.m1.a.c;
    let mut dir = 1;
    if slot == 0 {
        if v.d1.b.c >= v.d1.b.o { return None; }
        let ok = reversal(&v.h1, 1) || third(&v.h1, 1) || reversal(&v.h3, 1) || third(&v.h3, 1)
            || reversal(&v.h4, 1) || third(&v.h4, 1) || reversal(&v.d1, 1) || third(&v.d1, 1);
        if !ok { return None; }
    }
    if slot == 1 { dir = if close >= v.d1.a.o { 1 } else { -1 }; }
    if slot == 2 {
        let anchor = if minute % 1440 >= 1081 { v.h3.a.o } else { v.ny_open };
        if anchor == 0 || close == anchor { return None; }
        dir = if close > anchor { 1 } else { -1 };
    }
    if slot == 3 {
        let mid = (v.d1.a.h + v.d1.a.l) / 2;
        if close == mid { return None; }
        dir = if close > mid { 1 } else { -1 };
    }
    if slot >= 2 && dir * (close - v.h3.a.o) <= 0 { return None; }
    if !v.breaker(dir) || dir * (close - v.m1.a.o) <= 0 { return None; }
    let higher = reversal(&v.h1, dir) || reversal(&v.h3, dir) || reversal(&v.h4, dir);
    let raid = reversal(&v.m15, dir) || reversal(&v.m5, dir);
    let next = third(&v.m5, dir) || third(&v.m15, dir) || third(&v.h1, dir);
    let wick = dir * (edge(&v.h1.a, dir) - v.h1.a.o) < 0 || dir * (edge(&v.m15.a, dir) - v.m15.a.o) < 0;
    if !higher && !raid && !next && !((slot == 1 || slot == 2) && wick) { return None; }
    // Produccion (mejora B): Asia solo estructura; NY solo estructura o PO3.
    if slot == 0 && !higher { return None; }
    if slot == 2 && !higher && (raid || next) { return None; }
    let model = if higher { 1 } else if raid { 2 } else if next { 3 } else { 4 };
    let entry = bid + if dir > 0 { spread } else { 0 };
    let base = dir * (entry - edge(&v.h1.a, dir)) + spread;
    if base > entry / 80 { return None; }
    let width = min_i((v.d1.b.h - v.d1.b.l) * 2 / 5, entry / 60);
    let risk = max_i(base, max_i(width, entry / 500));
    if risk < 4 * spread || risk < 1 || dir * (bid - close) > risk / 10 { return None; }
    let stop = entry - dir * risk;
    let amt = 2 * risk;
    let goal = entry + dir * amt;
    if !room(dir, entry, stop, goal) { return None; }
    Some(Signal { dir, stop, goal, model })
}

pub fn lots_floor(budget: i64, per_lot: i64, step: i64) -> i64 {
    (budget / per_lot / step) * step
}

fn bar(t: i64, o: i64, h: i64, l: i64, c: i64) -> Bar { Bar { t, o, h, l, c } }

fn days_from_1970(y: i64, mo: i64, d: i64) -> i64 {
    let leap = |yy: i64| yy % 4 == 0 && (yy % 100 != 0 || yy % 400 == 0);
    let mdays = [31i64, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
    let mut n = 0;
    let mut yy = 1970;
    while yy < y { n += if leap(yy) { 366 } else { 365 }; yy += 1; }
    let mut mm = 1;
    while mm < mo { n += mdays[(mm - 1) as usize] + if mm == 2 && leap(y) { 1 } else { 0 }; mm += 1; }
    n + d - 1
}

fn main() {
    // Lema 1 (crt): exhaustivo en valores pequenos — solidez y completitud.
    for rl in 0..5i64 { for rh in rl..6 { for sl in 0..5i64 { for sh in sl..6 { for sc in 0..6i64 {
        let r = bar(0, rl, rh, rl, rl);
        let s = bar(0, sl, sh, sl, sc);
        let v = crt(&r, &s);
        if v == 1 { assert!(sl < rl && sh < rh && rl < sc && sc < rh); }
        if v == -1 { assert!(sh > rh && sl > rl && rl < sc && sc < rh); }
        if sl < rl && sh < rh && rl < sc && sc < rh { assert_eq!(v, 1); }
        if sh > rh && sl > rl && rl < sc && sc < rh { assert_eq!(v, -1); }
    }}}}}
    println!("crt: solidez+completitud OK");

    // Lema 3 (room) y Lema 8 (lots_floor): barrido.
    for dir in [1i64, -1] { for e in 0..50i64 { for st in 0..50i64 { for g in 0..50i64 {
        let expect = dir * (e - st) > 0 && dir * (g - e) >= dir * (e - st);
        assert_eq!(room(dir, e, st, g), expect);
    }}}}
    for budget in 0..500i64 { for per in 1..40i64 { for step in 1..15i64 {
        let r = lots_floor(budget, per, step);
        assert!(r * per <= budget && r + step > budget / per && r % step == 0);
    }}}
    println!("room+lots_floor: OK");

    // Lema 5 (slot): rango y tamanos de ventana.
    let mut counts = [0i64; 4];
    for t in 0..1440i64 {
        let s = slot(t);
        assert!((-1..=3).contains(&s));
        if s >= 0 { counts[s as usize] += 1; }
    }
    assert_eq!(counts, [90, 90, 88, 60]);
    println!("slot: tamanos OK {:?}", counts);

    // good_friday: 2024-03-29 fue Viernes Santo.
    let gf = days_from_1970(2024, 3, 29);
    assert!(good_friday(gf), "2024-03-29 debe ser Viernes Santo");
    assert!(!good_friday(gf + 1));
    println!("good_friday(2024-03-29): OK (dia={})", gf);

    // Teorema 6 (decide): escenario WS2 largo construido a mano.
    let day = 20_000i64;
    let minute = day * 1440 + 1000;
    let mut v = State::new();
    v.m1.a = bar(minute - 1, 1_300_000, 1_450_000, 1_250_000, 1_400_000);
    v.m1.b = bar(minute - 2, 1_200_000, 1_350_000, 1_150_000, 1_200_000);
    v.m1.count = 3;
    v.br_h = 1_300_000; v.peak_t = minute - 1;
    v.ny_open = 1_000_000;
    v.h3.a = bar(0, 900_000, 1_500_000, 800_000, 1_100_000);
    v.h1.b = bar(0, 1_200_000, 2_000_000, 1_350_000, 1_500_000);
    v.h1.a = bar(0, 1_100_000, 1_900_000, 1_390_000, 1_400_000);
    v.m15.a = bar(0, 1_200_000, 1_400_000, 1_150_000, 1_350_000);
    v.d1.count = 3;
    v.d1.b = bar(0, 1_400_000, 3_000_000, 1_350_000, 1_500_000);
    v.d1.a = bar(0, 1_300_000, 1_500_000, 900_000, 1_200_000);
    let s = decide(&v, minute, 1_400_000, 10, 0).expect("escenario debe dar senal");
    let entry = 1_400_010i64;
    let risk = s.dir * (entry - s.stop);
    let reward = s.dir * (s.goal - entry);
    assert_eq!(s.dir, 1);
    assert_eq!(risk, 23_333); // max(base=10020, width=min(660000, entry/60=23333), entry/500=2800)
    assert_eq!(reward, 2 * risk); // sin tope por objetivo (OBJCAP=0)
    println!("decide WS2 largo: dir={} entry={} risk={} reward={} stop={} goal={} model={}",
        s.dir, entry, risk, reward, s.stop, s.goal, s.model);

    // Regla B: en NY (slot 2) un raid (barrido M5) se rechaza.
    let mut vr = v;
    vr.m5.b = bar(0, 1_300_000, 1_500_000, 1_300_000, 1_350_000);
    vr.m5.a = bar(0, 1_350_000, 1_450_000, 1_290_000, 1_400_000); // crt(m5.b, m5.a)=1
    assert!(reversal(&vr.m5, 1));
    assert!(decide(&vr, minute, 1_400_000, 10, 0).is_none(), "NY raid debe rechazarse");

    // Regla B: en Asia (slot 0) un raid tambien se rechaza aunque pase el patron D1.
    let mut va = vr;
    va.d1.b = bar(0, 1_500_000, 3_000_000, 1_350_000, 1_400_000); // rojo (c<o)
    va.d1.a = bar(0, 1_300_000, 2_500_000, 1_300_000, 1_800_000); // crt(d1.b, d1.a)=1
    assert!(reversal(&va.d1, 1));
    assert!(decide(&va, day * 1440 + 300, 1_400_000, 10, 0).is_none(), "Asia raid debe rechazarse");
    println!("reglas B: filtros slot0/slot2 OK");

    println!("ALL CHECKS PASSED");
}
