# GALITUSH "World Map Lie" renderer: Mercator map -> globe -> continuous satellite zoom -> reveal.
# Usage: render.py <g3 dir> <timeline.json> <out.mp4> [--preview]   (frames piped to ffmpeg, video only)
import json, math, subprocess, sys
import numpy as np, torch, torch.nn.functional as F
from PIL import Image, ImageDraw, ImageFont, ImageFilter

G, TL, OUT = sys.argv[1:4]
PREVIEW = "--preview" in sys.argv
T = json.load(open(TL))
W, H, FPS = 1080, 1920, 30
torch.set_num_threads(4)
TA = (31.2520, 34.7915)         # Be'er Sheva center; move to the store address when it arrives
IL = (31.5, 35.0)

def mx(lon, z): return (lon + 180) / 360 * 256 * 2**z
def my(lat, z):
    lat = np.clip(lat, -85.05, 85.05)
    return (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * 256 * 2**z
def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def seg(t, a, b): return ease((t - a) / (b - a)) if b > a else float(t >= b)

# ---------- textures ----------
def tile(z, x, y):
    try: return Image.open(f"{G}/data/../tiles/{z}_{x}_{y}.jpg").convert("RGB")
    except Exception: return Image.new("RGB", (256, 256), (12, 30, 60))
world = Image.new("RGB", (4096, 4096))
for x in range(16):
    for y in range(16): world.paste(tile(4, x, y), (x * 256, y * 256))
WORLD = torch.from_numpy(np.asarray(world)).permute(2, 0, 1).float()[None] / 255

# equirectangular globe texture from the z4 Mercator world
lat = np.linspace(90, -90, 2048)[:, None]; lon = np.linspace(-180, 180, 4096)[None, :]
gx = (mx(lon, 4) / 4096 * 2 - 1) * np.ones_like(lat); gy = (my(lat, 4) / 4096 * 2 - 1) * np.ones_like(lon)
grid = torch.from_numpy(np.stack([gx, gy], -1)).float()[None]
EQ = F.grid_sample(WORLD, grid, align_corners=False)
ice = (np.abs(lat) > 84.5) * np.ones_like(lon)
EQ = EQ * (1 - torch.from_numpy(ice).float()) + torch.tensor([.92, .95, .98])[None, :, None, None] * torch.from_numpy(ice).float()

# per-level mosaics around Tel Aviv for the dive
MOS = {}
def mosaic(z):
    if z in MOS: return MOS[z]
    if z == 4: MOS[z] = (WORLD, 0, 0); return MOS[z]
    cx, cy = mx(TA[1], z) / 256, my(TA[0], z) / 256
    x0, x1, y0, y1 = int(cx - 1080 / 256) - 3, int(cx + 1080 / 256) + 4, int(cy - 1920 / 256) - 3, int(cy + 1920 / 256) + 4
    im = Image.new("RGB", ((x1 - x0) * 256, (y1 - y0) * 256))
    for x in range(x0, x1):
        for y in range(y0, y1): im.paste(tile(z, x % 2**z, y), ((x - x0) * 256, (y - y0) * 256))
    MOS[z] = (torch.from_numpy(np.asarray(im)).permute(2, 0, 1).float()[None] / 255, x0 * 256, y0 * 256)
    return MOS[z]

U = torch.arange(W).float()[None, :].expand(H, W); V = torch.arange(H).float()[:, None].expand(H, W)
def sample(img, px, py):
    h, w = img.shape[2:]
    g = torch.stack([(px + 0.5) / w * 2 - 1, (py + 0.5) / h * 2 - 1], -1)[None]
    return F.grid_sample(img, g, align_corners=False, padding_mode="border")[0]

def merc_view(z, k, cx, cy, img=WORLD, ox=0, oy=0):
    """Mercator viewport at level z: k output px per level px, centered on level px (cx, cy)."""
    return sample(img, (U - W / 2) / k + cx - ox, (V - H / 2) / k + cy - oy)

def zoom_view(zf, clat, clon):
    """Blend the two nearest tile levels so detail fades in instead of popping."""
    def lvl(z):
        img, ox, oy = mosaic(z)
        return merc_view(z, 2 ** (zf - z), mx(clon, z), my(clat, z), img, ox, oy)
    lo = int(min(14, max(4, math.floor(zf)))); hi = min(14, lo + 1); f = min(max(zf - lo, 0.0), 1.0)
    return lvl(lo) if hi == lo or f < 0.02 else lvl(lo) * (1 - f) + lvl(hi) * f

rng = np.random.default_rng(3)
STARS = torch.zeros(3, H, W)
for _ in range(900):
    x, y, b = rng.integers(0, W), rng.integers(0, H), rng.uniform(.15, .8)
    STARS[:, y, x] = b

def rot(lat0, lon0):
    la, lo = math.radians(lat0), math.radians(lon0)
    # rows: east, north, out (view vector) at the globe center
    return np.array([[-math.sin(lo), math.cos(lo), 0],
                     [-math.sin(la) * math.cos(lo), -math.sin(la) * math.sin(lo), math.cos(la)],
                     [math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)]])

def globe(R, clat, clon, cx=W / 2, cy=H / 2):
    x = (U - cx) / R; y = -(V - cy) / R; r2 = x * x + y * y
    inside = r2 < 1; z = torch.sqrt(torch.clamp(1 - r2, 0, 1))
    M = torch.from_numpy(rot(clat, clon)).float()
    P = x[..., None] * M[0] + y[..., None] * M[1] + z[..., None] * M[2]
    lat = torch.rad2deg(torch.asin(torch.clamp(P[..., 2], -1, 1))); lon = torch.rad2deg(torch.atan2(P[..., 1], P[..., 0]))
    g = torch.stack([lon / 180, -lat / 90], -1)[None]
    col = F.grid_sample(EQ, g, align_corners=False)[0]
    light = 0.25 + 0.75 * torch.clamp(z * 0.8 + (x * -0.25 + y * 0.35), 0, 1) ** 0.8
    col = col * light
    d = torch.sqrt(r2)
    glow = torch.exp(-torch.clamp(d - 1, min=0) / 0.035) * (~inside) + inside * torch.clamp((d - 0.85) / 0.15, 0, 1) ** 3 * 0.5
    atm = torch.tensor([.35, .6, 1.0])[:, None, None] * glow
    return torch.where(inside, col, STARS) + atm * (0.9 if R < 2000 else 0)

def proj_globe(R, clat, clon, lat, lon):
    M = rot(clat, clon); la, lo = np.radians(lat), np.radians(lon)
    p = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)
    return W / 2 + R * (p @ M[0]), H / 2 - R * (p @ M[1]), p @ M[2]

# ---------- shapes ----------
geo = json.load(open(f"{G}/data/ne.geojson"))
def rings(pred):
    out = []
    for f in geo["features"]:
        if pred(f["properties"]):
            g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            out += [np.array(p[0]) for p in polys if len(p[0]) > 8]
    return out
GREEN = rings(lambda p: p["ADMIN"] == "Greenland")
AFRICA = rings(lambda p: p["CONTINENT"] == "Africa" and p["ADMIN"] not in ("Madagascar",))
def unit(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)
def slerp_rot(a, b, s):
    """Rotation taking unit vector a toward b by fraction s (along the great circle)."""
    ax = np.cross(a, b); n = np.linalg.norm(ax)
    if n < 1e-9: return np.eye(3)
    ax /= n; th = math.acos(np.clip(a @ b, -1, 1)) * s
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * K @ K
G0 = unit(72.0, -40.0); GT = unit(4.0, 21.0)   # Greenland centroid -> center of Africa

# ---------- text ----------
FD = f"{G}/fonts"
def font(w, s, lat=False): return ImageFont.truetype(f"{FD}/heebo{w}-all.ttf", s)
def text(d, xy, s, f, fill=(255, 255, 255, 255), anchor="mm", rtl=True, stroke=0, sfill=(0, 0, 0, 200)):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, direction="rtl" if rtl else None,
           features=["-kern"] if False else None, stroke_width=stroke, stroke_fill=sfill)

CAP = T["captions"]   # [start, end, text]
def caption_layer(d, t):
    for a, b, s in CAP:
        if a <= t < b and s and s != 'הנה עובדה שלא ידעתם על העולם':
            k = min(1, (t - a) / 0.15, (b - t) / 0.12)
            f = font(800, 60); words = s.split(); lines = [s]
            if d.textlength(s, font=f, direction="rtl") > 940:  # wrap into two balanced lines
                cut = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))))
                lines = [" ".join(words[:cut]), " ".join(words[cut:])]
            for j, ln in enumerate(lines):
                text(d, (W / 2, 1330 + 78 * (j - (len(lines) - 1) / 2)), ln, f, fill=(255, 255, 255, int(255 * k)), stroke=5, sfill=(0, 0, 0, int(170 * k)))

def to_img(x): return Image.fromarray((x.clamp(0, 1).permute(1, 2, 0).numpy() * 255).astype(np.uint8))

# ---------- frame ----------
k_map0, k_map1 = 0.70, 0.80
MAPC = (mx(-12, 4), 1330)
def frame(t):
    tg0, tg1 = T["globe_in"], T["globe_in"] + 1.1
    dive0, dive1, rev = T["dive0"], T["dive1"], T["reveal"]
    # --- base picture ---
    if t < tg1:
        k = k_map0 + (k_map1 - k_map0) * seg(t, 0, tg0) - 0.35 * seg(t, tg0, tg1)
        base = merc_view(4, k, *MAPC) * (0.6 + 0.4 * seg(t, T['hook'] - 0.2, T['hook'] + 0.4))
        if t >= tg0:
            gl = globe(470 + 30 * seg(t, tg0, tg1), 15, -10)
            a = seg(t, tg0, tg1); base = base * (1 - a) + gl * a
    elif t < dive0:
        s = seg(t, tg1, T["il"])
        base = globe(500 + 60 * seg(t, tg1, dive0), 15 + (IL[0] - 15) * s, -10 + (IL[1] + 10) * s)
    else:
        s = seg(t, dive0, dive1)
        zf = 3.85 + (13.35 - 3.85) * s
        R = 2 ** zf * 256 / (2 * math.pi) / math.cos(math.radians(IL[0]))
        c = (IL[0] + (TA[0] - IL[0]) * seg(t, dive0 + 0.3, dive0 + 0.5 * (dive1 - dive0)), IL[1] + (TA[1] - IL[1]) * seg(t, dive0 + 0.3, dive0 + 0.5 * (dive1 - dive0)))
        if R < 900:
            base = globe(500 + (R - 500) * seg(t, dive0, dive0 + 0.5) if R < 500 else R, *c)
            b = seg(R, 700, 900)
            if b > 0: base = base * (1 - b) + zoom_view(zf, *c) * b
        else:
            base = zoom_view(zf, *c)
        if t > dive1: base = zoom_view(13.35 + 0.15 * seg(t, dive1, dive1 + 4), *TA)
        if t >= rev - 0.4: base = base * (1 - 0.5 * seg(t, rev - 0.4, rev + 0.3))
    im = to_img(base).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    # --- scene 1 overlays: Greenland vs Africa ---
    if t < tg0 + 0.6:
        fade = 1 - seg(t, tg0 - 0.2, tg0 + 0.5)
        k = k_map0 + (k_map1 - k_map0) * seg(t, 0, tg0)
        scr = lambda lon, lat: np.stack([(mx(lon, 4) - MAPC[0]) * k + W / 2, (my(lat, 4) - MAPC[1]) * k + H / 2], -1)
        on = seg(t, T["hook"], T["hook"] + 0.8) * fade
        for r in AFRICA:
            d.polygon([tuple(p) for p in scr(r[:, 0], r[:, 1])], fill=(40, 220, 200, int(70 * on)), outline=(40, 230, 210, int(255 * on)), width=4)
        mv = seg(t, T["move0"], T["move0"] + 2.6)
        Rm = slerp_rot(G0, GT, mv)
        for r in GREEN:
            p = unit(r[:, 1], r[:, 0]) @ Rm.T
            la, lo = np.degrees(np.arcsin(np.clip(p[:, 2], -1, 1))), np.degrees(np.arctan2(p[:, 1], p[:, 0]))
            d.polygon([tuple(q) for q in scr(lo, la)], fill=(255, 196, 60, int(120 * on)), outline=(255, 210, 80, int(255 * on)), width=4)
        if mv < 0.05:
            text(d, tuple(scr(-41, 74)), "גרינלנד", font(800, 58), fill=(255, 220, 120, int(255 * on)), stroke=4)
        text(d, tuple(scr(22, -14)), "אפריקה", font(800, 64), fill=(170, 255, 245, int(255 * on * (1 - seg(t, T["move0"], T["move0"] + 1)))), stroke=4)
        c = seg(t, T["x14"], T["x14"] + 0.25) * fade
        if c > 0:
            n = min(14, max(1, int(1 + 13 * seg(t, T["x14"], T["x14"] + 1.0))))
            text(d, (W / 2, 420), f"×{n}", font(900, 190, True), fill=(255, 255, 255, int(255 * c)), rtl=False, stroke=6)
    # --- globe overlays: equator, year, Israel ---
    if tg0 + 0.3 < t < T["dive0"] + 0.6:
        s = seg(t, tg1, T["il"]); cl = (15 + (IL[0] - 15) * s, -10 + (IL[1] + 10) * s)
        a = seg(t, T["equator"], T["equator"] + 0.6) * (1 - seg(t, T["dive0"], T["dive0"] + 0.5))
        if a > 0:
            lo = np.linspace(-180, 180, 721); xs, ys, zs = proj_globe(500 + 60 * seg(t, tg1, T['dive0']), *cl, np.zeros_like(lo), lo)
            pts = [(x, y) for x, y, z in zip(xs, ys, zs) if z > 0]
            if len(pts) > 2: d.line(pts, fill=(255, 210, 80, int(230 * a)), width=5)
            text(d, (W / 2, 1560), "קו המשווה", font(800, 46), fill=(255, 215, 100, int(255 * a)), stroke=3)
        y = seg(t, T["globe_in"] + 0.4, T["globe_in"] + 1.0) * (1 - seg(t, T["il"] - 0.6, T["il"]))
        if y > 0:
            text(d, (W / 2, 330), "מרקטור · 1569", font(900, 76), fill=(255, 255, 255, int(255 * y)), stroke=5)
            text(d, (W / 2, 420), "מפה שנבנתה לניווט בים", font(500, 46), fill=(225, 235, 245, int(235 * y)), stroke=3)
        m = seg(t, T["il"], T["il"] + 0.4) * (1 - seg(t, T["dive0"] + 0.1, T["dive0"] + 0.6))
        if m > 0:
            xs, ys, _ = proj_globe(500 + 60 * seg(t, tg1, T['dive0']), *IL, np.array([IL[0]]), np.array([IL[1]]))
            ph = (t - T["il"]) % 1.2 / 1.2
            rr = 14 + 46 * ph
            d.ellipse([xs[0] - rr, ys[0] - rr, xs[0] + rr, ys[0] + rr], outline=(255, 255, 255, int(255 * m * (1 - ph))), width=4)
            d.ellipse([xs[0] - 10, ys[0] - 10, xs[0] + 10, ys[0] + 10], fill=(255, 80, 80, int(255 * m)))
            text(d, (W / 2, 330), "ישראל מנופחת ב-38%", font(900, 76), fill=(255, 255, 255, int(255 * m)), stroke=5)
            text(d, (W / 2, 425), "גודל השטח במפה, ביחס לקו המשווה", font(500, 44), fill=(225, 235, 245, int(235 * m)), stroke=3)
    # --- reveal ---
    if t >= rev - 0.05:
        p = seg(t, rev, rev + 0.3)
        py = H / 2 - 40 - 260 * (1 - p) ** 2
        a = int(255 * min(1, (t - rev + 0.05) / 0.2))
        d.ellipse([W / 2 - 34, H / 2 - 12, W / 2 + 34, H / 2 + 12], fill=(0, 0, 0, int(90 * p)))
        d.polygon([(W / 2 - 34, py - 40), (W / 2 + 34, py - 40), (W / 2, py + 40)], fill=(255, 255, 255, a))
        d.ellipse([W / 2 - 40, py - 100, W / 2 + 40, py - 20], fill=(255, 255, 255, a))
        d.ellipse([W / 2 - 15, py - 75, W / 2 + 15, py - 45], fill=(20, 20, 20, a))
        w = seg(t, rev + 0.15, rev + 0.45)
        if w > 0:
            f = font(900, int(150 - 20 * w), True)
            text(d, (W / 2, 560), "G A L I T U S H", f, fill=(255, 255, 255, int(255 * w)), rtl=False, stroke=4, sfill=(0, 0, 0, int(120 * w)))
            L5 = T["vo"][5]
            text(d, (W / 2, 690), "ישראל · באר שבע", font(800, 62), fill=(255, 255, 255, int(255 * seg(t, L5, L5 + 0.25))), stroke=4)
            text(d, (W / 2, 780), "בגדי מעצבים לנשים", font(800, 62), fill=(255, 215, 120, int(255 * seg(t, L5 + 1.1, L5 + 1.35))), stroke=4)
        a2 = seg(t, rev + 1.2, rev + 1.6)
        if a2 > 0 and t > T["vo"][5] + 2.0:
            text(d, (W / 2, 1450), "Sentinel-2 cloudless 2016 by EOX (CC BY 4.0) · Contains modified Copernicus Sentinel data", font(500, 22, True), fill=(255, 255, 255, int(150 * a2)), rtl=False)
    hk = 1 - seg(t, T['hook'] - 0.2, T['hook'] + 0.3)
    if hk > 0:
        text(d, (W / 2, 860), 'עובדה שלא ידעתם', font(900, 104), fill=(255, 255, 255, int(255 * hk * seg(t, 0, 0.25))), stroke=6)
        text(d, (W / 2, 980), 'על העולם', font(900, 104), fill=(255, 215, 120, int(255 * hk * seg(t, 0.15, 0.4))), stroke=6)
    caption_layer(d, t)
    return Image.alpha_composite(im, ov).convert("RGB")

n = int(T["end"] * FPS)
frames = range(0, n, 15) if PREVIEW else range(n)
if PREVIEW:
    for i in frames: frame(i / FPS).resize((270, 480)).save(f"{OUT}_{i:04d}.jpg")
    sys.exit()
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for i in frames:
    ff.stdin.write(np.asarray(frame(i / FPS)).tobytes())
    if i % 60 == 0: print(i, "/", n, flush=True)
ff.stdin.close(); ff.wait()
