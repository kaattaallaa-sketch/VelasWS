struct Idea {
 int origin=-1,side=0,goal=0,edge=0,activated=-1,last=-1,phase=0;
 bool pending=false;
 void start(int id,int d,int g,int e,int t){origin=id;side=d;goal=g;edge=e;activated=t;last=t;phase=1;pending=false;}
 void step(int t,int l,int h,int close,int trigger){
  if(t<=last||phase==4||phase==6||phase==5||!side)return;
  last=t;
  bool done=goal && (side>0?h>=goal:l<=goal);
  bool invalid=side>0?close<edge:close>edge;
  if(done||invalid){phase=done&&invalid?5:(done?4:6);return;}
  if(trigger==-side){pending=true;phase=2;}
  else if(trigger==side){phase=pending?3:1;pending=false;}
  else if(pending)phase=0;
 }
};