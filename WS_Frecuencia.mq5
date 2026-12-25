#property strict
#property version "1.12"
#property description "Velas WS | CRT, Power of Three y confirmacion M1"
#property description "Por defecto funciona unicamente en el Probador de Estrategias."
#include <Trade/Trade.mqh>
#include "WSCore_Frecuencia.mqh"

enum PermisoWS {SOLO_PROBADOR=0, PERMITIR_DEMO=1, PERMITIR_REAL=2};
input group "Seguridad"
input PermisoWS Permiso=SOLO_PROBADOR;
input ulong Identificador=64271401;
input double RiesgoPorcentaje=0.40; // % de patrimonio por stop, antes de deslizamiento
input double MargenMaxPorcentaje=50; // % de patrimonio como mÃ¡ximo
input double ReservaLote=1.0; // coste adicional por lote ida/vuelta para dimensionar, USD
input group "Ejecucion"
input int Desviacion=15; // puntos del sÃ­mbolo
input int MaxRetraso=15; // segundos desde el comienzo de M1
input bool Detalles=false;

State feed;
CTrade tx;
int processed=-1, lastDay=-1, occupied=0;
bool testing=false;
double unit=0;
int decimals=0;
bool CheckSymbol(){return _Symbol=="USTEC" && _Digits==2;}
int AsPoints(double price){return (int)MathRound(price/unit);}
double AsPrice(int value){return NormalizeDouble(value*unit,decimals);}
void Process(const MqlRates &r){
 Bar k;
 k.t=(int)((long)r.time/60); k.o=AsPoints(r.open); k.h=AsPoints(r.high);
 k.l=AsPoints(r.low); k.c=AsPoints(r.close);
 feed.Add(k);
}
bool Sync(const int minute){
 if(processed==minute-1)return true;
 MqlRates rates[];
 const datetime until=(datetime)((long)minute*60-1);
 bool reset=(processed<0 || minute-processed>1440 || minute<processed);
 int n=reset ? CopyRates(_Symbol,PERIOD_M1,until,4600,rates)
             : CopyRates(_Symbol,PERIOD_M1,(datetime)((long)(processed+1)*60),until,rates);
 if(n<1 || (reset && n<3000))return false;
 if(reset)feed.Clear();
 for(int i=0;i<n;i++)Process(rates[i]);
 processed=minute-1;
 return true;
}
bool Rebuild(const int day,datetime now){
 if(!HistorySelect((datetime)((long)day*86400),now))return false;
 int mask=0;
 for(int i=0;i<HistoryDealsTotal();i++){
    ulong deal=HistoryDealGetTicket(i);
    if(!deal)return false;
    if(HistoryDealGetString(deal,DEAL_SYMBOL)!=_Symbol ||
       (ulong)HistoryDealGetInteger(deal,DEAL_MAGIC)!=Identificador ||
       HistoryDealGetInteger(deal,DEAL_ENTRY)!=DEAL_ENTRY_IN)continue;
    int slot=Slot((int)(HistoryDealGetInteger(deal,DEAL_TIME)/60%1440));
    if(slot>=0)mask|=(1<<slot);else mask=255;
 }
 occupied=mask;lastDay=day;
 return true;
}
bool Success(){
 uint code=tx.ResultRetcode();
 return code==TRADE_RETCODE_DONE || code==TRADE_RETCODE_DONE_PARTIAL || code==TRADE_RETCODE_PLACED;
}
bool Manage(const int minute){
 bool busy=false;
 for(int i=PositionsTotal()-1;i>=0;i--){
    ulong ticket=PositionGetTicket(i);
    if(ticket==0 || PositionGetString(POSITION_SYMBOL)!=_Symbol)continue;
    busy=true;
    if((ulong)PositionGetInteger(POSITION_MAGIC)!=Identificador)continue;
    int opened=(int)(PositionGetInteger(POSITION_TIME)/60);
    int slot=Slot(opened%1440);
    if(slot<0 || minute>=opened-opened%1440+EndTime(slot,opened/1440)){
      if(!tx.PositionClose(ticket,(ulong)Desviacion) || !Success())
           Print("Error cierre ",tx.ResultRetcode()," ",tx.ResultRetcodeDescription());
    }
 }
 return busy;
}
double Size(const ENUM_ORDER_TYPE kind,double open,double stop){
 double value,margin;
 if(!OrderCalcProfit(kind,_Symbol,1.0,open,stop,value) || value>=0)return 0;
 if(!OrderCalcMargin(kind,_Symbol,1.0,open,margin) || margin<=0)return 0;
 double equity=AccountInfoDouble(ACCOUNT_EQUITY);
 double allowed=MathMin(equity*MargenMaxPorcentaje/100.0,AccountInfoDouble(ACCOUNT_MARGIN_FREE)*0.90);
 double raw=MathMin(equity*RiesgoPorcentaje/100.0/(-value+ReservaLote),allowed/margin);
 double step=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_STEP);
 if(step<=0)return 0;
 double vol=NormalizeDouble(MathFloor(MathMin(raw,SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MAX))/step+1e-9)*step,8);
 if(vol<SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MIN))return 0;
 return vol;
}
int OnInit(){
 testing=MQLInfoInteger(MQL_TESTER)!=0;
 if(!testing){
    bool demo=AccountInfoInteger(ACCOUNT_TRADE_MODE)==ACCOUNT_TRADE_MODE_DEMO;
    if(Permiso==SOLO_PROBADOR || (Permiso==PERMITIR_DEMO && !demo)){
       Print("Proteccion activa. Ejecutar en Probador de Estrategias.");
       return INIT_FAILED;
    }
 }
 if(!CheckSymbol() || RiesgoPorcentaje<=0 || RiesgoPorcentaje>1.0 ||
    MargenMaxPorcentaje<=0 || MargenMaxPorcentaje>80 || ReservaLote<0 ||
    Identificador==0 || Desviacion<0 || MaxRetraso<0 || MaxRetraso>59)
   return INIT_PARAMETERS_INCORRECT;
 unit=SymbolInfoDouble(_Symbol,SYMBOL_POINT);
 if(unit<=0 || MathAbs(unit-SymbolInfoDouble(_Symbol,SYMBOL_TRADE_TICK_SIZE))>1.e-9)return INIT_FAILED;
 decimals=(int)SymbolInfoInteger(_Symbol,SYMBOL_DIGITS);
 feed.Clear();processed=-1;lastDay=-1;occupied=0;
 tx.SetExpertMagicNumber(Identificador);tx.SetDeviationInPoints((ulong)Desviacion);
 tx.SetAsyncMode(false);
 if(!tx.SetTypeFillingBySymbol(_Symbol))return INIT_FAILED;
 return INIT_SUCCEEDED;
}
void OnTick(){
 static int checked=-1;
 if(checked==(int)(TimeCurrent()/60))return;
 MqlTick tick;
 if(!SymbolInfoTick(_Symbol,tick) || tick.bid<=0 || tick.ask<tick.bid)return;
 int minute=(int)(tick.time/60);
 if(checked==minute)return;
 int day=minute/1440, t=minute%1440;
 bool busy=Manage(minute);
 int slot=Slot(t);
 if(busy || slot<0 || (slot==1 && !GoodFriday(day))){checked=minute;return;}
 if(lastDay!=day && !Rebuild(day,tick.time))return;
 if((occupied & (1<<slot))!=0 || tick.time%60>MaxRetraso){checked=minute;return;}
 if(!Sync(minute))return;
 checked=minute;
 if(feed.m1.a.t!=minute-1 || feed.d1.count<3)return;
 Signal s;
 int bid=AsPoints(tick.bid),ask=AsPoints(tick.ask);
 if(!Decide(feed,minute,bid,ask-bid,occupied,s))return;
 int mind=MaxI(1,(int)SymbolInfoInteger(_Symbol,SYMBOL_TRADE_STOPS_LEVEL));
 int trigger=s.dir==1 ? bid:ask;
 if(s.dir*(trigger-s.stop)<mind || s.dir*(s.goal-trigger)<mind)return;
 double price=s.dir==1 ? tick.ask : tick.bid;
 double sl=AsPrice(s.stop),tp=AsPrice(s.goal);
 ENUM_ORDER_TYPE kind=(s.dir==1 ? ORDER_TYPE_BUY : ORDER_TYPE_SELL);
 double vol=Size(kind,price,sl);
 if(vol<=0){if(Detalles)Print("Sin volumen admisible ",price," SL ",sl);return;}
 if(!testing && (!TerminalInfoInteger(TERMINAL_TRADE_ALLOWED) || !AccountInfoInteger(ACCOUNT_TRADE_EXPERT) || !MQLInfoInteger(MQL_TRADE_ALLOWED)))return;
 string tag=StringFormat("WS%d-%d",slot,s.model);
 if(Detalles)PrintFormat("%s %s %.2f %.2f SL %.2f TP %.2f",tag,_Symbol,vol,price,sl,tp);
 if(tx.PositionOpen(_Symbol,kind,vol,price,sl,tp,tag) && Success())occupied|=1<<slot;
 else Print("Error entrada ",tx.ResultRetcode()," ",tx.ResultRetcodeDescription());
}
