"""Shared video analysis for copy-edit-style. numpy + opencv only (pip install numpy opencv-python pillow)."""
import json, math, os, subprocess
import cv2
import numpy as np

AW = 180  # analysis width (px); height follows the aspect


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate:format=duration", "-of", "json", path],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    s = j["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return {"w": int(s["width"]), "h": int(s["height"]), "fps": float(num) / float(den), "dur": float(j["format"]["duration"])}


def frames(path, start=0.0, dur=None, fps=30, width=AW):
    """Decode through ffmpeg at a constant fps so both videos share one clock. Yields (index, BGR uint8 frame)."""
    info = probe(path)
    h = int(round(info["h"] * width / info["w"] / 2) * 2)
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", path]
    if dur:
        cmd += ["-t", str(dur)]
    cmd += ["-vf", f"fps={fps},scale={width}:{h}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = width * h * 3
    i = 0
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield i, np.frombuffer(b, np.uint8).reshape(h, width, 3)
        i += 1
    p.wait()


_face = None


def face_box(img):
    """Largest frontal face as (cx, cy, w, h) in 0..1 of the frame, or None."""
    global _face
    if _face is None:
        _face = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    H, W = g.shape
    fs = _face.detectMultiScale(g, 1.1, 4, minSize=(max(12, W // 12), max(12, W // 12)))
    if len(fs) == 0:
        return None
    x, y, w, h = max(fs, key=lambda r: r[2] * r[3])
    return ((x + w / 2) / W, (y + h / 2) / H, w / W, h / H)


def palette(imgs, k=5, faces=None, excl=None):
    """Dominant colours of what is NOT the speaker and NOT user content (page, type, cards, bands)."""
    chunks = []
    for n, i in enumerate(imgs):
        sm = cv2.resize(i, (48, int(48 * i.shape[0] / i.shape[1])))
        keep = np.ones(sm.shape[:2], bool)
        if faces and faces[n]:
            keep &= ~person_mask(sm.shape, faces[n])
        if excl is not None and excl[n] is not None:
            keep &= ~cv2.resize(excl[n].astype(np.uint8), (sm.shape[1], sm.shape[0]), interpolation=cv2.INTER_NEAREST).astype(bool)
        chunks.append(sm[keep].reshape(-1, 3) if keep.any() else sm.reshape(-1, 3))
    px = np.concatenate(chunks).astype(np.float32)
    k = min(k, len(px))
    _, lab, cen = cv2.kmeans(px, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0), 3, cv2.KMEANS_PP_CENTERS)
    share = np.bincount(lab.ravel(), minlength=k) / len(lab)
    order = np.argsort(-share)
    return [{"hex": "#%02x%02x%02x" % tuple(int(c) for c in cen[o][::-1]), "share": round(float(share[o]), 3)} for o in order]


def hex2lab(h):
    bgr = np.uint8([[[int(h[5:7], 16), int(h[3:5], 16), int(h[1:3], 16)]]])
    l = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)[0, 0].astype(float)
    return np.array([l[0] * 100 / 255, l[1] - 128, l[2] - 128])


def delta_e(a, b):
    return float(np.linalg.norm(hex2lab(a) - hex2lab(b)))


GRID = (9, 16)  # cols x rows of the layout map


def person_mask(shape, face):
    """True where the speaker probably is: the face and a torso cone below it. Graphics are judged outside it."""
    H, W = shape[:2]
    m = np.zeros((H, W), bool)
    if not face:
        return m
    cx, cy, fw, fh = face
    y0 = max(0, int((cy - fh * 0.85) * H))
    for y in range(y0, H):
        k = 0.75 + 1.6 * max(0.0, (y / H - cy) / 0.35)  # head width at the face, widening to the shoulders
        half = min(0.5, fw * min(k, 2.6))
        m[y, max(0, int((cx - half) * W)):min(W, int((cx + half) * W))] = True
    return m


def layout_map(img, face=None):
    """Where the graphics are: edge density on a 9x16 grid, with the speaker masked out."""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    e = cv2.Canny(g, 60, 160).astype(np.float32) / 255
    e[person_mask(e.shape, face)] = 0
    cols, rows = GRID
    return cv2.resize(e, (cols, rows), interpolation=cv2.INTER_AREA)


def count_actions(m, thr, cutset=()):
    """Events = runs of graphics motion above thr (a 7-frame wipe and a 1-frame step-in both count once)."""
    ev, inside = [], False
    for i, v in enumerate(m):
        if v > thr and i not in cutset:
            if not inside:
                ev.append(i)
            inside = True
        else:
            inside = False
    return ev


def appear_timeline(maps, thr=0.05, cells=None):
    """For each grid cell: first frame its edge density rises above thr (an element landing there) and how many
    frames the rise took (entrance length). Returns {cell: (first_frame, rise_frames)} for cells that light up."""
    a = np.array(maps)  # frames x rows x cols
    out = {}
    for r in range(a.shape[1]):
        for c in range(a.shape[2]):
            v = a[:, r, c]
            if v.max() < thr * 2:
                continue
            on = np.where(v > thr)[0]
            if not len(on):
                continue
            f0 = int(on[0])
            peak = f0 + int(np.argmax(v[f0:f0 + 30]))
            out[(r, c)] = (f0, peak - f0)
    return out


def ssim(a, b):
    a = a.astype(np.float64); b = b.astype(np.float64)
    C1, C2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    mu_a, mu_b = cv2.GaussianBlur(a, (11, 11), 1.5), cv2.GaussianBlur(b, (11, 11), 1.5)
    va = cv2.GaussianBlur(a * a, (11, 11), 1.5) - mu_a ** 2
    vb = cv2.GaussianBlur(b * b, (11, 11), 1.5) - mu_b ** 2
    cov = cv2.GaussianBlur(a * b, (11, 11), 1.5) - mu_a * mu_b
    m = ((2 * mu_a * mu_b + C1) * (2 * cov + C2)) / ((mu_a ** 2 + mu_b ** 2 + C1) * (va + vb + C2))
    return float(m.mean())


def parse_boxes(spec):
    """'x0,y0,x1,y1[@t0-t1];...' (fractions of the frame, optional time range in seconds of the window)."""
    out = []
    for b in (spec or "").split(";"):
        b = b.strip()
        if not b:
            continue
        xy, _, tr = b.partition("@")
        t0, t1 = (float(v) for v in tr.split("-")) if tr else (0.0, 1e9)
        out.append(tuple(float(v) for v in xy.split(",")) + (t0, t1))
    return out


def content_mask(shape, boxes, t=None):
    """True inside the user's own content regions (screenshots, B-roll windows) that are active at time t."""
    H, W = shape[:2]
    m = np.zeros((H, W), bool)
    for bx in boxes or []:
        x0, y0, x1, y1 = bx[:4]
        t0, t1 = (bx[4], bx[5]) if len(bx) > 4 else (0, 1e9)
        if t is not None and not (t0 <= t < t1):
            continue
        m[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = True
    return m


def analyze(path, start=0.0, dur=None, fps=30, content=None):
    """Per-frame signals + shots for one video (or a window of it)."""
    prev_h = None; prev = None
    motion, gmotion, histc, faces, lum, maps, keep = [], [], [], [], [], [], {}
    for i, f in frames(path, start, dur, fps):
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([hsv], [0, 1], None, [24, 16], [0, 180, 0, 256]); cv2.normalize(hist, hist)
        histc.append(1.0 if prev_h is None else float(cv2.compareHist(prev_h, hist, cv2.HISTCMP_CORREL)))
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
        motion.append(0.0 if prev is None else float(np.abs(g - prev).mean()))
        fb_last = next((x for x in reversed(faces) if x), None)
        pm = person_mask(g.shape, fb_last) | content_mask(g.shape, content, i / fps)
        gmotion.append(0.0 if prev is None else float(np.abs(g - prev)[~pm].mean()) if (~pm).any() else 0.0)
        lum.append(float(g.mean()))
        fb = face_box(f) if i % 5 == 0 else None
        faces.append(fb)
        lm = layout_map(f, fb or (faces[-6] if len(faces) > 5 else None))
        if content:
            lm[cv2.resize(content_mask(f.shape, content, i / fps).astype(np.uint8), (GRID[0], GRID[1]), interpolation=cv2.INTER_AREA) > 0] = 0
        maps.append(lm)
        keep[i] = f
        prev_h, prev = hist, g
    n = len(motion)
    # hard cuts: colour histogram drops sharply relative to its neighbours
    cuts = [i for i in range(1, n) if histc[i] < 0.55 and (i < 2 or histc[i - 1] > 0.75)]
    bounds = [0] + cuts + [n]
    shots = []
    for a, b in zip(bounds[:-1], bounds[1:]):
        if b - a < 1:
            continue
        idx = list(range(a, b))
        sidx = idx[:: max(1, len(idx) // 6)]
        sample = [keep[j] for j in sidx]
        fs = [faces[j] for j in idx if faces[j]]
        face = [round(float(np.median([x[k] for x in fs])), 3) for k in range(4)] if fs else None
        shots.append({"start": a, "end": b, "t0": round(a / fps, 3), "t1": round(b / fps, 3), "palette": palette(sample, faces=[face] * len(sample), excl=[content_mask(keep[j].shape, content, j / fps) for j in sidx] if content else None),
                      "luma": round(float(np.mean(lum[a:b])), 1), "face": face,
                      "layout": np.mean([maps[j] for j in idx], axis=0).round(3).tolist()})
    m = np.array(gmotion)  # graphics motion: the speaker masked out
    base = np.median(m) + 1e-6
    # graphic "actions": motion spikes that are not cuts (an element landing, a word popping, a wipe)
    cutset = {c + d for c in cuts for d in (-1, 0, 1)}
    actions = count_actions(m, 1.8 * base + 0.6, cutset)
    # longest hold: run of frames with almost no change
    still = m < 0.35 * base + 0.4
    run = best = 0
    for s in still:
        run = run + 1 if s else 0; best = max(best, run)
    return {"_maps": maps, "path": path, "fps": fps, "frames": n, "motion": [round(x, 3) for x in motion], "gmotion": [round(x, 3) for x in gmotion], "cuts": cuts, "shots": shots,
            "actions": actions, "actions_per_s": round(len(actions) / (n / fps), 2), "longest_hold_s": round(best / fps, 2),
            "_frames": keep}


def strip(path, out, t0, t1, every=1, fps=30, width=160, cols=15, label=True):
    """Contact sheet of every Nth frame between t0 and t1 with frame numbers burnt in (frame-exact timing work)."""
    ims = []
    for i, f in frames(path, t0, t1 - t0, fps, width):
        if i % every:
            continue
        f = f.copy()
        if label:
            cv2.rectangle(f, (0, 0), (44, 16), (0, 0, 0), -1)
            cv2.putText(f, str(i + int(round(t0 * fps))), (2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
        ims.append(f)
    if not ims:
        return
    h, w = ims[0].shape[:2]
    rows = math.ceil(len(ims) / cols)
    sheet = np.zeros((rows * h, cols * w, 3), np.uint8)
    for k, im in enumerate(ims):
        sheet[(k // cols) * h:(k // cols + 1) * h, (k % cols) * w:(k % cols + 1) * w] = im
    cv2.imwrite(out, sheet)
