"""Cue-Box V4: Rand auf das Minimum, das Display wird innen angeloetet. Flacher Displaykopf, XLR und USB-C hinten im Staender. Beide Boxen gleich. Masse in mm.
Kopf-Koordinaten: Z=0 Front, +Z nach hinten, +Y oben, +X von vorn gesehen LINKS (USB-Seite). Ursprung = Bildmitte.
Staender-Koordinaten (Welt): X rechts, Y nach hinten, Z oben, Tisch = 0. kopf_welt() setzt den Kopf auf."""
import sys, pathlib, math
import cadquery as cq

# --- CrowPanel 5" (DIS07050H V3.0, Herstellerdaten) ---
PCB_B, PCB_H, PCB_YM = 137.2, 79.9, -2.19
LX, LY, LYM = 130.2, 72.9, -2.19
BILD_B, BILD_H = 108.0, 64.8
GLAS_VOR_PCB, PCB_D, HINTEN = 3.47, 1.6, 10.6   # HINTEN = hoechstes Bauteil hinter der Glasfront
USB_Y, USB_T = -2.57, 6.2
# --- Kopf ---
F, W, G = 2.0, 1.6, 0.4    # Front, Seitenwand, Luft um die Platine
D = 2.0                   # Dicke Deckelflaeche
XI = PCB_B / 2 + G
YU, YO = PCB_YM - PCB_H / 2 - G, PCB_YM + PCB_H / 2 + G
TK, ZT, FA, R = 15.4, 9.2, 3.2, 4.5
KS = [(sx * LX / 2, LYM + sy * LY / 2) for sx in (1, -1) for sy in (1, -1)]   # Schrauben gehen durch die Platine
# --- Staender ---
WINKEL = 65.0
SB, SW, SR = 108.0, 2.8, 86.0     # Breite, Wand, Tiefe bis Rueckseite
HR = 38.0                         # Hoehe Rueckseite
LS = 47.0                         # Anlagelaenge am Kopf
DX, DZ = 21.0, 19.5               # D-Norm-Ausschnitte
SPALT = 6.0
OEF = (0.0, YU - W + 27.0)        # Kabeldurchgang (Kopf-Koordinaten)
BS = [(x, YU - W + y) for x in (36, -36) for y in (13, 40)]
SP = 0.3

HI, YM = YO - YU, (YO + YU) / 2
yb = YU - W
c_, s_ = math.cos(math.radians(WINKEL)), math.sin(math.radians(WINKEL))
Z0 = SPALT - yb * s_ + TK * c_            # Kopf so hoch, dass die untere Kante SPALT ueber dem Tisch liegt
def welt(y, z): return (y * c_ + z * s_, y * s_ - z * c_ + Z0)
Y0 = -welt(yb, 0)[0]                       # untere Vorderkante bei Y=0
def welt(y, z): return (y * c_ + z * s_ + Y0, y * s_ - z * c_ + Z0)
KOPF = cq.Location(cq.Plane(origin=(0, Y0, Z0), xDir=(-1, 0, 0), normal=(0, s_, -c_)))
def kopf_welt(o): return cq.Workplane(obj=o.val().moved(KOPF))

def rr(z, x, y, r, ym=0.0):
    return cq.Workplane("XY", origin=(0, ym, z)).sketch().rect(x, y).vertices().fillet(r).finalize()
def cyl(x, y, z, d, l): return cq.Workplane("XY", origin=(x, y, z)).circle(d / 2).extrude(l)
LOCH = [(sx * LX / 2, LYM + sy * LY / 2) for sx in (1, -1) for sy in (1, -1)]
B, H = 2 * (XI + W), HI + 2 * W

RI = R - W
def usbschlitz():   # zum Bespielen, Stecker bis 12,5 x 8
    return cq.Workplane("YZ", origin=(XI - .5, USB_Y, F + USB_T)).sketch().rect(13, 8.6).vertices().fillet(3).finalize().extrude(W + 2)

def front():
    h = rr(0, B, H, R, YM).extrude(ZT).faces("<Z").edges().chamfer(1.0)
    h = h.cut(rr(F, 2 * XI, HI, RI, YM).extrude(ZT))
    h = h.cut(rr(-1, BILD_B + 1.4, BILD_H + 1.4, 1.5).extrude(F + 2))
    h = h.cut(cq.Workplane("XY").rect(BILD_B + 4.0, BILD_H + 4.0).workplane(offset=1.3).rect(BILD_B + 1.4, BILD_H + 1.4).loft())
    for x, y in LOCH:
        h = h.union(cyl(x, y, F - .01, 7.4, GLAS_VOR_PCB + .11).intersect(rr(0, B, H, R, YM).extrude(ZT))).cut(cyl(x, y, 1.0, 2.6, 10))
    return h.cut(usbschlitz())

def deckel():
    d = rr(ZT, B, H, R, YM).extrude(TK - ZT).faces(">Z").edges().chamfer(FA)
    aussen = d
    d = d.cut(rr(ZT - 1, 2 * XI, HI, RI, YM).extrude(TK - D - ZT + 1).faces(">Z").edges().chamfer(FA - .9))
    for x, y in KS:                                    # Saeule klemmt die Platine, Zylinderkopf M3 x 12 versenkt
        d = d.union(cyl(x, y, F + .1 + GLAS_VOR_PCB + PCB_D + .1, 6.6, 9).intersect(aussen.union(rr(F, 2 * XI - .3, HI - .3, RI - .15, YM).extrude(ZT - F + .1))))
        d = d.cut(cyl(x, y, 0, 3.3, 30)).cut(cyl(x, y, TK - 2.1, 6.2, 5))
    d = d.cut(rr(TK - D - 2, 44, 17, 4, 0).extrude(D + 4).translate((*OEF, 0)))
    for x, y in BS:                                    # Senkkopf innen, Schraube in den Staender
        d = d.cut(cyl(x, y, ZT, 3.4, 20)).cut(cq.Workplane("XY", origin=(x, y, TK - D - .01)).circle(3.1).workplane(offset=1.6).circle(1.7).loft())
    for x0, x1, y0, y1 in TASCHEN:                     # Luft fuer die hohen Stecker am Platinenrand
        d = d.cut(cq.Workplane("XY").box(x1 - x0, y1 - y0, F + .1 + HINTEN + .15 - ZT, centered=False).translate((x0, y0, ZT)))
    for i in range(-5, 6):
        d = d.cut(cq.Workplane("XY").box(3, 18, D + 6).edges("|Z").fillet(1.45).translate((i * 8, 20, TK)))
    return d.cut(usbschlitz())
TASCHEN = [(-52.9, -43.0, YU, -32.8), (XI - 10, XI, -27.2, -17.8), (-50, 48, 30, YO)]

def profil(e=0.0):
    """Seitenprofil des Staenders in (Y, Z); e = Wandversatz nach innen."""
    a = welt(yb - (SPALT - 4) / s_, TK); b = welt(yb + LS, TK)
    m = (HR - b[1]) / (SR - b[0] - 9); k = s_ / c_                 # Dachneigung, Neigung der Kopfwand
    y = b[0] + 9 * -m / (k - m)                                    # Wand laeuft gerade bis ins Dach, keine Lippe, kein Absatz
    return [(a[0] - a[1] / k, 0), (y, b[1] + (y - b[0]) * k), (SR, HR), (SR, 0)]

def staender():
    p = profil()
    k = cq.Workplane("YZ").polyline(p).close().extrude(SB / 2, both=True)
    k = k.edges("|Z").edges(">Y").fillet(6) if False else k
    a, t, r = p[0], p[1], p[2]
    # Innenraum: Kopfseite und Dach um SW nach innen
    n = SW / s_
    def fl(z): return a[0] + (z - a[1]) * c_ / s_ + n          # Innenseite der schraegen Wand
    m = (r[1] - t[1]) / (r[0] - t[0]); dz = SW * math.hypot(1, m)
    k_ = s_ / c_; yi = (t[1] - dz - m * t[0] + k_ * fl(0)) / (k_ - m)      # innere Ecke Wand/Dach
    q = [(fl(-1), -1), (yi, t[1] - dz + m * (yi - t[0])), (SR - SW, r[1] - dz - m * SW), (SR - SW, -1)]
    k = k.cut(cq.Workplane("YZ").polyline(q).close().extrude(SB / 2 - SW, both=True))
    aussen = cq.Workplane("YZ").polyline(p).close().extrude(SB / 2, both=True)
    for x in (-1, 1):                                          # Saeulen fuer die Bodenplatte
        for y in (fl(3) + 4.6, SR - SW - 3.6):
            k = k.union(cyl(x * (SB / 2 - SW - 3.6), y, 3.2, 8, 60).intersect(aussen)).cut(cyl(x * (SB / 2 - SW - 3.6), y, 0, 2.6, 15))
    # Dome fuer die Kopfschrauben und Kabeldurchgang, in Kopf-Koordinaten gebaut
    for x, y in BS:
        k = k.union(kopf_welt(cyl(x, y, TK + .01, 8.5, 8.0)).intersect(aussen)).cut(kopf_welt(cyl(x, y, TK - 1, 4.0, 7.5)))
    k = k.cut(kopf_welt(rr(TK - 1, 44, 17, 4).extrude(SW + 3).translate((*OEF, 0))))
    for x in (-DX, DX):
        w = cq.Workplane("XZ", origin=(x, SR + 1, DZ))
        k = k.cut(w.circle(12.1).extrude(SW + 2)).cut(w.rect(19, 24, forConstruction=True).vertices().circle(1.65).extrude(SW + 2))
    k = k.edges("|Z").edges("<X or >X").edges(">Y").chamfer(2.5)
    return k, fl

def boden():
    _, fl = ST
    y0, y1, b = fl(3) + SP, SR - SW - SP, SB - 2 * SW - 2 * SP
    d = cq.Workplane("XY").box(b, y1 - y0, 3, centered=(True, False, False)).translate((0, y0, 0))
    for x in (-1, 1):
        for y in (fl(3) + 4.6, SR - SW - 3.6):
            d = d.cut(cyl(x * (SB / 2 - SW - 3.6), y, -1, 3.4, 6)).cut(cq.Workplane("XY", origin=(x * (SB / 2 - SW - 3.6), y, -.01)).circle(3.2).workplane(offset=1.8).circle(1.7).loft())
        for y in (y0 + 14, y1 - 7):                            # Gummifuesse 10 mm
            d = d.cut(cyl(x * (b / 2 - 18), y, -1, 10.4, 1.8))
    ym = y0 + 16
    for y in (-4, 4): d = d.union(cq.Workplane("XY").box(40, 2, 2, centered=(True, True, False)).translate((0, ym + y, 3)))
    for x in (-13, 13):
        for y in (-10.5, 10.5): d = d.cut(cq.Workplane("XY").box(4, 2, 9).translate((x, ym + y, 2)))
    return d, ym

STEP = "/tmp/dl/a/3D_File_CrowPanel_5.0-ESP32_HMI-3.0.stp"      # von elecrow.com, ohne Elecrow-Gehaeuse und Speicherkarte
def _step():
    L = []
    for o in cq.importers.importStep(STEP).solids().vals():
        b = o.BoundingBox()
        if b.ymin < -43 or b.xlen > 139 or b.zmin < -11.5 or b.xlen > 120 and b.zlen > 5: continue
        L.append(o.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 180).translate(cq.Vector(0, 0, F + .1)))
    return L
def crowpanel(): return cq.Workplane(obj=cq.Compound.makeCompound(_step()))
def glas(): return cq.Workplane("XY").box(120.7, 76.8, GLAS_VOR_PCB - .2, centered=(True, True, False)).translate((0, -2.69, F + .1))
def dbuchse(x, tief):
    w = cq.Workplane("XZ", origin=(x, SR, DZ))
    return w.circle(11.8).extrude(tief).union(w.rect(26, 31).extrude(-2))
def xlr(): 
    o = dbuchse(-DX, 32); return o.cut(cq.Workplane("XZ", origin=(-DX, SR + 3, DZ)).circle(9.6).extrude(9))
def usbc():
    o = dbuchse(DX, 26); return o.cut(cq.Workplane("XZ", origin=(DX, SR + 3, DZ)).slot2D(9.4, 3.6).extrude(8))
def rs485():
    y = BODEN[1]
    return cq.Workplane("XY").box(44, 14, 1.6, centered=(True, True, False)).translate((0, y, 5.1)).union(cq.Workplane("XY").box(8, 10, 9, centered=(True, True, False)).translate((-17, y, 6.7)))

ST = staender(); BODEN = boden()
def teile():
    return dict(front=kopf_welt(front()), glas=kopf_welt(glas()), crow=kopf_welt(crowpanel()), deckel=kopf_welt(deckel()), staender=ST[0], xlr=xlr(), usbc=usbc(), rs=rs485(), boden=BODEN[0])

if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "."); out.mkdir(exist_ok=True)
    ex = lambda o, n: cq.exporters.export(o, str(out / n), tolerance=.03, angularTolerance=.15)
    ex(front(), "1_kopf_front.stl"); ex(deckel().rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, TK)), "2_kopf_deckel.stl")
    p = profil(); w = math.degrees(math.atan2(p[1][1] - p[2][1], p[2][0] - p[1][0]))
    ex(ST[0].rotate((0, 0, 0), (1, 0, 0), 180 + w), "3_staender.stl"); ex(BODEN[0], "4_bodenplatte.stl")
    T = teile(); a = cq.Assembly(name="Cue-Box V4")
    for (n, o), c in zip(T.items(), ("gray25", "black", "firebrick", "orange", "steelblue", "lightgray", "gray", "green", "purple", "gray50")): a.add(o, name=n, color=cq.Color(c))
    a.export(str(out / "cue-box_v4.1.step"))
    N = list(T)
    for i in N:
        b = T[i].val().BoundingBox(); print(i, len(T[i].solids().vals()), T[i].val().isValid(), [round(v, 1) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)], round(T[i].val().Volume() / 1000, 1), "cm3")
    for i in range(len(N)):
        for j in range(i):
            v = T[N[i]].intersect(T[N[j]]); vol = sum(o.Volume() for o in v.solids().vals())
            if vol > .5: q = v.val().BoundingBox(); [print("   ", [round(z, 1) for z in (g.xmin, g.xmax, g.ymin, g.ymax, g.zmin, g.zmax)]) for g in [o.BoundingBox() for o in v.solids().vals()]]; print("KOLLISION", N[i], N[j], round(vol, 1), [round(z, 1) for z in (q.xmin, q.xmax, q.ymin, q.ymax, q.zmin, q.zmax)])
    # Kippen: Masse in g (PETG 1,27), CrowPanel ~110 g angenommen, Buchsen je 30 g
    M = [(T[n], T[n].val().Volume() / 1000 * 1.27) for n in ("front", "deckel", "staender", "boden")] + [(T["crow"], 110), (T["xlr"], 30), (T["usbc"], 30)]
    for bal in (0, 200):
        m = sum(g for _, g in M) + bal; y = (sum(o.val().Center().y * g for o, g in M) + bal * 68) / m
        for n, (ky, kz) in (("Bildmitte", welt(0, 0)), ("Bereit-Feld", welt(19, 0))):   # Druck senkrecht auf die Front
            hebel = s_ * kz - (-c_) * (ky - (SR - 10)) * 1.0
            print("Ballast", bal, "Masse", round(m), "Schwerpunkt Y", round(y, 1), n, "kippt hinten ab", round(m / 1000 * 9.81 * (SR - 10 - y) / max(hebel, .1), 1), "N")
    print("Profil", [(round(a, 1), round(b, 1)) for a, b in p], "Dachneigung", round(w, 1), "Kopf", B, H, TK)
