#!/usr/bin/env python3
"""Measure a reference video (or a window of it) so the style can be written down as numbers, not vibes.

usage: analyze_ref.py REF.mp4 OUT_DIR [--start 0] [--dur 5] [--fps 30]

writes OUT_DIR/
  analysis.json   cuts, shots (palette, luma, face box, layout grid), actions/s, longest hold, motion curve
  strip_all.png   every frame of the window with frame numbers (read it like a film editor)
  shot_NN.png     first / middle / last frame of each shot at full size
  timeline.png    motion curve with cuts (red) and actions (yellow)
"""
import argparse, json, os
import cv2
import numpy as np
import vidlib as V

ap = argparse.ArgumentParser()
ap.add_argument("ref"); ap.add_argument("out")
ap.add_argument("--start", type=float, default=0.0); ap.add_argument("--dur", type=float, default=None)
ap.add_argument("--fps", type=int, default=30)
ap.add_argument("--content", default="", help="user-content boxes to ignore: x0,y0,x1,y1[@t0-t1] fractions/seconds; several separated by ;")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)

boxes = V.parse_boxes(a.content)
r = V.analyze(a.ref, a.start, a.dur, a.fps, boxes)
info = V.probe(a.ref)
dur = a.dur or (info["dur"] - a.start)

# full-size stills per shot
for s in r["shots"]:
    s["speaker"] = bool(s["face"])  # False = a layout without the speaker (page, full-screen B-roll)
for k, s in enumerate(r["shots"]):
    mids = [s["start"], (s["start"] + s["end"]) // 2, max(s["start"], s["end"] - 1)]
    ims = []
    for m in mids:
        t = a.start + m / a.fps
        for _, f in V.frames(a.ref, t, 1 / a.fps, a.fps, 540):
            ims.append(f); break
    if ims:
        cv2.imwrite(os.path.join(a.out, f"shot_{k:02d}.png"), np.hstack(ims))

V.strip(a.ref, os.path.join(a.out, "strip_all.png"), a.start, a.start + dur, every=1, fps=a.fps)

# timeline graph
m = np.array(r["motion"]); W, H = max(600, len(m) * 4), 220
g = np.full((H, W, 3), 20, np.uint8)
mx = m.max() + 1e-6
for i in range(1, len(m)):
    cv2.line(g, (int((i - 1) * W / len(m)), int(H - 20 - m[i - 1] / mx * (H - 40))), (int(i * W / len(m)), int(H - 20 - m[i] / mx * (H - 40))), (230, 230, 230), 1)
for c in r["cuts"]:
    x = int(c * W / len(m)); cv2.line(g, (x, 0), (x, H), (60, 60, 255), 2)
for c in r["actions"]:
    x = int(c * W / len(m)); cv2.circle(g, (x, H - 10), 3, (0, 220, 255), -1)
for s in range(int(dur) + 1):
    x = int(s * a.fps * W / len(m)); cv2.putText(g, f"{s}s", (x + 2, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (160, 160, 160), 1)
cv2.imwrite(os.path.join(a.out, "timeline.png"), g)

r.pop("_frames"); r.pop("_maps")
r["window"] = {"start": a.start, "dur": dur}
r["source"] = info
json.dump(r, open(os.path.join(a.out, "analysis.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps({"frames": r["frames"], "cuts": r["cuts"], "shots": [(s["t0"], s["t1"], s["palette"][0]["hex"], s["face"]) for s in r["shots"]],
                  "actions_per_s": r["actions_per_s"], "longest_hold_s": r["longest_hold_s"]}, ensure_ascii=False))
