// Precios enteros, en puntos del instrumento. Horas en minutos de servidor.
// SÃ³lo se alimenta con minutos cerrados. Usado tambiÃ©n en estudio/pruebas.cpp.
#ifndef VELAS_WS_CORE
#define VELAS_WS_CORE
struct Bar {int t,o,h,l,c;};
int MaxI(int a,int b){return a>b?a:b;}
int MinI(int a,int b){return a<b?a:b;}
int Crt(const Bar &range,const Bar &sweep){
 if(sweep.c<=range.l || sweep.c>=range.h)return 0;
 if(sweep.l<range.l && sweep.h<range.h)return 1;
 if(sweep.h>range.h && sweep.l>range.l)return -1;
 return 0;
}
bool Breaks(int side,int before,int after,int line){
 return side*(before-line)<=0 && side*(after-line)>0;
}
bool Room(int side,int entry,int stop,int goal){
 int risk=side*(entry-stop);
 return risk>0 && side*(goal-entry)>=risk;
}
int Target(const Bar &b,int side){return side>0?b.h:b.l;}
int Edge(const Bar &b,int side){return side>0?b.l:b.h;}
struct Frame {
 Bar a,b,c,d; // en construcciÃ³n hasta el Ãºltimo M1 cerrado, anterior, etc.
 int count;
 void Clear(){count=0;a.t=0;a.o=0;a.h=0;a.l=0;a.c=0;b=a;c=a;d=a;}
 void Push(const Bar &k,int size,int offset){
   int start=k.t-(k.t-offset)%size;
   if(count==0 || start!=a.t){d=c;c=b;b=a;a=k;a.t=start;count++;}
   else {a.h=MaxI(a.h,k.h);a.l=MinI(a.l,k.l);a.c=k.c;}
 }
};
// Ventanas ancladas en servidor NY +7. H3 empieza a la 01, 04, ... 16.
struct State {
 Frame m1,m5,m15,m30,h1,h3,h4,d1;
 int brH,brL,peakT,troughT,nyOpen;
 void Clear(){
   brH=0;brL=0;peakT=0;troughT=0;nyOpen=0;
   m1.Clear();m5.Clear();m15.Clear();m30.Clear();h1.Clear();h3.Clear();h4.Clear();d1.Clear();
 }
 void Add(const Bar &k){
   if(k.t/1440!=m1.a.t/1440)nyOpen=0;
   if(k.t%1440>=990 && k.t%1440<1050 && nyOpen==0)nyOpen=k.o;
   m1.Push(k,1,0);m5.Push(k,5,0);m15.Push(k,15,0);m30.Push(k,30,0);
   h1.Push(k,60,0);h3.Push(k,180,60);h4.Push(k,240,0);d1.Push(k,1440,0);
   if(m1.count<3)return;
   if(m1.b.h>=m1.c.h && m1.b.h>k.h){brH=m1.b.h;peakT=m1.b.t;}
   if(m1.b.l<=m1.c.l && m1.b.l<k.l){brL=m1.b.l;troughT=m1.b.t;}
 }
 bool Breaker(int dir){
   int level=dir>0?brH:brL;
   int t=dir>0?peakT:troughT;
   return level>0 && m1.a.t-t<=30 && Breaks(dir,m1.b.c,m1.a.c,level);
 }
};
// Cada ventana admite una sola entrada. Minutos desde medianoche del brÃ³ker.
struct Signal {int dir,stop,goal,model;};
// CÃ³mputo gregoriano de Pascua. El viernes anterior puede haber
// negociaciÃ³n de futuros en Londres pero no apertura de contado de EE. UU.
bool GoodFriday(int day){
 if(day%7!=1)return false;
 int y=1970+day*400/146097; // para marzo/abril, lejos del cambio de aÃ±o
 int a=y%19,b=y/100,c=y%100,d=b/4,e=b%4,f=(b+8)/25,g=(b-f+1)/3;
 int h=(19*a+b-d-g+15)%30,i=c/4,k=c%4,l=(32+2*e+2*i-h-k)%7;
 int m=(a+11*h+22*l)/451,z=h+l-7*m+114;
 int first=365*(y-1970)+(y-1)/4-(y-1)/100+(y-1)/400-477;
 int leap=(y%4==0 && (y%100!=0 || y%400==0))?1:0;
 return day==first+leap+(z/31==3?59:90)+z%31-2;
}
int Slot(int t){
 if(t>=300 && t<390)return 0;
 if(t>=600 && t<690)return 1;
 if((t>=991 && t<1050) || (t>=1081 && t<1110))return 2;
 if(t>=1260 && t<1320)return 3;
 return -1;
}
int EndTime(int slot,int day){
 if(GoodFriday(day))return 900;
 if(slot==0)return 1020;
 if(slot==1 || slot==2)return 1140;
 return 1350;
}
bool Reversal(const Frame &f,int dir){
 return Crt(f.b,f.a)==dir;
}
bool Third(const Frame &f,int dir){
 return Crt(f.c,f.b)==dir && dir*(Target(f.c,dir)-Target(f.a,dir))>0 &&
   dir*(Edge(f.a,dir)-Edge(f.b,dir))>0;
}
bool Decide(State &v,int minute,int bid,int spread,int mask,Signal &s){
 int slot=Slot(minute%1440);
 if(slot<0 || (mask & (1<<slot))!=0 || (slot<3 && mask!=0))return false;
 if(v.d1.count<3 || v.m1.a.t!=minute-1 || spread<0 || spread>450 || bid<=0)return false;
 bool reduced=GoodFriday(minute/1440);
 if((slot==1 && !reduced) || (slot>=2 && reduced))return false;
 int close=v.m1.a.c;
 int dir=1;
 if(slot==0){
    // Giro asiÃ¡tico: la vela roja de ayer sÃ³lo fija la zona.
    // Exigir recuperaciÃ³n de un extremo horario o superior y objetivo libre.
    if(v.d1.b.c>=v.d1.b.o)return false;
    if(!Reversal(v.h1,1) && !Third(v.h1,1) &&
       !Reversal(v.h3,1) && !Third(v.h3,1) &&
       !Reversal(v.h4,1) && !Third(v.h4,1) &&
       !Reversal(v.d1,1) && !Third(v.d1,1))return false;
 }
 if(slot==1)dir=close>=v.d1.a.o ? 1:-1;
 if(slot==2){
    // Tras las 11 NY se trabaja una vela H1 nueva dentro de la misma H3.
    // El ancla pasa de la apertura al contado al cuerpo de la H3.
    int anchor=(minute%1440>=1081) ? v.h3.a.o:v.nyOpen;
    if(anchor==0 || close==anchor)return false;
    dir=close>anchor ? 1:-1;
 }
 if(slot==3){
    int mid=(v.d1.a.h+v.d1.a.l)/2;
    if(close==mid)return false;
    dir=close>mid ? 1:-1;
 }
 // Nueva York: no comprar bajo la apertura H3 ni vender sobre ella.
 if(slot>=2 && dir*(close-v.h3.a.o)<=0)return false;
 if(!v.Breaker(dir) || dir*(close-v.m1.a.o)<=0)return false;
 bool higher=Reversal(v.h1,dir)||Reversal(v.h3,dir)||Reversal(v.h4,dir);
 bool raid=Reversal(v.m15,dir)||Reversal(v.m5,dir);
 bool next=Third(v.m5,dir)||Third(v.m15,dir)||Third(v.h1,dir);
 bool wick=dir*(Edge(v.h1.a,dir)-v.h1.a.o)<0 || dir*(Edge(v.m15.a,dir)-v.m15.a.o)<0;
 if(!higher && !raid && !next && !((slot==1 || slot==2) && wick))return false;
 // v1.11: en Asia (slot 0) sÃ³lo estructura; en NY (slot 2) sÃ³lo estructura o PO3.
 if(slot==0 && !higher)return false;
 if(slot==2 && !higher && (raid||next))return false;
 s.model=higher?1:(raid?2:(next?3:4));
 int entry=bid+(dir>0?spread:0);
 int base=dir*(entry-Edge(v.h1.a,dir))+spread;
 // Descartar expansiones tardÃ­as. Volver a evaluar sÃ³lo con otro breaker.
 if(base>entry/80)return false;
 // 40 % del rango anterior acotado a 1/60 del precio, con suelo en 1/500.
 // Nunca se recorta la distancia estructural para subir el volumen.
 int width=MinI((v.d1.b.h-v.d1.b.l)*2/5,entry/60);
 int risk=MaxI(base,MaxI(width,entry/500));
 if(risk<4*spread || risk<1 || dir*(bid-close)>risk/10)return false;
 s.dir=dir;
 s.stop=entry-dir*risk;
 int goal=0;
 Frame frames[3];
 frames[0]=v.h1; frames[1]=v.h3; frames[2]=v.h4;
 for(int j=0;j<3;j++){
   if(frames[j].count<3)continue;
   int target=0;
   if(Reversal(frames[j],dir))target=Target(frames[j].b,dir);
   else if(Third(frames[j],dir))target=Target(frames[j].c,dir);
   if(target!=0 && dir*(target-entry)>0 &&
      (goal==0 || dir*(target-goal)<0))goal=target;
 }
 if(goal==0)return false;
 s.goal=goal;
 return Room(dir,entry,s.stop,s.goal);
}
#endif
