#!/usr/bin/env python3
"""Which font is this? Render the same words in candidate fonts and score each against a crop of the reference.

usage: font_match.py CROP.png "THE EXACT TEXT IN THE CROP" FONT1.ttf FONT2.woff2 ... [--invert] [--ink #ffffff]
                     [--wght 400,700,900] [--index 0]
  CROP.png  a tight crop of one line of text from a reference frame (light text on dark: add --invert)
  --ink     the text colour: ink = pixels close to it (use for text inside a coloured box/band, where the box edge
            would otherwise count as ink)
  --wght    test these weights of variable fonts (Google Fonts files are mostly variable: without this you only test
            the default, usually Regular)
  --index   face index inside a .ttc collection (Helvetica.ttc etc.); try several
Hebrew/Arabic: PIL needs libraqm for shaping (`python3 -c "from PIL import features; print(features.check('raqm'))"`).
Without it Hebrew renders unshaped and reversed: match the Latin text of the same style, then pick the closest
Hebrew face of the same class by eye (grotesk → Heebo/Rubik, condensed serif → Noto Serif Hebrew wdth 62.5).
Prints candidates best-first with a score (IoU of the binarised glyph shapes after fitting width and height).
Get candidates from Google Fonts, e.g.
  curl -L -o Inter.ttf "https://github.com/google/fonts/raw/main/ofl/inter/Inter%5Bopsz,wght%5D.ttf"
woff2 needs `pip install fonttools brotli` (converted on the fly)."""
import sys, os, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont

argv = sys.argv[1:]
opt = {}
for k in ("--ink", "--wght", "--index"):
    if k in argv:
        i = argv.index(k); opt[k] = argv[i + 1]; del argv[i:i + 2]
invert = "--invert" in argv
args = [x for x in argv if not x.startswith("--")]
crop, text, fonts = args[0], args[1], args[2:]
weights = [int(w) for w in opt.get("--wght", "").split(",") if w]
index = int(opt.get("--index", 0))
if any("\u0590" <= ch <= "\u06ff" for ch in text):
    from PIL import features
    if not features.check("raqm"):
        print("warning: Hebrew/Arabic text without libraqm: shapes will be wrong (see the usage notes)")


def binarise(im, inv, ink=None):
    if ink:
        rgb = np.asarray(im.convert("RGB"), float)
        c = np.array([int(ink[1:3], 16), int(ink[3:5], 16), int(ink[5:7], 16)], float)
        b = np.linalg.norm(rgb - c, axis=2) < 70
    else:
        g = np.asarray(im.convert("L"), float)
        if inv:
            g = 255 - g
        t = (g.min() + g.max()) / 2
        b = g < t  # ink = dark
    ys, xs = np.where(b)
    if len(xs) == 0:
        return None
    return b[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def to_ttf(path):
    if not path.endswith(".woff2"):
        return path
    from fontTools.ttLib import TTFont
    f = TTFont(path); out = os.path.join(tempfile.gettempdir(), os.path.basename(path) + ".ttf"); f.flavor = None; f.save(out)
    return out


ref = binarise(Image.open(crop), invert, opt.get("--ink"))
if ref is None:
    raise SystemExit("no ink found in the crop (try --invert)")
H, W = ref.shape
scores = []
def variants(fp):
    path = to_ttf(fp)
    if not weights:
        yield fp, path; return
    try:
        from fontTools.ttLib import TTFont
        from fontTools.varLib import instancer
        tt = TTFont(path)
        if "fvar" not in tt:
            yield fp, path; return
        for w in weights:
            inst = instancer.instantiateVariableFont(TTFont(path), {"wght": w})
            o = os.path.join(tempfile.gettempdir(), f"{os.path.basename(path)}.{w}.ttf"); inst.save(o)
            yield f"{fp} @{w}", o
    except Exception as e:
        print(f"skip weights for {fp}: {e}"); yield fp, path


todo = [v for fp in fonts for v in variants(fp)]
for fp, path in todo:
    try:
        font = ImageFont.truetype(path, 200, index=index if path.endswith(".ttc") else 0)
    except Exception as e:
        print(f"skip {fp}: {e}"); continue
    l, t, r, b = font.getbbox(text)
    im = Image.new("L", (r - l + 40, b - t + 40), 255)
    ImageDraw.Draw(im).text((20 - l, 20 - t), text, font=font, fill=0)
    c = binarise(im, False)
    if c is None:
        continue
    c = np.asarray(Image.fromarray((c * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)) > 127
    iou = (ref & c).sum() / max(1, (ref | c).sum())
    scores.append((iou, fp))
for s, fp in sorted(scores, reverse=True):
    print(f"{s:.3f}  {fp}")
