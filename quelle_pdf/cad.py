"""Cue-Box-Gehaeuse fuer Elecrow CrowPanel 5 Zoll (DIS07050H, V3.0). Beide Boxen sind gleich.
X = Breite, Y = Hoehe, Z=0 = Frontflaeche, +Z zeigt nach hinten. Damit liegt +X von vorn gesehen
LINKS (USB-Seite), -X rechts (XLR-Seite). Masse in mm.
Ursprung = Mitte der sichtbaren Bildflaeche. Displaymasse aus Elecrow-Zeichnung und STEP V3.0."""
import sys, pathlib
import cadquery as cq

# --- CrowPanel (Hersteller) ---
PCB_B, PCB_H, PCB_YM = 137.2, 79.9, -2.19     # Platine und ihre Mitte gegen die Bildmitte
LX, LY, LYM = 130.2, 72.9, -2.19              # Lochabstand, Loecher 3,2
BILD_B, BILD_H = 108.0, 64.8
GLAS_VOR_PCB = 3.47                           # Glasfront bis Platinenvorderseite
PCB_D = 1.6
USB_Y, USB_T = -2.57, 6.2                     # Mitte USB-C, Tiefe hinter Glasfront
# --- Gehaeuse ---
F, W, R = 3.0, 3.0, 8.0                       # Front, Wand, Eckradius
XI = 70.2                                     # halbe Innenbreite
YU, YO = -43.6, 53.0                          # innen unten / oben (oben Platz fuer Grove-Stecker)
PL = 4.0                                      # Rueckwand
TI = 38.5                                     # Innentiefe hinter der Front bis Rueckwand
T = F + TI + PL
SP = 0.3
XLR_Y, XLR_Z = 0.0, F + 24.5                  # XLR rechts
TABX, TABZ = 48.0, T - PL - 6.0
YM = (YU + YO) / 2; HI = YO - YU

def rr(z, x, y, r, ym=0.0):
    return cq.Workplane("XY", origin=(0, ym, z)).sketch().rect(x, y).vertices().fillet(r).finalize()

def cyl(x, y, z, d, l):
    return cq.Workplane("XY", origin=(x, y, z)).circle(d / 2).extrude(l)

LOCH = [(sx * LX / 2, LYM + sy * LY / 2) for sx in (1, -1) for sy in (1, -1)]

def schale():
    h = rr(0, 2 * (XI + W), HI + 2 * W, R, YM).extrude(T).faces("<Z").edges().chamfer(1.8)
    h = h.cut(rr(F, 2 * XI, HI, R - W, YM).extrude(T))
    # Fenster mit Fase nach aussen
    h = h.cut(rr(-1, BILD_B + 1.4, BILD_H + 1.4, 1.5).extrude(F + 2))
    h = h.cut(cq.Workplane("XY").rect(BILD_B + 5.4, BILD_H + 5.4).workplane(offset=2.0).rect(BILD_B + 1.4, BILD_H + 1.4).loft())
    for x, y in LOCH:
        h = h.union(cyl(x, y, F - .01, 7.6, GLAS_VOR_PCB + .11))
        h = h.cut(cyl(x, y, 1.6, 2.6, 10))          # M3 selbstschneidend
    # USB-C links (Vorderansicht), XLR rechts, D-Norm 24 mm, Schrauben 19 x 24
    h = h.cut(cq.Workplane("YZ", origin=(XI - 1, USB_Y, F + USB_T)).sketch().rect(15, 10).vertices().fillet(3).finalize().extrude(W + 2))
    h = h.cut(cq.Workplane("YZ", origin=(-XI - W - 1, XLR_Y, XLR_Z)).circle(12.1).extrude(W + 2))
    h = h.cut(cq.Workplane("YZ", origin=(-XI - W - 1, XLR_Y, XLR_Z)).rect(24, 19, forConstruction=True).vertices().circle(1.65).extrude(W + 2))
    for s, y in ((1, YO), (-1, YU)):
        for x in (TABX, -TABX):
            h = h.cut(cq.Workplane("XZ", origin=(x, y + s * (W + 1), TABZ)).circle(1.7).extrude(s * (W + 2)))
            h = h.cut(cq.Workplane("XZ", origin=(x, y + s * (W + 1), TABZ)).circle(3.2).extrude(s * 2.6))
        for i in range(-3, 4):                       # Lueftung
            h = h.cut(cq.Workplane("XY").box(3, W + 2, 14).edges("|Y").fillet(1.4).translate((i * 9, y + s * W / 2, F + 21)))
    return h

def rueckwand():
    bi, hi = 2 * (XI - SP), HI - 2 * SP
    p = rr(T - PL, bi, hi, R - W - SP, YM).extrude(PL)
    for s, y in ((1, YO - SP), (-1, YU + SP)):
        for x in (TABX, -TABX):
            b = cq.Workplane("XY").box(13, 9, 11, centered=(True, True, False)).edges("|Z").fillet(1.2).translate((x, y - s * 4.5, T - PL - 11))
            p = p.union(b).cut(cq.Workplane("XZ", origin=(x, y + s * .01, TABZ)).circle(2.0).extrude(s * 7.5))  # Einpressmutter M3
    # Schluesselloecher zum Aufhaengen
    for x in (-40, 40):
        p = p.cut(cyl(x, 26, T - PL - 1, 9, PL + 2))
        p = p.cut(cq.Workplane("XY").box(4.6, 9, PL + 2).translate((x, 30.5, T - PL / 2))).cut(cyl(x, 35, T - PL - 1, 4.6, PL + 2))
    # Schrauben fuer den Pultstaender
    for x in (-20, 20):
        p = p.cut(cyl(x, -30, T - PL - 1, 3.4, PL + 2)).cut(cyl(x, 10, T - PL - 1, 3.4, PL + 2))
    # Auflage fuer das RS485-Modul mit Schlitzen fuer Kabelbinder
    for y in (-14, -4):
        p = p.union(cq.Workplane("XY").box(36, 2, 3, centered=(True, True, False)).translate((51, y, T - PL - 3)))
    for x in (40, 62):
        for y in (-20, 2):
            p = p.cut(cq.Workplane("XY").box(4, 2, PL + 2).translate((x, y, T - PL / 2)))
    return p

WINKEL = 50.0  # Neigung der Front gegen den Tisch
def staender():
    """Keil hinter der Rueckwand; die Box steht damit schraeg auf dem Tisch."""
    import math
    a = math.radians(WINKEL)
    yu = YU - W
    # Tischlinie laeuft durch die untere hintere Kante und steigt relativ zur Box nach hinten oben
    l = 62.0
    ye, ze = yu + l * math.cos(a), T + l * math.sin(a)
    k = 5.0
    wange = (cq.Workplane("YZ").polyline([(yu, T), (18, T), (18, T + k), (ye + 7, ze), (ye, ze)]).close().extrude(5))
    s = wange.translate((-35, 0, 0)).union(wange.translate((30, 0, 0)))
    s = s.union(cq.Workplane("XY").box(70, 18 - yu, 4, centered=(True, False, False)).translate((0, yu, T)))
    for x in (-20, 20):
        for y in (-30, 10):
            s = s.cut(cyl(x, y, T - 1, 3.4, 6))
    return s

def crowpanel():
    c = cq.Workplane("XY").box(PCB_B, PCB_H, PCB_D, centered=(True, True, False)).translate((0, PCB_YM, F + GLAS_VOR_PCB + .1))
    c = c.union(cq.Workplane("XY").box(120.7, 76.3, GLAS_VOR_PCB, centered=(True, True, False)).translate((0, -2.69, F + .1)))
    for x, y, b, h, t in ((43, 32.2, 12, 10.6, 5), (-6, 32.2, 12, 10.6, 5), (18.5, 32.2, 12, 10.6, 5), (-35, 31.1, 21, 11.9, 2.5), (55.6, -2.7, 25.8, 18, 3.2), (-64.6, USB_Y, 7.3, 8.9, 3.2), (-64, -22.5, 8.7, 8, 5.5), (48, -37.6, 8, 8.7, 5.5), (-47, -34, 16.4, 15, 1.8)):
        c = c.union(cq.Workplane("XY").box(b, h, t, centered=(True, True, False)).translate((-x, y, F + 5.17)))
    c = c.cut(cq.Workplane("XY").pushPoints(LOCH).circle(1.6).extrude(30))
    return c

def xlr():  # Platzhalter Einbaubuchse, Einbautiefe 30 mm angenommen
    f = cq.Workplane("YZ", origin=(-XI - W, XLR_Y, XLR_Z)).rect(31, 26).extrude(-2)
    return f.union(cq.Workplane("YZ", origin=(-XI - W, XLR_Y, XLR_Z)).circle(11.8).extrude(30))

if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    s, p, k = schale(), rueckwand(), staender()
    ex = lambda o, n: cq.exporters.export(o, str(out / n), tolerance=.03, angularTolerance=.15)
    ex(s, "1_schale.stl")
    ex(p.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, T)), "2_rueckwand.stl")
    ex(k.translate((0, 0, -T)), "3_pultstaender.stl")
    a = cq.Assembly(name="Cue-Box")
    for o, n, c in ((s, "Schale", "gray25"), (p, "Rueckwand", "orange"), (k, "Pultstaender", "steelblue"), (crowpanel(), "CrowPanel", "firebrick"), (xlr(), "XLR", "lightgray")):
        a.add(o, name=n, color=cq.Color(c))
    a.export(str(out / "cue-box.step"))
    T_ = {"Schale": s, "Rueckwand": p, "Staender": k, "CrowPanel": crowpanel(), "XLR": xlr()}
    N = list(T_)
    for i in N:
        b = T_[i].val().BoundingBox(); print(i, len(T_[i].solids().vals()), [round(v, 1) for v in (b.xlen, b.ylen, b.zlen)])
    for i in range(5):
        for j in range(i):
            v = T_[N[i]].intersect(T_[N[j]]); vol = sum(o.Volume() for o in v.solids().vals()); 
            if vol > .5: print("KOLLISION", N[i], N[j], round(vol, 1), [round(q,1) for q in (lambda b:(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))(v.val().BoundingBox())])
