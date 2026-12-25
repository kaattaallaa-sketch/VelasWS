// Ensayo rápido con el mismo código de señales. En la decisión sólo intervienen M1 cerrados,
// el bid de apertura y el spread M1 (aproximación). El árbitro final es el tester MT5.
#include "precios.h"
int main(int argc,char **argv){
 if(argc<7){fprintf(stderr,"replica SIMBOLO DESDE HASTA PUNTOS_COSTE SPREAD_EXTRA ARCHIVO\n");return 2;}
 int a=atoi(argv[2]),z=atoi(argv[3]),cost=atoi(argv[4]),extra=atoi(argv[5]);
 if(a<2017||z>2026||a>z||cost<0||extra<0)return 2;
 load(argv[1],a-1,z);
 FILE *f=fopen(argv[6],"w");
 if(!f)return 3;
 fprintf(f,"minute,exit,session,model,side,entry,stop,target,spread,net_points,r,reason\n");
 State st;st.Clear();
 int yr=a,mask=0,day=-1,lastExit=-1,days[12]={0};
 Stats q[12]={},slots[8]={};
 for(int i=1;i<n;i++){
   st.Add(rows[i-1].b);
   if(i<first[a])continue;
   while(yr<z && first[yr+1]<=i)yr++;
   const Bar &b=rows[i].b;
   int t=b.t%1440,d=b.t/1440,slot=Slot(t);
   if(d!=day){day=d;mask=0;days[0]++;days[yr-a+1]++;}
   if(slot<0||i<=lastExit||((1<<slot)&mask)||st.d1.count<3||st.m1.a.t!=b.t-1)continue;
   int spread=rows[i].spread+extra;
   Signal s;
   if(!Decide(st,b.t,b.o,spread,mask,s))continue;
   int entry=b.o+(s.dir==1?spread:0);
   if(!Room(s.dir,entry,s.stop,s.goal)){fprintf(stderr,"bad sl/tp\n");return 4;}
   Result res=simulate(i,s.dir,entry,s.stop,s.goal,d*1440+EndTime(slot,d),extra);
   lastExit=res.idx;mask|=1<<slot;
   int pnl=res.pnl-cost;
   double net=pnl/(double)abs(entry-s.stop);
   fprintf(f,"%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%.8f,%d\n",b.t,rows[lastExit].b.t,slot,s.model,s.dir,entry,s.stop,s.goal,spread,pnl,net,res.reason);
   q[yr-a+1].add(d,net);q[0].add(d,net);slots[slot].add(d,net);
 }
 fclose(f);
 for(int j=0;j<=z-a+1+8;j++){
    int k=j-(z-a+2);
    Stats &u=k<0?q[j]:slots[k];
    if(!u.count)continue;
    printf("%4d %5d %4d/%4d PF %.3f R %6.1f ddR %5.1f wr %.1f%% t %.2f\n",k<0?(j?j+a-1:0):k+10,u.count,u.days,k<0?days[j]:days[0],u.pf(),u.net,u.dd,100.*u.win/u.count,u.t());
 }
 return 0;
}
