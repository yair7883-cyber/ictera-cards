#!/usr/bin/env python3
"""Where are the sound effects? Lists sharp transients in the reference audio (clicks, whooshes, pops, thuds) so each
visual event can get its sound on the right frame, without listening.

usage: sfx_onsets.py REF.mp4 [--start 0] [--dur 5] [--fps 30] [--top 30]
Prints frame · time · strength · band (low = thud/boom, mid = click/pop/voice, high = tick/whoosh/swish).
Speech also makes onsets: SFX usually show up as HIGH-band peaks or peaks between words. Cross-check with the
frame strip: a peak on the frame where something lands is that element's sound."""
import argparse, subprocess
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("ref"); ap.add_argument("--start", type=float, default=0); ap.add_argument("--dur", type=float, default=None)
ap.add_argument("--fps", type=int, default=30); ap.add_argument("--top", type=int, default=30); a = ap.parse_args()
sr = 22050
cmd = ["ffmpeg", "-v", "error", "-ss", str(a.start), "-i", a.ref] + (["-t", str(a.dur)] if a.dur else []) + ["-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
if not len(x):
    raise SystemExit("no audio track")
hop, win = sr // a.fps, 2048
frames = [x[i:i + win] * np.hanning(win) for i in range(0, len(x) - win, hop)]
S = np.abs(np.fft.rfft(np.array(frames), axis=1))
fq = np.fft.rfftfreq(win, 1 / sr)
bands = {"low": (20, 200), "mid": (200, 3000), "high": (3000, 11000)}
flux = {}
for k, (lo, hi) in bands.items():
    sb = np.log1p(S[:, (fq >= lo) & (fq < hi)])
    flux[k] = np.maximum(0, np.diff(sb, axis=0)).sum(axis=1)
tot = sum(flux.values()); tot = (tot - np.median(tot)) / (np.std(tot) + 1e-9)
peaks = [i for i in range(1, len(tot) - 1) if tot[i] > 1.5 and tot[i] >= tot[i - 1] and tot[i] >= tot[i + 1]]
peaks = sorted(peaks, key=lambda i: -tot[i])[: a.top]
print("frame  time    strength  band")
for i in sorted(peaks):
    band = max(bands, key=lambda k: flux[k][i] / (flux[k].mean() + 1e-9))
    f = i + 1 + int(round(a.start * a.fps))
    print(f"{f:5d}  {f / a.fps:6.2f}s  {tot[i]:6.1f}    {band}")
