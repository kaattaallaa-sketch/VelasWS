#ifndef WS_HISTORICAL
#define WS_HISTORICAL
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "../WSCore.mqh"
struct Row {Bar b;int spread;};
const int cap=4000000;
Row rows[cap];
int first[2030],n=0;
void load(const char *sym,int y0,int y1){
 n=0;
 for(int y=y0;y<=y1;y++){
   first[y]=n;
   char path[512];
   if(strcmp(sym,"USTEC")!=0){fprintf(stderr,"El ensayo requiere USTEC\n");exit(1);}
   snprintf(path,sizeof(path),"lab/%s/%d.npy",sym,y);
   FILE *file=fopen(path,"rb");
   if(!file){
     if(y==y0 && y0==2016)continue;
     fprintf(stderr,"missing file %s\n",path);exit(1);
   }
   unsigned char hd[12];
   if(fread(hd,1,10,file)!=10 || memcmp(hd,"\x93NUMPY",6)!=0 || hd[6]!=1 || sizeof(Row)!=24){fprintf(stderr,"bad file %s\n",path);exit(1);}
   fseek(file,hd[8]+hd[9]*256,SEEK_CUR);
   n+=(int)fread(rows+n,sizeof(Row),cap-n,file);
   fclose(file);
   if(n>=cap){fprintf(stderr,"too many bars\n");exit(2);}
 }
 if(!n){fprintf(stderr,"no data %s\n",sym);exit(3);}
 for(int i=1;i<n;i++)if(rows[i].b.t<=rows[i-1].b.t){fprintf(stderr,"order\n");exit(4);}
 first[y1+1]=n;
}
struct Result { int pnl,idx,reason; };
Result simulate(int i,int dir,int entry,int stop,int goal,int cutoff,int spreadExtra=0){
 Result result;
 for(int j=i;j<n;j++){
   const Bar &b=rows[j].b;
   int offset=dir<0 ? rows[j].spread+spreadExtra : 0;
   int o=b.o+offset;
   int pnl=dir*(o-entry);
   result.idx=j;
   if(dir*(o-stop)<=0){result.pnl=pnl;result.reason=-2;return result;}
   if(dir*(o-goal)>=0){result.pnl=dir*(goal-entry);result.reason=2;return result;}
   if(b.t>=cutoff || j==n-1){result.pnl=pnl;result.reason=0;return result;}
   // En una vela ambigua se imputa primero la pérdida.
   if(dir*(Edge(b,dir)+offset-stop)<=0){result.pnl=dir*(stop-entry);result.reason=-1;return result;}
   if(dir*(Target(b,dir)+offset-goal)>=0){result.pnl=dir*(goal-entry);result.reason=1;return result;}
 }
 result.idx=n;result.pnl=0;result.reason=0;return result;
}
struct Stats {
 int count,win,days,last;
 double net,sum2,pos,peak,dd;
 void add(int day,double r){
  if(last!=day){last=day;days++;}
  count++;net+=r;sum2+=r*r;if(r>0){win++;pos+=r;}
  if(net>peak)peak=net;
  if(peak-net>dd)dd=peak-net;
 }
 double pf(){return pos-net>0?pos/(pos-net):99;}
 double t(){return sum2>0?net/sqrt(sum2):0;}
};
#endif
