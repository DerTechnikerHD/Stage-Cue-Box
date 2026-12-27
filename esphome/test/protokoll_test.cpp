#include "../cuebox.h"
#include <cstdlib>
#include <cstring>
#include <cassert>
#define CK(x) do{ if(!(x)){printf("FEHLER Zeile %d: %s\n",__LINE__,#x);exit(1);} }while(0)
using namespace cuebox;
struct Sim{Box o{true},u{false};uint32_t t;int loss=0,bitf=0;bool cut=false,echo=true;int coll=0;
 Sim(uint32_t s):t(s){}
 void put(const std::string&s,Box&to,Box&self){ if(cut)return; if(rand()%100<loss)return;
  for(char c:s){ if(rand()%1000<bitf)c^=1<<(rand()%8); to.zeichen(c,t); if(echo)self.zeichen(c,t);} }
 void run(uint32_t ms){for(uint32_t e=0;e<ms;e+=10,t+=10){auto a=o.senden(t);if(a.size())put(a,u,o);auto b=u.senden(t);if(b.size())put(b,o,u);}}};
int main(){
 { Sim s(0); s.run(300); CK(s.o.verbunden(s.t)&&s.u.verbunden(s.t)); CK(!s.o.gegen_bereit(s.t)&&!s.o.bereit());
  s.o.bereit_umschalten(); s.run(200); CK(s.u.gegen_bereit(s.t)); CK(!s.o.gegen_bereit(s.t)); CK(s.o.bereit());
  s.u.bereit_umschalten(); s.run(200); CK(s.o.gegen_bereit(s.t)); s.o.bereit_umschalten(); s.run(200); CK(!s.u.gegen_bereit(s.t)&&s.o.gegen_bereit(s.t));
  s.u.rufen(); s.run(200); CK(s.o.ruf_aktiv(s.t)&&!s.u.ruf_aktiv(s.t)); s.run(4000); CK(!s.o.ruf_aktiv(s.t));
  s.o.melden(6); s.run(200); CK(!strcmp(s.u.gegen_meldung(s.t),"Alles klar")&&s.u.meldung_neu(s.t));
  s.u.melden(5); s.run(200); CK(!strcmp(s.o.gegen_meldung(s.t),"Problem")); s.o.melden(6); s.run(200); CK(!*s.u.gegen_meldung(s.t)); s.o.melden(9); CK(s.o.meldung()==0);
  // Ausfall: Lampen dunkel, Rueckkehr ohne Fehlruf
  s.cut=true; s.o.rufen(); s.run(1300); CK(!s.o.gegen_bereit(s.t)&&!s.o.verbunden(s.t)&&!s.u.verbunden(s.t)); s.cut=false; s.run(300); CK(s.o.gegen_bereit(s.t)&&!s.u.ruf_aktiv(s.t)); }
 { Sim s(0xFFFFFF00u); s.run(5000); CK(s.o.verbunden(s.t)&&s.u.verbunden(s.t)); } // millis-Ueberlauf
 { srand(1); Sim s(0); s.loss=20; s.bitf=10; long bad=0; bool w=false; for(int i=0;i<20000;i++){ if(rand()%2){s.o.bereit_umschalten();w=!w;} s.run(900); if(s.u.gegen_bereit(s.t)!=w)bad++; if(s.o.gegen_bereit(s.t))bad+=100000;} printf("gestoert: %ld von 20000 falsch/veraltet\n",bad); CK(bad<200);}
 puts("OK");}
