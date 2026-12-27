import base64,sys; sys.path.insert(0,'/tmp/w'); import cad41 as cad
from cad41 import *
def b64(p): return "data:image/png;base64,"+base64.b64encode(open(p,'rb').read()).decode()
def dimh(x1,x2,y,t,ya,yb): return f'<path d="M{x1},{ya}V{y+2*(1 if y>ya else -1)}M{x2},{yb}V{y+2*(1 if y>yb else -1)}" class="h"/><path d="M{x1},{y}H{x2}" class="d"/><text x="{(x1+x2)/2}" y="{y-1.2}" class="t">{t}</text>'
def dimv(y1,y2,x,t,xa,xb): return f'<path d="M{xa},{y1}H{x+2*(1 if x>xa else -1)}M{xb},{y2}H{x+2*(1 if x>xb else -1)}" class="h"/><path d="M{x},{y1}V{y2}" class="d"/><text transform="translate({x-1.2},{(y1+y2)/2})rotate(-90)" class="t">{t}</text>'
n=lambda v:(f"{v:.1f}").replace(".",",")
yo=YO+W;yu=-(YU-W);x0=-B/2;x1=B/2
f=f'<rect x="{x0}" y="{-yo}" width="{B}" height="{H}" rx="{R}" class="o"/><rect x="{-(BILD_B+1.4)/2}" y="{-(BILD_H+1.4)/2}" width="{BILD_B+1.4}" height="{BILD_H+1.4}" rx="1" class="o g"/><rect x="{-PCB_B/2}" y="{-PCB_YM-PCB_H/2}" width="{PCB_B}" height="{PCB_H}" class="v"/>'
for x,y in LOCH: f+=f'<circle cx="{-x}" cy="{-y}" r="1.3" class="v"/>'
for x,y in KS: f+=f'<circle cx="{-x}" cy="{-y}" r="1.7" class="v"/>'
f+=dimh(x0,x1,-yo-8,n(B),-yo,-yo)+dimv(-yo,yu,x0-7,n(H),x0,x0)+dimh(-(BILD_B+1.4)/2,(BILD_B+1.4)/2,8,n(BILD_B+1.4)+" Fenster",0,0)+dimv(-(BILD_H+1.4)/2,(BILD_H+1.4)/2,20,n(BILD_H+1.4),20,20)+dimh(-LX/2,LX/2,yu+8,n(LX)+" Schrauben",yu-5,yu-5)
fb=(BILD_B+1.4)/2; fh=(BILD_H+1.4)/2
f+=dimh(-B/2,-BILD_B/2,-12,n(B/2-BILD_B/2),-12,-12)+dimh(BILD_B/2,B/2,-12,n(B/2-BILD_B/2),-12,-12)+dimv(-yo,-BILD_H/2,-25,n(yo-BILD_H/2),-25,-25)+dimv(BILD_H/2,yu,-25,n(yu-BILD_H/2),-25,-25)
f=f'<svg viewBox="{x0-14} {-yo-14} {B+20} {H+26}" width="146mm">{f}</svg>'
# Seitenansicht: Y nach rechts, Z nach oben
P=lambda q:" ".join(f"{u:.2f},{-v:.2f}" for u,v in q)
yt=YO+W
kopf=[(yb+1,0),(yt-1,0),(yt,1),(yt,TK-FA),(yt-FA,TK),(yb+FA,TK),(yb,TK-FA),(yb,1)]
s=f'<polygon points="{P(profil())}" class="o g"/><polygon points="{P([welt(*q) for q in kopf])}" class="o" style="fill:#fff"/><path d="M{P([welt(yb,ZT)])}L{P([welt(yt,ZT)])}" class="o"/>'
hm=max(welt(*q)[1] for q in kopf)
s+=dimh(0,SR,14,n(SR)+" Tiefe",0,0)+dimv(-hm,0,-8,n(hm),welt(yt,0)[0],5)+dimv(-HR,0,SR+9,n(HR),SR,SR)
u,v=welt(yt+4,0),welt(yt+4,TK);m=((u[0]+v[0])/2,(u[1]+v[1])/2)
s+=f'<path d="M{P([u])}L{P([v])}" class="d"/><text x="{m[0]+3}" y="{-m[1]-2.5}" class="t">{n(TK)}</text><text x="60" y="-14" class="t">65° Neigung</text>'
s=f'<svg viewBox="-16 {-hm-12} {SR+32} {hm+30}" width="104mm">{s}</svg>'
h=f'<rect x="{-SB/2}" y="{-HR}" width="{SB}" height="{HR}" rx="2" class="o"/>'
for x in (-DX,DX):
  h+=f'<circle cx="{x}" cy="{-DZ}" r="12.1" class="o g"/>'+''.join(f'<circle cx="{x+q*9.5}" cy="{-DZ+w*12}" r="1.65" class="o g"/>' for q in(-1,1) for w in(-1,1))
h+=f'<text x="{-DX}" y="-18.5" class="t">USB-C</text><text x="{DX}" y="-18.5" class="t">XLR</text>'+dimh(-SB/2,SB/2,9,n(SB),0,0)+dimh(-DX,DX,-HR-7,n(2*DX),-DZ,-DZ)+dimv(-DZ,0,SB/2+7,n(DZ),DX,SB/2)+'<text x="0" y="-2" class="t">2 × Ø 24,2, Schrauben 19 × 24</text>'
h=f'<svg viewBox="{-SB/2-8} {-HR-13} {SB+24} {HR+26}" width="118mm">{h}</svg>'
# Schaltplan
def box(x,y,w,h,t,sub=""): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#fff" stroke="#111" stroke-width="1.6"/><text x="{x+w/2}" y="{y+18}" class="b m">{t}</text><text x="{x+w/2}" y="{y+33}" class="m s">{sub}</text>'
def pin(x,y,t,a): return f'<circle cx="{x}" cy="{y}" r="3"/><text x="{x+(7 if a=="l" else -7)}" y="{y+4}" class="s" style="text-anchor:{"start" if a=="l" else "end"}">{t}</text>'
def ln(p,c): return f'<polyline points="{p}" fill="none" stroke="{c}" stroke-width="2.2"/>'
def side(m,name,xsex):
  X=lambda x:(1060-x) if m else x
  bx=lambda x,w:(X(x)-w) if m else x
  g=f'<rect x="{bx(10,430)}" y="26" width="430" height="282" rx="12" class="bx"/><text x="{X(28)}" y="50" class="hh" style="text-anchor:{"end" if m else "start"}">{name}</text>'
  g+=box(bx(25,150),75,150,215,"CrowPanel 5″","DIS07050H V3.0")+box(bx(255,95),75,95,175,"RS485","Modul 3,3 V")
  o,i=("l","r") if m else ("r","l")
  for y,t,u,c in((140,"IO43 (UART0)","TXD","#26b"),(170,"IO38 (GPIO_D)","RXD","#1a8a4a"),(200,"3V3 (GPIO_D)","VCC","#c33"),(230,"GND (GPIO_D)","GND","#111")):
    g+=ln(f"{X(175)},{y} {X(255)},{y}",c)+pin(X(175),y,t,o)+pin(X(255),y,u,i)
  for y,t,k,c in((140,"A",2,"#c70"),(170,"B",3,"#80c"),(230,"GND",1,"#111")):
    g+=ln(f"{X(350)},{y} {X(440)},{y}",c)+pin(X(350),y,t,o)
  g+=f'<text x="{X(100)}" y="275" class="m s">+5 V an Diode D3</text>'
  g+=f'<text x="{X(398)}" y="98" class="m s">XLR-Einbau</text><text x="{X(398)}" y="113" class="m s">{xsex}</text>'
  for y,k in((140,2),(170,3),(230,1)): g+=f'<circle cx="{X(440)}" cy="{y}" r="9" fill="#fff" stroke="#111" stroke-width="2"/><text x="{X(440)}" y="{y+4.5}" class="b m">{k}</text>'
  return g
c=side(0,"Box oben (Technik)","weiblich")+side(1,"Box unten (Bühne)","männlich")
for y,t,q in((140,"A","#c70"),(170,"B","#80c"),(230,"Masse","#111")): c+=f'<path d="M449,{y}H611" stroke="{q}" stroke-width="2.6"/><text x="530" y="{y-6}" class="m s">{t}</text>'
c+='<text x="530" y="60" class="b m">XLR-Leitung 1</text><text x="530" y="77" class="m s">direkt durchverbunden</text>'
X=lambda q:q-68.2
Y=lambda q:-(q+60.68)
l=f'<rect x="-68.6" y="{-PCB_YM-PCB_H/2}" width="137.2" height="79.9" rx="2" fill="#c8413b" fill-opacity=".13" stroke="#c8413b" stroke-width=".5"/>'
for t,x in (("I2C",25.284),("GPIO_D",49.819),("UART0",74.211)):
  l+=f'<rect x="{X(x)-6}" y="-37.5" width="12" height="10.6" fill="#f4ecd8" stroke="#888" stroke-width=".3"/><text x="{X(x)}" y="-31.5" class="t">{t}</text>'
  for k in range(4): l+=f'<rect x="{X(x)-3.5+2*k}" y="-26.9" width="1" height="3.4" fill="#999"/>'
l+='<rect x="-45.5" y="-37.1" width="0" height="0"/><text x="35" y="-22" class="t">Speicherkarte</text><rect x="24.5" y="-37" width="21" height="11.9" fill="#222"/><rect x="61" y="-1.9" width="7.3" height="8.9" fill="#bbb" stroke="#555" stroke-width=".3"/><text x="64.6" y="10.4" class="t">USB</text>'
dx,dy=X(115.74),Y(-64.5812)
l+=f'<rect x="{dx-2.2}" y="{dy-1.8}" width="4.4" height="3.6" fill="#333"/><rect x="{dx+1.4}" y="{dy-1.6}" width="2.2" height="3.2" fill="#c33"/><rect x="{dx-3.6}" y="{dy-1.6}" width="2.2" height="3.2" fill="#999"/><text x="{dx}" y="{dy-4}" class="t">D3</text>'
def lab(x,y,tx,ty,t,c,an="middle"): return f'<path d="M{x},{y}L{tx},{ty}" stroke="{c}" stroke-width=".7" fill="none"/><circle cx="{x}" cy="{y}" r="1" fill="{c}"/><text x="{tx}" y="{ty+4}" style="font:700 3.4px Liberation Sans;text-anchor:{an};fill:{c}">{t}</text>'
g0=X(49.819);u0=X(74.211)
l+=lab(g0-3,-24,g0-15,-10,"IO38 → RXD","#1a8a4a")+lab(g0+1,-24,g0-9,-1,"3V3 → VCC","#c33")+lab(g0+3,-24,g0+6,6,"GND → GND","#111")+lab(u0-1,-24,u0+1,-12,"IO43 → TXD","#26b")+lab(u0+3,-24,u0+16,-6,"GND (Netzteil)","#111")+lab(dx+2.5,dy,dx-6,20,"+5 V (Netzteil)","#c33")
l+='<text x="-66" y="38" class="t" style="text-anchor:start">CrowPanel von hinten, Stecker oben</text>'
l=f'<svg viewBox="-71 -41 142 84" style="width:82%;display:block;margin:auto">{l}</svg>'
c=f'<svg viewBox="0 15 1060 300" width="100%" class="sch">{c}</svg>'
import json; from PIL import Image
EW,EH=Image.open('/tmp/w/xu5.png').size
NM=dict(front=('1','Kopf vorn','#3a4654'),crow=('2','CrowPanel 5″','#c8413b'),deckel=('3','Kopfdeckel','#e8a033'),staender=('4','Ständer','#3f7fc4'),xlr=('5','XLR','#c3c8ce'),usbc=('6','USB-C','#8f979f'),rs=('7','RS485-Modul','#2f9e5b'),boden=('8','Bodenplatte','#7a56b3'))
ex=f'<svg viewBox="0 -70 {EW} {EH+70}" style="height:100mm;display:block;margin:auto"><image href="{b64("/tmp/w/xu5.png")}" width="{EW}" height="{EH}"/>'
for k,x,y in json.load(open('/tmp/w/marks41.json')): ex+=f'<path d="M{x},{y}V{y-48}" stroke="#222" stroke-width="2.5"/><circle cx="{x}" cy="{y}" r="4.5"/><circle cx="{x}" cy="{y-62}" r="21" fill="#fff" stroke="{NM[k][2]}" stroke-width="6"/><text x="{x}" y="{y-53}" style="font:700 26px Liberation Sans;text-anchor:middle">{NM[k][0]}</text>'
ex+='</svg>'
leg=''.join(f'<span style="white-space:nowrap;margin-right:16px"><span style="display:inline-block;width:11px;height:11px;border-radius:3px;background:{c};margin-right:5px"></span><b>{a}</b> {t}</span>' for a,t,c in NM.values())
TITEL=f'''<div style="display:flex;justify-content:space-between;align-items:flex-end;border-bottom:3px solid #4f6d8f;padding-bottom:4px"><div style="font:700 25pt Liberation Sans">Cue-Box Technik ↔ Bühne</div><div style="text-align:right">TG Forchtenberg<br>V4.2, 27.12.2026, Entwurf</div></div>
<div style="font-size:10.5pt;margin:3mm 0 1mm">{leg}</div>{ex}<div style="display:flex;justify-content:space-evenly;margin-top:1mm"><div><img src="{b64("/tmp/w/xu1.png")}" style="height:50mm;margin:auto"><p style="text-align:center">Vorderseite</p></div><div><img src="{b64("/tmp/w/xu3.png")}" style="height:50mm;margin:auto"><p style="text-align:center">Seitenansicht</p></div><div><img src="{b64("/tmp/w/xu2.png")}" style="height:50mm;margin:auto"><p style="text-align:center">Rückseite mit XLR und USB-C</p></div></div><div class="p"></div>'''
H_=f'''<!doctype html><meta charset=utf8><title>Cue-Box V4.2</title><style>
@page{{size:A4 landscape;margin:10mm 13mm}}body{{font:10pt/1.38 "Liberation Sans";color:#111;margin:0}}h1{{font-size:18pt;margin:0 0 2px}}h2{{font-size:12.5pt;margin:10px 0 3px}}p{{margin:3px 0}}
.p{{page-break-before:always}}table{{border-collapse:collapse;width:100%;font-size:9.3pt}}td,th{{border-bottom:1px solid #bbb;padding:2.5px 7px;text-align:left;vertical-align:top}}th{{background:#eef1f4}}
.g{{display:grid;grid-template-columns:1fr 1fr;gap:0 24px}}ol,ul{{margin:3px 0;padding-left:18px}}.warn{{border-left:4px solid #c33;padding:4px 10px;background:#fdf1f0;margin-top:7px}}
.o{{fill:none;stroke:#111;stroke-width:.5}}.g.o{{fill:#eef1f4}}.v{{fill:none;stroke:#777;stroke-width:.3;stroke-dasharray:2 1.2}}.h{{stroke:#777;stroke-width:.15;fill:none}}.d{{stroke:#26b;stroke-width:.25;fill:none;marker-start:url(#a);marker-end:url(#a)}}.t{{font:3.3px "Liberation Sans";text-anchor:middle;fill:#124}}
.sch text{{font:12.5px "Liberation Sans"}}.sch .s{{font-size:11.5px;fill:#333}}.sch .b{{font-weight:700}}.sch .m{{text-anchor:middle}}.sch .hh{{font:700 15px "Liberation Sans"}}.bx{{fill:#f3f5f7;stroke:#889}}img{{display:block}}</style>
<svg width="0" height="0" style="position:absolute"><marker id="a" markerWidth="7" markerHeight="5" refX="6.5" refY="2.5" orient="auto-start-reverse"><path d="M0,0L7,2.5L0,5z" fill="#26b"/></marker></svg>
{TITEL}<h1>Bedienung und Bildschirme</h1><p>Entwurf: neue Software gegen das Flackern, kompiliert und am PC simuliert, am Display noch zu bestätigen.</p>
<div class="g" style="margin-top:6px"><div><img src="{b64('/tmp/w/xu1.png')}" style="height:74mm;margin:auto"></div><div><ul>
<li><b>Linkes Feld:</b> Stand der Gegenstelle. Grün = bereit, dunkelrot = nicht bereit, grau = keine Leitung.</li><li><b>Rechtes Feld:</b> eigener Taster. Antippen schaltet bereit an und aus.</li>
<li><b>Meldungen:</b> sechs feste Texte je Box, die Gegenstelle zeigt sie groß an. Nochmal antippen nimmt sie zurück.</li><li><b>RUF:</b> Bei der Gegenstelle blinkt 4 Sekunden lang ein roter Rahmen.</li><li>Reißt die Leitung ab, zeigt jede Box das nach einer Sekunde.</li></ul></div></div>
<div class="g" style="grid-template-columns:1fr 1fr 1fr;gap:0 12px"><div><img src="{b64('/tmp/w/s_oben.png')}" style="width:100%"><p>Box oben (Simulation)</p></div><div><img src="{b64('/tmp/w/s_unten.png')}" style="width:100%"><p>Box unten (Simulation)</p></div><div><img src="{b64('/tmp/w/s_ruf.png')}" style="width:100%"><p>Box unten, wenn oben RUF gedrückt wird</p></div></div>
<div class="p"></div><h1>Schaltplan und Lötplan</h1><div style="width:84%;margin:auto">{c}</div><div class="g"><div><h2>Teile</h2><table><tr><th>Teil</th><th>Menge</th></tr><tr><td>Elecrow CrowPanel 5″ (DIS07050H, V3.0)</td><td>2</td></tr><tr><td>TTL-RS485-Modul, 3,3 V, automatische Sende-Umschaltung</td><td>2</td></tr><tr><td>USB-C-Netzteil 5 V, 2 A</td><td>2</td></tr><tr><td>USB-C-Durchführung in D-Norm, Buchse auf Buchse</td><td>2</td></tr><tr><td>USB-C-Stecker mit 2 offenen Adern und 5,1-kΩ-Widerständen</td><td>2</td></tr><tr><td>XLR-Einbaubuchse weiblich, D-Norm</td><td>1</td></tr><tr><td>XLR-Einbaustecker männlich, D-Norm</td><td>1</td></tr><tr><td>Litze 0,14 mm² für Signale, 0,5 mm² für 5 V</td><td>etwas</td></tr><tr><td>M3 × 12 Zylinderkopf für den Kopf</td><td>8</td></tr><tr><td>M3 × 10 Senkkopf: Bodenplatte 8, Ständer 8</td><td>16</td></tr><tr><td>Einpressmutter M3 (Ø 4 mm) im Ständer</td><td>8</td></tr><tr><td>M3 × 10 mit Mutter für XLR und USB-C</td><td>8</td></tr><tr><td>Gummifüße 10 mm</td><td>8</td></tr></table></div><div>{l}
<ul style="font-size:8.6pt;margin:4px 0"><li>Die Drähte auf die Beinchen der Stecker löten. IO44 bleibt frei, dort hängt der USB-Chip.</li><li>+5 V an die Seite von D3, die zur USB-Buchse zeigt. Vorher durchmessen: Sie ist mit den 5 V der USB-Buchse verbunden.</li><li><b>Nie beide USB-Anschlüsse gleichzeitig.</b> Zum Bespielen erst das Netzteil am Ständer abziehen, dann den Stecker seitlich in den Kopf.</li><li>„Keine Leitung“: TXD und RXD tauschen, dann A und B. Abschluss 120 Ω an beiden Enden.</li></ul><div class="warn"><b>Nie über Pult oder Stagebox führen</b> und keine Phantomspeisung auf dieser Leitung. Das kann die RS485-Module zerstören.</div></div></div>
<div class="p"></div><h1>Maße, beide Boxen gleich</h1><p>Maße in mm. Displaymaße aus der Elecrow-Zeichnung und dem 3D-Modell V3.0. Gestrichelt: Platine und Schrauben.</p>
<div style="display:flex;gap:8mm;align-items:flex-start">{f}{s}</div><div style="margin-top:2mm">{h}</div>
<div class="p"></div><h1>Druck und Zusammenbau</h1><div class="g"><div><img src="{b64('/tmp/w/xu2.png')}" style="height:78mm"></div><div><img src="{b64('/tmp/w/xu4.png')}" style="height:70mm"><p>Kopf von hinten ohne Deckel</p></div></div>
<div class="g"><div><table><tr><th>Datei</th><th>Stück</th><th>Drucklage</th></tr><tr><td>1_kopf_front.stl</td><td>2</td><td>Front nach unten</td></tr><tr><td>2_kopf_deckel.stl</td><td>2</td><td>Rückseite nach unten</td></tr><tr><td>3_staender_v4.1.stl</td><td>2</td><td>Dach nach unten, Öffnung oben</td></tr><tr><td>4_bodenplatte.stl</td><td>2</td><td>flach</td></tr></table><p>PETG oder PLA, 0,2 mm Schicht, 4 Wandlinien.</p><p><b>Standfestigkeit:</b> Leer kippt die Box ab etwa 2,4 N Druck auf das Bereit-Feld (gerechnet). Mit 200 g Unterlegscheiben hinten auf der Bodenplatte sind es etwa 2,8 N.</p></div>
<div><ol><li>Displays zuerst bespielen und testen, danach löten.</li><li>Kopfdeckel von innen mit vier M3 × 10 an den Ständer schrauben.</li><li>XLR und USB-C einbauen, RS485-Modul mit Kabelbindern auf die Bodenplatte.</li><li>Drähte durch die Öffnung führen und anschließen.</li><li>Display in das Vorderteil legen, auf den Deckel setzen und von hinten mit vier M3 × 12 verschrauben. Die Schrauben gehen durch die Platine.</li><li>Bodenplatte anschrauben.</li></ol><p><b>Vor dem Druck prüfen:</b> USB-Stecker zum Bespielen höchstens 12,5 × 8 mm, XLR und USB-C höchstens 35 mm tief.</p></div></div>'''
open('/tmp/w/v42.html','w').write(H_)
