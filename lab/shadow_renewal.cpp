// Motor de experimentos sobre el generador de senales (mismo Decide de replica.cpp),
// parametrizable por entorno para medir las propuestas:
//   SLOT0_START=300   inicio ventana Asia (minuto local)
//   MASK_RELAX=0      1 = slot 2 (NY) puede operar aunque Asia/Londres ya hayan operado
//   RULE=m0,m2        m0: en slot 0 solo estructura (higher); m2: en slot 2 solo higher/PO3
//   MIN_SPREAD=0      rechaza spread < MIN_SPREAD
//   ROOM_NUM/ROOM_DEN=2/1, WIDTH_NUM/WIDTH_DEN=2/5, CAP_DIV=80, FLOOR_DIV=300,
//   CHASE_DIV=10, BASE_DIV=80, OBJCAP=1, END_DELTA=0
//   FEAT=archivo      volca features de cada operacion aceptada
// Uso: experimento SIMBOLO DESDE HASTA COSTE EXTRA ARCHIVO
#include "../estudio/precios.h"

static int SLOT0_START = 300, MASK_RELAX = 0, MIN_SPREAD = 0;
static int ROOM_NUM = 2, ROOM_DEN = 1, WIDTH_NUM = 2, WIDTH_DEN = 5;
static int CAP_DIV = 80, FLOOR_DIV = 300, CHASE_DIV = 10, BASE_DIV = 80;
static int OBJCAP = 1, END_DELTA = 0, D1TOP = 0;
static int R_M0 = 0, R_M2 = 0;
static int MAX_BAGE = 0, MIN_BR_DIV = 0;
// Conceptos del curso no replicados en v1.11 (METODO.md ÃƒÆ’Ã†â€™ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â§4):
static int FS = 0;       // failure swing (episodio 3) como patrÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â³n adicional (modelo 5)
static int PARTIAL = 0;  // salida parcial: mitad a +1R, stop de la resta a la entrada
static int GAPDIV = 0;   // rechaza si el gap de apertura diaria > precio/GAPDIV
static const char *DROP_CELLS = 0, *DROP_SIDE = 0;
static FILE *ffeat = 0;

static bool cellin(const char *s, int slot, int model, int dir) {
  if (!s || !*s) return false;
  char buf[512];
  snprintf(buf, sizeof buf, "%s", s);
  for (char *p = strtok(buf, ","); p; p = strtok(NULL, ",")) {
    int a = 0, b = 0, c = 9;
    int k = sscanf(p, "%d:%d:%d", &a, &b, &c);
    if (k < 2) continue;
    if (a != slot || b != model) continue;
    if (k == 3 && c != dir) continue;
    return true;
  }
  return false;
}

static int envi(const char *k, int d) {
  const char *s = getenv(k);
  return (s && *s) ? atoi(s) : d;
}
static int has_tok(const char *s, const char *tok) {
  if (!s) return 0;
  const char *p = s;
  size_t L = strlen(tok);
  while ((p = strstr(p, tok))) {
    int ok = (p == s || p[-1] == ',') && (p[L] == 0 || p[L] == ',');
    if (ok) return 1;
    p += L;
  }
  return 0;
}
static int SlotK(int t) {
  if (t >= SLOT0_START && t < 390) return 0;
  if (t >= 600 && t < 690) return 1;
  if ((t >= 991 && t < 1050) || (t >= 1081 && t < 1110)) return 2;
  if (t >= 1260 && t < 1320) return 3;
  return -1;
}
static int EndTimeK(int slot, int day) {
  int e = EndTime(slot, day);
  return e + END_DELTA;
}

struct Feat {
  int slot, model, dir, risk, spread, base, width, dist, room, chase;
  int higher, raid, next, wick, bage, sstart;
  int h1r, h3r, h4r, m15r, m5r, d1r;
  int red1, redb, gap;
};
static Feat F;

// Failure swing (episodio 3 del curso): la vela previa crea el extremo, la nueva
// NO llega a tomarlo y arranca al lado contrario (ÃƒÆ’Ã†â€™ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â«mientras sube, comprasÃƒÆ’Ã†â€™ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â»).
// strict=1 exige ademÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¡s que el extremo previo sea un swing real (menor/mayor que el
// de la vela anterior a ÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â©l). No requiere ninguna otra confirmaciÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â³n segÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Âºn el profesor.
static bool Fs(const Frame &f, int dir, int strict) {
  if (f.count < 3) return false;
  if (dir > 0) {
    if (!(f.b.c < f.b.o)) return false;  // la previa baja y crea el mÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â­nimo
    if (!(f.a.l > f.b.l)) return false;  // la nueva no toma su mÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â­nimo
    if (!(f.a.c > f.a.o)) return false;  // y sube
    if (strict && !(f.b.l < f.c.l)) return false;
  } else {
    if (!(f.b.c > f.b.o)) return false;
    if (!(f.a.h < f.b.h)) return false;
    if (!(f.a.c < f.a.o)) return false;
    if (strict && !(f.b.h > f.c.h)) return false;
  }
  return true;
}

static int ctx=0,local=0,phase=0;
static FILE *sf=nullptr;
#include "idea_memory.h"
static Idea ideas[6][2][2]; static int liveIdeas[2], renewedIdeas[2]; static int evidence[2][3], dest[2][3];
static void observe(State &v) {
 Frame *frames[]={&v.h1,&v.h3,&v.h4,&v.d1,&v.m15,&v.m5};
 for(int j=0;j<2;j++){ liveIdeas[j]=renewedIdeas[j]=0;
  int side=j?1:-1;
  for(int m=0;m<3;m++){evidence[j][m]=0;dest[j][m]=0;}
  for(int k=0;k<6;k++){
   Frame &f=*frames[k]; if(f.count<3)continue;
   for(int m=0;m<2;m++){ Idea &q=ideas[k][j][m]; int event=0; if(v.Breaker(-side) && (Reversal(v.m5,-side)||Third(v.m5,-side)||Reversal(v.m15,-side)||Third(v.m15,-side)))event=-side; if(v.Breaker(side) && (Reversal(v.m5,side)||Third(v.m5,side)||Reversal(v.m15,side)||Third(v.m15,side)))event=side; q.step(v.m1.a.t,v.m1.a.l,v.m1.a.h,v.m1.a.c,event); bool valid=m==0?Reversal(f,side):Third(f,side); Bar &root=m==0?f.b:f.c; Bar &sweep=m==0?f.a:f.b; if(valid && q.origin!=root.t)q.start(root.t,side,Target(root,side),Edge(sweep,side),v.m1.a.t); if(q.phase==1||q.phase==2||q.phase==3||(q.phase==0&&q.pending))liveIdeas[j]++; if(q.phase==3)renewedIdeas[j]++; } if(Reversal(f,side)){evidence[j][0]|=1<<k; int t=Target(f.b,side); if(!dest[j][0]||side*(t-dest[j][0])>0)dest[j][0]=t;}
   if(Third(f,side)){evidence[j][1]|=1<<k; int t=Target(f.c,side); if(!dest[j][1]||side*(t-dest[j][1])>0)dest[j][1]=t;}
   if((k==0||k==4)&&side*(Edge(f.a,side)-f.a.o)<0)evidence[j][2]|=1<<k;
  }
 }
 local=v.Breaker(1)?1:(v.Breaker(-1)?-1:0);
 int a=evidence[0][0]|evidence[0][1]|evidence[0][2], b=evidence[1][0]|evidence[1][1]|evidence[1][2];
 ctx=a&&b?5:(a?-1:(b?1:0));
 phase=ctx==5?5:(!ctx||!local?0:(ctx==local?1:2));
}
static bool DecideK(State &v, int minute, int bid, int spread, int mask, Signal &s) {
  int slot = SlotK(minute % 1440);
  if (slot < 0 || (mask & (1 << slot)) != 0) return false;
  if (slot < 3 && mask != 0) {
    if (!(MASK_RELAX && slot == 2)) return false;
  }
  if (v.d1.count < 3 || v.m1.a.t != minute - 1 || spread < 0 || spread > 450 || bid <= 0)
    return false;
  if (spread < MIN_SPREAD) return false;
  bool reduced = GoodFriday(minute / 1440);
  if ((slot == 1 && !reduced) || (slot >= 2 && reduced)) return false;
  int close = v.m1.a.c;
  int dir = 1;
  if (slot == 0) {
    if (v.d1.b.c >= v.d1.b.o) return false;
    if (!Reversal(v.h1, 1) && !Third(v.h1, 1) &&
        !Reversal(v.h3, 1) && !Third(v.h3, 1) &&
        !Reversal(v.h4, 1) && !Third(v.h4, 1) &&
        !Reversal(v.d1, 1) && !Third(v.d1, 1)) return false;
  }
  if (slot == 1) dir = close >= v.d1.a.o ? 1 : -1;
  if (slot == 2) {
    int anchor = (minute % 1440 >= 1081) ? v.h3.a.o : v.nyOpen;
    if (anchor == 0 || close == anchor) return false;
    dir = close > anchor ? 1 : -1;
  }
  if (slot == 3) {
    int mid = (v.d1.a.h + v.d1.a.l) / 2;
    if (close == mid) return false;
    dir = close > mid ? 1 : -1;
  }
  if (slot >= 2 && dir * (close - v.h3.a.o) <= 0) return false;
  if (!v.Breaker(dir) || dir * (close - v.m1.a.o) <= 0) return false;
  bool higher = Reversal(v.h1, dir) || Reversal(v.h3, dir) || Reversal(v.h4, dir);
  bool raid = Reversal(v.m15, dir) || Reversal(v.m5, dir);
  bool next = Third(v.m5, dir) || Third(v.m15, dir) || Third(v.h1, dir);
  bool wick = dir * (Edge(v.h1.a, dir) - v.h1.a.o) < 0 || dir * (Edge(v.m15.a, dir) - v.m15.a.o) < 0;
  bool wickok = (slot == 1 || slot == 2) && wick;
  bool fs = FS && (Fs(v.m15, dir, FS > 1) || Fs(v.h1, dir, FS > 1));
  if (!higher && !raid && !next && !fs && !wickok) return false;
  if (slot == 0 && R_M0 && !higher) return false;
  if (slot == 2 && R_M2 && !higher && (raid || next)) return false;
  int model = higher ? 1 : (raid ? 2 : (next ? 3 : (fs && !wickok ? 5 : 4)));
  int entry = bid + (dir > 0 ? spread : 0);
  int base = dir * (entry - Edge(v.h1.a, dir)) + spread;
  if (base > entry / BASE_DIV) return false;
  // Lectura de gaps del curso: descartar la jornada si la apertura gap-ea demasiado.
  if (GAPDIV) {
    long long g = (long long)v.d1.a.o - v.d1.b.c;
    if (g < 0) g = -g;
    if (g * GAPDIV > entry) return false;
  }
  int width = MinI((v.d1.b.h - v.d1.b.l) * WIDTH_NUM / WIDTH_DEN, entry / CAP_DIV);
  int risk = MaxI(base, MaxI(width, entry / FLOOR_DIV));
  if (risk < 4 * spread || risk < 1 || dir * (bid - close) > risk / CHASE_DIV) return false;
  int bage = (dir > 0 ? v.m1.a.t - v.peakT : v.m1.a.t - v.troughT);
  if (MIN_BR_DIV && base * MIN_BR_DIV < risk) return false;
  if (MAX_BAGE && bage > MAX_BAGE) return false;
  s.dir = dir;
  s.stop = entry - dir * risk;
  int room = risk * ROOM_NUM / ROOM_DEN;
  if (room < risk) room = risk;
  int obj = Target(v.d1.b, dir);
  int dist = dir * (obj - entry);
  if (OBJCAP && dist >= risk && dir * (obj - Target(v.d1.a, dir)) > 0) room = MinI(room, dist);
  if (D1TOP && dist >= risk && dist <= 2*risk && dir * (obj - Target(v.d1.a, dir)) > 0) room = MinI(room, dist);
  s.goal = entry + dir * room;
  if (!Room(dir, entry, s.stop, s.goal)) return false;
  s.model = model;
  F.slot = slot; F.model = model; F.dir = dir; F.risk = risk; F.spread = spread;
  F.base = base; F.width = width; F.dist = dist; F.room = room;
  F.chase = dir * (bid - close);
  F.higher = higher; F.raid = raid; F.next = next; F.wick = wick;
  F.bage = (dir > 0 ? v.m1.a.t - v.peakT : v.m1.a.t - v.troughT);
  F.sstart = minute % 1440 - (slot == 0 ? SLOT0_START : slot == 1 ? 600 : slot == 2 ? (minute % 1440 >= 1081 ? 1081 : 991) : 1260);
  F.h1r = v.h1.a.h - v.h1.a.l; F.h3r = v.h3.a.h - v.h3.a.l; F.h4r = v.h4.a.h - v.h4.a.l;
  F.m15r = v.m15.a.h - v.m15.a.l; F.m5r = v.m5.a.h - v.m5.a.l; F.d1r = v.d1.a.h - v.d1.a.l;
  F.red1 = v.d1.b.c < v.d1.b.o; F.redb = v.d1.a.c < v.d1.a.o;
  F.gap = v.m1.a.o - v.m1.b.c;
  return true;
}

// Salida parcial del curso (clase 63 / matemÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¡tica de prop firms): al tocar +1R se
// cierra la mitad y el stop de la resta pasa a la entrada. ConvenciÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â³n del motor:
// en vela ambigua se imputa primero la pÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â©rdida. pnl en puntos equivalentes al
// tamaÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â±o original (una ganadora completa sigue valiendo 2R, con parcial 1,5R).
static Result simulateP(int i, int dir, int entry, int stop, int goal,
                        int cutoff, int extra, int risk) {
  Result r;
  bool banked = false;
  for (int j = i; j < n; j++) {
    const Bar &b = rows[j].b;
    int offset = dir < 0 ? rows[j].spread + extra : 0;
    int o = b.o + offset;
    r.idx = j;
    int live = banked ? entry : stop;
    int fav = Target(b, dir) + offset;  // extremo favorable de la vela (con ask si venta)
    if (dir * (o - live) <= 0) {        // hueco adverso al abrir: salida al precio de apertura
      int rest = dir * (o - entry);
      r.pnl = banked ? (risk + rest) / 2 : rest;
      r.reason = -2;
      return r;
    }
    if (dir * (o - goal) >= 0) {        // hueco favorable: objetivo
      r.pnl = banked ? (risk + 2 * risk) / 2 : 2 * risk;
      r.reason = 2;
      return r;
    }
    if (b.t >= cutoff || j == n - 1) {  // salida por tiempo
      int rest = dir * (o - entry);
      r.pnl = banked ? (risk + rest) / 2 : rest;
      r.reason = 0;
      return r;
    }
    if (dir * (Edge(b, dir) + offset - live) <= 0) {  // stop de la parte viva
      int rest = dir * (live - entry);
      r.pnl = banked ? (risk + rest) / 2 : rest;
      r.reason = -1;
      return r;
    }
    if (!banked && dir * (fav - entry) >= risk) {    // toca +1R
      if (dir * (fav - goal) >= 0) {                 // y en la misma vela llega a 2R
        r.pnl = (risk + 2 * risk) / 2;
        r.reason = 1;
        return r;
      }
      banked = true;                                 // banca la mitad; la resta sigue
      continue;
    }
    if (banked && dir * (fav - goal) >= 0) {         // la resta alcanza el objetivo
      r.pnl = (risk + 2 * risk) / 2;
      r.reason = 1;
      return r;
    }
  }
  r.idx = n;
  r.pnl = 0;
  r.reason = 0;
  return r;
}

int main(int argc, char **argv) {
  if (argc < 7) {
    fprintf(stderr, "experimento SIMBOLO DESDE HASTA PUNTOS_COSTE SPREAD_EXTRA ARCHIVO\n");
    return 2;
  }
  const char *rule = getenv("RULE");
  R_M0 = has_tok(rule, "m0"); R_M2 = has_tok(rule, "m2");
  SLOT0_START = envi("SLOT0_START", 300);
  MASK_RELAX = envi("MASK_RELAX", 0);
  MIN_SPREAD = envi("MIN_SPREAD", 0);
  ROOM_NUM = envi("ROOM_NUM", 2); ROOM_DEN = envi("ROOM_DEN", 1);
  WIDTH_NUM = envi("WIDTH_NUM", 2); WIDTH_DEN = envi("WIDTH_DEN", 5);
  CAP_DIV = envi("CAP_DIV", 80); FLOOR_DIV = envi("FLOOR_DIV", 300);
  CHASE_DIV = envi("CHASE_DIV", 10); BASE_DIV = envi("BASE_DIV", 80);
  OBJCAP = envi("OBJCAP", 1); END_DELTA = envi("END_DELTA", 0); D1TOP = envi("D1TOP", 0);
  MAX_BAGE = envi("MAX_BAGE", 0); MIN_BR_DIV = envi("MIN_BR_DIV", 0);
  FS = envi("FS", 0); PARTIAL = envi("PARTIAL", 0); GAPDIV = envi("GAPDIV", 0);
  DROP_CELLS = getenv("DROP_CELLS"); DROP_SIDE = getenv("DROP_SIDE");
  const char *fp = getenv("FEAT");
  if (fp && *fp) {
    ffeat = fopen(fp, "w");
    if (ffeat)
      fprintf(ffeat, "minute,exit,slot,model,dir,risk,spread,base,width,dist,room,chase,"
                     "higher,raid,next,wick,bage,sstart,h1r,h3r,h4r,m15r,m5r,d1r,red1,redb,gap,"
                     "r,net_points,reason\n");
  }
  int a = atoi(argv[2]), z = atoi(argv[3]), cost = atoi(argv[4]), extra = atoi(argv[5]);
  if (a < 2017 || z > 2026 || a > z || cost < 0 || extra < 0) return 2;
  load(argv[1], a - 1, z);
  FILE *f = fopen(argv[6], "w");
  if (!f) return 3;
  fprintf(f, "minute,exit,session,model,side,entry,stop,target,spread,net_points,r,reason\n");
  State st; st.Clear(); sf=fopen("lab/shadow_renewal.csv","w"); if(!sf)return 5; fprintf(sf,"minute,slot,context,local,state,accepted,side,model,r,crt,third,po3,crt_target,third_target,live,renewed\n");
  int yr = a, mask = 0, day = -1, lastExit = -1, days[12] = {0};
  Stats q[12] = {}, qp[12] = {}, tr = {}, te = {}, trP = {}, teP = {};
  for (int i = 1; i < n; i++) {
    st.Add(rows[i - 1].b); observe(st);
    if (i < first[a]) continue;
    while (yr < z && first[yr + 1] <= i) yr++;
    const Bar &b = rows[i].b;
    int t = b.t % 1440, d = b.t / 1440, slot = SlotK(t);
    if (d != day) { day = d; mask = 0; days[0]++; days[yr - a + 1]++; }
    if (slot < 0 || i <= lastExit || ((1 << slot) & mask) || st.d1.count < 3 || st.m1.a.t != b.t - 1)
      continue;
    int spread = rows[i].spread + extra;
    Signal s;
    if (!DecideK(st, b.t, b.o, spread, mask, s)) { if(local)fprintf(sf,"%d,%d,%d,%d,%d,0,0,0,0,%d,%d,%d,%d,%d,%d,%d\n",b.t,slot,ctx,local,phase,evidence[local>0][0],evidence[local>0][1],evidence[local>0][2],dest[local>0][0],dest[local>0][1],liveIdeas[local>0],renewedIdeas[local>0]); continue; }
    if (cellin(DROP_CELLS, slot, s.model, s.dir)) continue;
    if (cellin(DROP_SIDE, slot, s.model, s.dir)) continue;
    int entry = b.o + (s.dir == 1 ? spread : 0);
    if (!Room(s.dir, entry, s.stop, s.goal)) { fprintf(stderr, "bad sl/tp\n"); return 4; }
    Result res = PARTIAL
                     ? simulateP(i, s.dir, entry, s.stop, s.goal, d * 1440 + EndTimeK(slot, d),
                                 extra, abs(entry - s.stop))
                     : simulate(i, s.dir, entry, s.stop, s.goal, d * 1440 + EndTimeK(slot, d), extra);
    lastExit = res.idx; mask |= 1 << slot;
    int pnl = res.pnl - cost;
    double net = pnl / (double)abs(entry - s.stop);
    fprintf(f, "%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%.8f,%d\n", b.t, rows[lastExit].b.t, slot, s.model,
            s.dir, entry, s.stop, s.goal, spread, pnl, net, res.reason);
    if (ffeat)
      fprintf(ffeat, "%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,"
                      "%d,%d,%d,%d,%d,%d,%d,%d,%d,%.8f,%d,%d\n",
              b.t, rows[lastExit].b.t, F.slot, F.model, F.dir, F.risk, F.spread, F.base,
              F.width, F.dist, F.room, F.chase, F.higher, F.raid, F.next, F.wick, F.bage,
              F.sstart, F.h1r, F.h3r, F.h4r, F.m15r, F.m5r, F.d1r, F.red1, F.redb, F.gap,
              net, pnl, res.reason);
    fprintf(sf,"%d,%d,%d,%d,%d,1,%d,%d,%.8f,%d,%d,%d,%d,%d,%d,%d\n",b.t,slot,ctx,local,phase,s.dir,s.model,net,evidence[s.dir>0][0],evidence[s.dir>0][1],evidence[s.dir>0][2],dest[s.dir>0][0],dest[s.dir>0][1],liveIdeas[s.dir>0],renewedIdeas[s.dir>0]); q[yr - a + 1].add(d, net); q[0].add(d, net);
    qp[yr - a + 1].add(d, pnl); qp[0].add(d, pnl);
    if (yr <= 2023) { tr.add(d, net); trP.add(d, pnl); } else { te.add(d, net); teP.add(d, pnl); }
  }
  fclose(f); fclose(sf);
  if (ffeat) fclose(ffeat);
  printf("N %d days %d PF %.3f R %.2f dd %.2f wr %.1f%% pts %d ddPts %.0f | tr R %.2f pts %.0f | te R %.2f pts %.0f\n",
         q[0].count, q[0].days, q[0].pf(), q[0].net, q[0].dd, 100. * q[0].win / q[0].count,
         (int)qp[0].net, qp[0].dd, tr.net, trP.net, te.net, teP.net);
  for (int j = 1; j <= z - a + 1; j++)
    if (q[j].count)
      printf("Y %d %d %.2f %.3f %.2f %.1f %d\n", a + j - 1, q[j].count, q[j].net, q[j].pf(),
             q[j].dd, 100. * q[j].win / q[j].count, (int)qp[j].net);
  return 0;
}
