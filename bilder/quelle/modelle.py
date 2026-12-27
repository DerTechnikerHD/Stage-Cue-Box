"""Exportiert die Teile der Cue-Box in Einbaulage als STL.  Aufruf: python modelle.py <Zielordner>"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "quelle_pdf"))
import cadquery as cq
import cad41 as C
ziel = pathlib.Path(sys.argv[1]); ziel.mkdir(parents=True, exist_ok=True)
T = dict(front=C.kopf_welt(C.front()), glas=C.kopf_welt(C.glas()), deckel=C.kopf_welt(C.deckel()),
         staender=C.ST[0], xlr=C.xlr(), usbc=C.usbc())
for n, o in T.items():
    cq.exporters.export(o, str(ziel / f"{n}.stl"), tolerance=.03, angularTolerance=.15)
(ziel / "lage.txt").write_text(f"{C.Y0} {C.Z0} {C.c_} {C.s_} {C.F} {C.BILD_B} {C.BILD_H} {C.DX} {C.DZ} {C.SR}")
