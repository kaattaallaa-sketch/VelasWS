#include <stdio.h>
#include <stdlib.h>
#include "precios.h"

int passed=0;
void check(bool good,const char *label){
 if(!good){fprintf(stderr,"FAIL %s\n",label);exit(1);}
 passed++;
}
Bar bar(int t,int o,int h,int l,int c){
 Bar b; b.t=t;b.o=o;b.h=h;b.l=l;b.c=c;
 return b;
}
int main(){
 Bar r=bar(0,120,150,100,130);
 Bar sweep=bar(60,130,135,90,115);
 Bar bad=bar(60,130,135,90,99);
 Bar both=bar(60,130,151,90,120);
 Bar inside=bar(60,130,140,105,110);
 Bar shortBar=bar(60,130,155,105,110);
 check(Crt(r,sweep)==1,"purga y regreso");
 check(Crt(r,shortBar)==-1,"purga bajista");
 check(Crt(r,both)==0,"objetivo ya barrido");
 check(Crt(r,inside)==0,"interior");
 check(Crt(r,bad)==0,"cierre fuera");
 sweep.l=100;
 check(Crt(r,sweep)==0,"igualar no basta");
 sweep.l=95;sweep.c=100;
 check(Crt(r,sweep)==0,"cierre en frontera");
 check(!Breaks(1,110,115,115),"sin ruptura al cierre");
 check(!Breaks(1,116,117,115),"no repetir la ruptura");
 check(Breaks(1,115,116,115),"cierre supera máximo");
 check(Breaks(-1,115,114,115),"cierre pierde mínimo");
 check(!Room(1,120,95,142),"compra tarde");
 check(Room(-1,140,150,130),"venta 1R");
 check(!Room(-1,140,130,150),"stop invertido");
 check(!Room(1,120,120,125),"sin riesgo");
 Frame f; f.Clear();
 for(int i=0;i<180;i++)f.Push(bar(1500+i,50,51+i,48,50),180,60);
 check(f.count==1 && f.a.h==230 && f.a.t==1500,"H3 NY");
 f.Push(bar(1680,52,55,49,53),180,60);
 check(f.b.h==230 && f.a.h==55 && f.a.t==1680,"H3 cerrada");
 State st;st.Clear();
 st.Add(bar(1440,100,103,99,102));
 st.Add(bar(1441,102,108,100,104));
 check(st.brH==0,"pivote no confirmado");
 st.Add(bar(1442,104,104,88,91));
 check(st.brH==108 && st.peakT==1441,"pivote confirmado");
 st.Add(bar(1443,91,109,89,105));
 check(!st.Breaker(1),"mecha no basta");
 st.Add(bar(1444,105,110,101,109));
 check(st.Breaker(1),"cierra por encima del breaker");
 st.Add(bar(1445,109,115,107,111));
 check(!st.Breaker(1),"sin reentrada");
 check(GoodFriday(18719),"Viernes Santo de 2021");
 check(!GoodFriday(18718) && !GoodFriday(18726),"sin extender festivo");
 check(Slot(299)==-1 && Slot(300)==0 && Slot(390)==-1,"ventana asiática");
 check(Slot(990)==-1 && Slot(991)==2 && Slot(1050)==-1,"apertura NY");
 check(Slot(1260)==3 && Slot(1320)==-1,"continuación NY");
 check(EndTime(3,18718)==1350,"salida antes de cierre");
 check(EndTime(0,18719)==900,"sesión reducida");
 State ny;ny.Clear();
 ny.Add(bar(1440+989,120,123,119,122));
 check(ny.nyOpen==0,"no anticipar apertura");
 ny.Add(bar(1440+994,117,127,116,124));
 check(ny.nyOpen==117,"primera cotización tras interrupción");
 ny.Add(bar(2880+65,123,128,119,125));
 check(ny.nyOpen==0,"reinicio diario");
 check(Slot(1080)==-1 && Slot(1081)==2 && Slot(1110)==-1,"nueva H1 en continuación");
 // Un caso de compra en 09:31 NY. El precio ha recuperado ambas aperturas.
 int day=20000, t=day*1440+991;
 State x;x.Clear();
 x.d1.count=3;x.d1.b=bar(t-2000,998000,1010000,990000,1000000);
 x.d1.a=bar(t-991,997000,1000000,995000,999900);
 x.h1.a=bar(t-31,999000,1000000,997000,999900);
 x.h3.a=x.h1.a;x.nyOpen=999300;
 x.m1.a=bar(t-1,999700,1000000,999500,999900);
 x.m1.b=bar(t-2,999700,999750,999300,999600);
 x.peakT=t-3;x.brH=999800;
 Signal sig;
 check(Decide(x,t,999900,100,0,sig) && sig.dir==1,"compra PO3");
 check(sig.stop==992000 && sig.goal==1016000,"riesgo 8000 y objetivo 2R");
 check(!Decide(x,t,999900,451,0,sig),"spread excesivo");
 check(!Decide(x,t,999900,100,1,sig),"sin doblar la sesión");
 check(!Decide(x,t,999900,100,4,sig),"sin duplicar entrada");
 x.h3.a.o=1000200;
 check(!Decide(x,t,999900,100,0,sig),"H3 contraria");
 x.h3.a.o=999000;x.m1.a.t=t-2;
 check(!Decide(x,t,999900,100,0,sig),"ruptura obsoleta");
 x.m1.a.t=t-1;
 check(!Decide(x,t,1001000,100,0,sig),"salto al ejecutar");
 x.h1.a.l=965000;
 check(!Decide(x,t,999900,100,0,sig),"extremo lejano");
 x.h1.a=bar(t-31,1001000,1003000,999000,999900);
 x.h3.a=x.h1.a;x.nyOpen=1000400;
 x.m1.a=bar(t-1,1000200,1000250,999850,999900);
 x.m1.b=bar(t-2,1000150,1000300,1000100,1000200);
 x.troughT=t-3;x.brL=1000000;
 check(Decide(x,t,999900,100,0,sig) && sig.dir==-1,"venta PO3");
 check(sig.stop==1007900 && sig.goal==983900,"protección vendedora");
 check(sig.model==4,"PO3 sin barrida completa");
 State z=x;
 z.troughT=t-31;
 check(z.Breaker(-1),"pivote de hace 30 minutos respecto al cierre");
 z.troughT--;
 check(!z.Breaker(-1),"pivote caducado");
 z=x;z.d1.count=2;
 check(!Decide(z,t,999900,100,0,sig),"sin dos días completos previos");
 check(!Decide(x,t,0,100,0,sig) && !Decide(x,t,999900,-1,0,sig),"cotización inválida");
 z=x;z.d1.b.l=997000;
 check(Decide(z,t,999900,100,0,sig) && sig.goal==999900-2*(sig.stop-999900),"extremo D1 demasiado cercano");
 z=x;z.d1.a.l=z.d1.b.l;
 check(Decide(z,t,999900,100,0,sig) && sig.goal==983900,"extremo D1 ya consumido");
 z=x;z.nyOpen=0;
 check(!Decide(z,t,999900,100,0,sig),"sin apertura de efectivo");
 z.m1.a.t=t+89;z.troughT=t+87;
 check(Decide(z,t+90,999900,100,0,sig),"segunda ventana anclada en H3");
 check(!Decide(z,t+90,999900,100,1<<2,sig),"sin repetir tras apertura");
 z=x;z.m1.a.t=t+268;z.troughT=t+266;
 z.d1.a.h=1008000;
 check(!Decide(z,t+269,999900,100,4,sig),"tarde sin señal CRT");
 z.h1.b=bar(t+180,1000500,1001500,995500,1000000);
 check(Decide(z,t+269,999900,100,4,sig)&&sig.model==1,"tarde con barrida H1");
 check(!Decide(z,t+269,999900,100,12,sig),"tarde ya ocupada");
 z.d1.a.h=1004800;
 check(!Decide(z,t+269,999900,100,4,sig),"sin sesgo en el centro de D1");
 Frame b;b.Clear();
 b.c=r;b.b=bar(1,110,143,96,120);b.a=bar(2,118,149,98,142);
 check(Third(b,1),"tercera vela alcista");
 b.a.h=150;
 check(!Third(b,1),"tercera ha igualado el objetivo");
 b.a.h=149;b.a.l=96;
 check(!Third(b,1),"tercera ha igualado la barrida");
 b.b=bar(1,145,152,105,130);b.a=bar(2,123,150,101,110);
 check(Third(b,-1),"tercera vela bajista");
 b.a.h=153;
 check(!Third(b,-1),"tercera bajista invalidada");
 int fridays[]={17270,17620,18005,18362,18719,19097,19454,19811,20196,20546};
 for(int i=0;i<10;i++){
    check(GoodFriday(fridays[i])&&!GoodFriday(fridays[i]-7)&&!GoodFriday(fridays[i]+7),"fecha gregoriana del Viernes Santo");
 }
 check(Slot(599)==-1 && Slot(600)==1 && Slot(689)==1 && Slot(690)==-1,"inicio y fin de Londres");
 check(EndTime(0,20000)==1020 && EndTime(2,20000)==1140 && EndTime(3,20000)==1350,"salidas en día normal");
 // Pruebas independientes de los supuestos de la réplica, que no ejecuta órdenes.
 n=2;rows[0].b=bar(1,1000,1110,890,980);rows[0].spread=10;
 rows[1].b=bar(2,1000,1000,1000,1000);rows[1].spread=10;
 check(simulate(0,1,1010,900,1100,2).pnl==-110,"ambigüedad OHLC penaliza compra");
 check(simulate(0,-1,1000,1100,900,2).pnl==-100,"ambigüedad OHLC penaliza venta");
 rows[0].b=bar(1,880,950,870,890);
 check(simulate(0,1,1010,900,1100,2).pnl==-130,"hueco en contra");
 rows[0].b=bar(1,1110,1120,1100,1110);
 check(simulate(0,1,1010,900,1100,2).pnl==90,"no mejorar objetivo por hueco a favor");
 rows[0].b=bar(1,1000,1050,950,990);
 check(simulate(0,-1,1000,1100,900,2).pnl==-10,"venta cierra al ask");
 check(simulate(0,1,1010,900,1100,2).pnl==-10,"compra cierra al bid");
 printf("%d OK\n",passed);
}
