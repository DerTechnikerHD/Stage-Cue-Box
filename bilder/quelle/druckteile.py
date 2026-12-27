"""Vorschaubilder der Druckteile in Drucklage.  Aufruf: python druckteile.py <Zielordner>"""
import sys, pathlib
import pyvista as pv
from PIL import Image
G = pathlib.Path(__file__).resolve().parents[2] / "gehaeuse"; ziel = pathlib.Path(sys.argv[1])
for n, c in (("1_kopf_front", "#7d90a8"), ("2_kopf_deckel", "#e8a033"), ("3_staender_v4.1", "#3f7fc4"), ("4_bodenplatte", "#7a56b3")):
    m = pv.read(G / f"{n}.stl"); m.translate([-v for v in m.center], inplace=True)
    p = pv.Plotter(off_screen=True, window_size=(1200, 840), lighting="none"); p.set_background("#1e2735")
    p.add_mesh(m, color=c, smooth_shading=True, split_sharp_edges=True, feature_angle=25, ambient=.25, diffuse=.85, specular=.2)
    for q, i in (((-200, -300, 500), .75), ((400, -150, 150), .4)): p.add_light(pv.Light(position=q, intensity=i, light_type="scene light"))
    p.camera_position = [(-190, -330, 330), (0, 0, 0), (0, 0, 1)]; p.camera.view_angle = 16.5
    Image.fromarray(p.screenshot(return_img=True)[..., :3]).resize((600, 420), Image.LANCZOS).save(ziel / f"druck_{n[0]}.png", optimize=True); p.close()
