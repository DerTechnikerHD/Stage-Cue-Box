"""Animation fuer die Startseite: beide Boxen, Kabel und eine typische Verstaendigung.
Aufruf: python animation.py <Modellordner> <Schriftordner> <Ziel.gif> [Sekunde fuer ein Standbild | hoch]
"hoch" = Standbild 1080 x 1920, Technik oben, Buehne unten.
Texte und Farben entsprechen esphome/cuebox.h und esphome/oberflaeche.yaml. Das Licht im Kabel ist zur
Anschauung verlangsamt, in echt dauert es hoechstens etwa 0,1 s."""
import sys, pathlib, subprocess
import numpy as np, pyvista as pv
from PIL import Image, ImageDraw, ImageFilter, ImageFont
MOD, FONT, ZIEL = map(pathlib.Path, sys.argv[1:4])
HOCH = sys.argv[4:] == ["hoch"]
B, H, FPS = (1080, 1920, 1) if HOCH else (1200, 620, 12.5)
f = lambda g, s: ImageFont.truetype(str(next(FONT.glob(f"Roboto@{g}*.ttf"))), s)
F24, F44 = f(500, 24), f(700, 44)
OBEN = ["Noch 5 Minuten", "Noch 1 Minute", "Vorhang AUF", "Vorhang ZU", "Bitte warten", "Alles klar"]
UNTEN = ["Brauche 5\nMinuten", "Brauche 1\nMinute", "Vorhang ist auf", "Vorhang ist zu", "Problem", "Alles klar"]
GRUEN, ROT, GELB, DUNKEL, TASTE, BLAU = "#0E8A3C", "#5A1212", "#A87000", "#101820", "#26313C", "#1F6FB2"
FELD = {"ich": (404, 8, 792, 188), "ruf": (602, 288, 792, 472)}
FELD.update({i + 1: (8 + 198 * (i % 3), 288 + 96 * (i // 3), 198 + 198 * (i % 3), 376 + 96 * (i // 3)) for i in range(6)})

# --- Ablauf: Zeit, wer tippt, worauf, Text unter dem Bild. Ankunft beim Gegenueber nach WEG Sekunden
WEG, START = .8, .25
ABLAUF = [(1.4, "U", "ich", "Bühne meldet: bereit"), (3.4, "O", "ich", "Technik meldet: bereit"),
          (5.4, "O", 3, "Technik schickt: Vorhang AUF"), (8.0, "U", 3, "Bühne bestätigt: Vorhang ist auf"),
          (10.6, "O", "ruf", "Technik ruft: roter Rahmen bei der Bühne")]
ENDE = 14.4

def zustand(t):
    s = {k: dict(ich=False, gegen=False, eigen=0, text="", neu=-9., ruf=-9., tipp=None) for k in "OU"}
    puls, titel = [], "Zwei Boxen, ein Kabel, kein WLAN"
    for z, w, was, txt in ABLAUF:
        if t < z: break
        titel, g = txt, "U" if w == "O" else "O"
        if t < z + .45: s[w]["tipp"] = (was, (t - z) / .45)
        if was == "ich": s[w]["ich"] = True
        elif was != "ruf": s[w]["eigen"] = was
        an = z + START + WEG
        if z + START <= t < an: puls.append((w, (t - z - START) / WEG))
        if t >= an:
            if was == "ich": s[g]["gegen"] = True
            elif was == "ruf": s[g]["ruf"] = an
            else: s[g]["text"], s[g]["neu"] = (OBEN if w == "O" else UNTEN)[was - 1], an
    return s, puls, titel

def schirm(w, z, t):
    im = Image.new("RGB", (800, 480), "black"); d = ImageDraw.Draw(im, "RGBA")
    def kachel(b, c, txt, y=0, fnt=F24, r=10):
        if c: d.rounded_rectangle((b[0], b[1], b[2] - 1, b[3] - 1), r, fill=c)
        d.multiline_text(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2 + y), txt, "white", fnt, "mm", align="center")
    for b, c, k, v in (((8, 8, 396, 188), z["gegen"], "BÜHNE" if w == "O" else "TECHNIK", 0), (FELD["ich"], z["ich"], "ICH (antippen)", 0)):
        kachel(b, GRUEN if c else ROT, "BEREIT" if c else "NICHT BEREIT", 16, F44, 12); kachel(b, None, k, -58)
    blink = lambda t0, dauer: 0 <= t - t0 < dauer and int((t - t0) / .24 + 1e-6) % 2 == 0
    kachel((8, 196, 792, 280), GELB if blink(z["neu"], 1.9) else DUNKEL, z["text"], 0, F44, 12)
    for i, n in enumerate(OBEN if w == "O" else UNTEN): kachel(FELD[i + 1], BLAU if z["eigen"] == i + 1 else TASTE, n)
    kachel(FELD["ruf"], "#7A5200", "RUF", 0, F44)
    if blink(z["ruf"], 3.1): d.rectangle((0, 0, 799, 479), outline="#FF0000", width=16)
    if z["tipp"]:
        b, p = FELD[z["tipp"][0]], z["tipp"][1]; x, y, r = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2 + 14, 26 + 40 * p
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(150 * (1 - p))), outline=(255, 255, 255, int(255 * (1 - p * .6))), width=6)
    return np.asarray(im)

# --- 3D-Szene
Y0, Z0, c_, s_, FR, BB, BH, DX, DZ, SR = map(float, (MOD / "lage.txt").read_text().split())
FARBE = dict(front="#4b5a6c", glas="#0b0d10", deckel="#e8a033", staender="#3f7fc4", xlr="#c3c8ce", usbc="#8f979f")
GRUND = "#141a24"
pl = pv.Plotter(off_screen=True, window_size=(B * 2, H * 2), lighting="none"); pl.set_background(GRUND)
pl.enable_anti_aliasing("msaa", multi_samples=8)
def lage(x, y, grad):
    a = np.radians(grad); M = np.eye(4); M[:2, :2] = [[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]; M[:2, 3] = x, y; return M
LAGE = {"O": lage(-6, 225, 7), "U": lage(-6, 0, -7)} if HOCH else {"O": lage(-108, 0, 13), "U": lage(108, 0, -13)}
punkt = lambda w, p: (LAGE[w] @ np.array([*p, 1.]))[:3]
tex, akt = {}, {}
for w, M in LAGE.items():
    for n, c in FARBE.items():
        pl.add_mesh(pv.read(MOD / f"{n}.stl").transform(M, inplace=False), color=c, smooth_shading=True, split_sharp_edges=True, feature_angle=25, specular=.25, specular_power=18, ambient=.22, diffuse=.85)
    up, nv = np.array([0, c_, s_]), np.array([0, -s_, c_]); m = np.array([0, Y0, Z0]) + nv * (-FR + .05)
    ecken = [punkt(w, m + sx * np.array([BB / 2, 0, 0]) + sy * up * BH / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    q = pv.PolyData(np.array(ecken), [4, 0, 1, 2, 3]); q.active_texture_coordinates = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float)
    tex[w] = pv.Texture(np.zeros((480, 800, 3), "uint8")); tex[w].interpolate = True; tex[w].mipmap = True
    akt[w] = pl.add_mesh(q, texture=tex[w], lighting=False)
# Kabel mit Steckern, liegt zwischen den Boxen auf dem Tisch
def stecker(w):
    for a, l, r, c in ((SR, 34, 8.6, "#aeb6bf"), (SR + 34, 14, 5, "#20262e")):
        pl.add_mesh(pv.Cylinder(center=punkt(w, (-DX, a + l / 2, DZ)), direction=LAGE[w][:3, 1], radius=r, height=l, resolution=48), color=c, smooth_shading=True, split_sharp_edges=True, specular=.5, ambient=.2)
stecker("O"); stecker("U")
K = [punkt("O", (-DX, SR + 46, DZ)), punkt("O", (-DX + 8, SR + 72, 8)), (-58, 160, 3), (-27, 104, 3), (-24, 44, 3), (-13, 4, 3), (13, 4, 3), (24, 44, 3), (22, 104, 3), (42, 158, 3), punkt("U", (-DX - 4, SR + 72, 8)), punkt("U", (-DX, SR + 46, DZ))]
if HOCH: K[2:-2] = [(40, 372, 3), (80, 338, 3), (90, 280, 3), (84, 215, 3), (56, 186, 3), (18, 180, 3)]
bahn = pv.Spline(np.array(K, float), 500); P = bahn.points.copy()
rohr = bahn.tube(radius=2.9, n_sides=20); nah = np.array([np.argmin(((P - p) ** 2).sum(1)) for p in rohr.points]) / 499
rohr["rgb"] = np.zeros((rohr.n_points, 3), "uint8")
pl.add_mesh(rohr, scalars="rgb", rgb=True, smooth_shading=True, ambient=.55, diffuse=.6, specular=.3)
# Tisch mit weichen Schatten, 1 Pixel = 1 mm, Mitte bei (0, 60)
tisch = Image.new("RGB", (3000, 3000), "#1e2735"); d = ImageDraw.Draw(tisch); auf = lambda p: (1500 + p[0], 1500 - (p[1] - 60))
for w in "OU": d.polygon([auf(punkt(w, (x, y, 0))) for x, y in ((-66, -8), (66, -8), (60, 92), (-60, 92))], fill="#080b10")
d.line([auf(p) for p in P], fill="#10161f", width=8)
tisch = tisch.filter(ImageFilter.GaussianBlur(7))
bt = pv.Texture(np.asarray(tisch)); bt.interpolate = True
q = pv.PolyData(np.array([[-1500, -1440, -.1], [1500, -1440, -.1], [1500, 1560, -.1], [-1500, 1560, -.1]], float), [4, 0, 1, 2, 3])
q.active_texture_coordinates = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float); pl.add_mesh(q, texture=bt, lighting=False)
for p, i in (((-250, -420, 520), .75), ((380, -300, 260), .35), ((0, 500, 420), .45)): pl.add_light(pv.Light(position=p, focal_point=(0, 30, 30), intensity=i, light_type="scene light"))
pl.camera.position, pl.camera.focal_point, pl.camera.up = (0, -640, 400), (0, 34, 40), (0, 0, 1); pl.camera.view_angle = 17.0
if HOCH: pl.camera.position, pl.camera.focal_point, pl.camera.view_angle = (0, -900, 800), (0, 142, 33), 17.6
pl.show(auto_close=False)

def aufs_bild(p):   # Welt -> Pixel und Tiefe
    m = pv.array_from_vtkmatrix(pl.camera.GetCompositeProjectionTransformMatrix(B / H, 0, 1)) @ np.append(p, 1.); m /= m[3]
    return (m[0] + 1) / 2 * B, (1 - m[1]) / 2 * H, m[2]
TIEFE = None
def sichtbar(p):
    x, y, z = aufs_bild(p); xi, yi = int(np.clip(x * 2, 0, B * 2 - 1)), int(np.clip(y * 2, 0, H * 2 - 1))
    return x, y, z <= TIEFE[yi, xi] + 1.5e-3
def tiefe():
    import vtk; from vtk.util.numpy_support import vtk_to_numpy
    a = vtk.vtkFloatArray(); pl.render_window.GetZbufferData(0, 0, B * 2 - 1, H * 2 - 1, a); return vtk_to_numpy(a).reshape(H * 2, B * 2)[::-1]
GX, GY = np.meshgrid(np.arange(B), np.arange(H)); LICHT = np.array([90, 220, 255.])
FT, FU, FL, FC = f(700, 46), f(500, 21), f(700, 22), f(700, 32)

def hochbild():
    global zustand, TIEFE
    s, _, _ = zustand(10.4); zustand = lambda t: (s, [("O", .5)], "")
    o = bild(10.4, False); d = ImageDraw.Draw(o)
    d.text((B / 2, 225), "Stage Cue-Box", "white", f(700, 104), "mm")
    d.text((B / 2, 316), "Verständigung zwischen Technik und Bühne", "#9fb0c3", f(500, 40), "mm")
    for w, n in (("O", "TECHNIK"), ("U", "BÜHNE")):
        x, y, _ = aufs_bild(punkt(w, (0, -14, 0))); d.text((x - 165, y + 30), n, "#e8a033", f(700, 42), "mm")
    d.text((B / 2, 1712), "Zwei Boxen, ein Kabel, kein WLAN", "white", f(700, 52), "mm")
    return o

def bild(t, schrift=True):
    global TIEFE
    s, puls, titel = zustand(t)
    for w in "OU":
        n = pv.Texture(schirm(w, s[w], t)); n.interpolate = True; n.mipmap = True; akt[w].SetTexture(n)
    hell = np.zeros(rohr.n_points)
    for w, p in puls: hell = np.maximum(hell, np.exp(-((nah - (p if w == "O" else 1 - p)) / .035) ** 2))
    rohr["rgb"] = (np.array([118, 132, 150]) * (1 - hell[:, None]) + LICHT * hell[:, None]).astype("uint8")
    pl.render(); im = pl.screenshot(return_img=True)[..., :3]
    if TIEFE is None: TIEFE = tiefe()
    a = np.asarray(Image.fromarray(im).resize((B, H), Image.LANCZOS)).astype(float)
    for w, p in puls:
        x, y, frei = sichtbar(P[int(np.clip(p if w == "O" else 1 - p, 0, 1) * 499)] + [0, 0, 3])
        if frei:
            g = np.exp(-((GX - x) ** 2 + (GY - y) ** 2) / 420.) * .85; a = a * (1 - g[..., None]) + LICHT * g[..., None]
    o = Image.fromarray(a.clip(0, 255).astype("uint8")); d = ImageDraw.Draw(o)
    if not schrift: return o
    d.text((44, 30), "Stage Cue-Box", "white", FT); d.text((46, 88), "Verständigung zwischen Technik und Bühne", "#9fb0c3", FU)
    for w, n in (("O", "TECHNIK"), ("U", "BÜHNE")):
        x, y, _ = aufs_bild(punkt(w, (0, -14, 0))); d.text((x, y + 22), n, "#e8a033", FL, "mm")
    d.text((B / 2, H - 38), titel, "white", FC, "mm")
    return o

if HOCH: bild(0); hochbild().save(ZIEL)
elif len(sys.argv) > 4:
    bild(0); bild(float(sys.argv[4])).save(ZIEL)
else:
    import imageio_ffmpeg
    p = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B}x{H}", "-r", str(FPS), "-i", "-",
        "-vf", "split[a][b];[a]palettegen=max_colors=200:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle", "-loop", "0", str(ZIEL)], stdin=subprocess.PIPE)
    for i in range(int(ENDE * FPS)): p.stdin.write(bild(i / FPS).tobytes())
    p.stdin.close(); p.wait()
