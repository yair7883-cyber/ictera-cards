#!/usr/bin/env python3
"""Where should the footage sit so the speaker is framed like the reference?
usage: face_frame.py REF.mp4 REF_T  FOOTAGE.mp4 FOOT_T  [--canvas 1080x1920]
Prints the median face box of each (in a 1 s window from each time) and the CSS transform for the footage layer:
  left/top/width/height in canvas pixels so the face centre and face height match the reference."""
import argparse, numpy as np, vidlib as V
ap = argparse.ArgumentParser(); ap.add_argument("ref"); ap.add_argument("rt", type=float); ap.add_argument("foot"); ap.add_argument("ft", type=float)
ap.add_argument("--canvas", default="1080x1920"); a = ap.parse_args()
CW, CH = map(int, a.canvas.split("x"))
def med(path, t):
    fs = [V.face_box(f) for i, f in V.frames(path, t, 1.0, 10, 360)]
    fs = [f for f in fs if f]
    return np.median(np.array(fs), axis=0) if fs else None
r, f = med(a.ref, a.rt), med(a.foot, a.ft)
info = V.probe(a.foot)
if r is None or f is None:
    raise SystemExit(f"no face found: ref={r is not None} footage={f is not None}")
# footage drawn at width Wd: its face height in canvas px = f[3]*Hd ; want = r[3]*CH
Hd = r[3] * CH / f[3]; Wd = Hd * info["w"] / info["h"]
left = r[0] * CW - f[0] * Wd; top = r[1] * CH - f[1] * Hd
print(f"reference face: centre ({r[0]:.3f}, {r[1]:.3f}) height {r[3]:.3f} of frame")
print(f"footage  face: centre ({f[0]:.3f}, {f[1]:.3f}) height {f[3]:.3f} of frame")
print(f"footage layer → left {left:.0f}px top {top:.0f}px width {Wd:.0f}px height {Hd:.0f}px  (canvas {CW}x{CH})")
if left > 0 or top > 0 or left + Wd < CW or top + Hd < CH:
    print("note: the footage does not cover the whole canvas at this size; fill the gap (page colour, blurred copy) or accept a closer framing and say so")
