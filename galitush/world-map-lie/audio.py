# Builds the music bed (synthesized, no licensing issues) and the full mix command for the World Map Lie video.
# Usage: audio.py <g3 dir> <timeline.json> <sfx dir>   -> writes music.wav and mix.sh
import json, sys, numpy as np, wave
G, TL, SFX = sys.argv[1:4]
T = json.load(open(TL)); SR = 48000; N = int(T["end"] * SR)
t = np.arange(N) / SR

def note(f): return 440 * 2 ** ((f - 69) / 12)
def env(a, b, fade=1.5):  # smooth gate from a to b
    return np.clip((t - a) / fade, 0, 1) * np.clip((b - t) / fade, 0, 1)
def pad(midis, a, b, amp, fade=1.5):
    out = np.zeros(N)
    for m in midis:
        for det in (-0.12, 0.0, 0.11):  # slight detune = soft chorus
            f = note(m + det)
            out += np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t + 1)
    return out / (len(midis) * 3) * env(a, b, fade) * amp

rev = T["reveal"]; gap = rev - 0.35
m = np.zeros(N)
# chords: Am -> F -> G -> Am (rising) -> silence -> C major resolve
m += pad([45, 52, 60, 64], 0.0, T["globe_in"] + 0.8, 0.10 + 0.10 * np.clip(t / 8, 0, 1), 2.0)
m += pad([41, 48, 57, 60], T["globe_in"], T["il"] + 0.8, 0.22, 1.2)
m += pad([43, 50, 59, 62], T["il"], T["dive0"] + 0.8, 0.26, 1.0)
m += pad([45, 52, 60, 64, 69], T["dive0"], gap + 0.05, 0.30, 0.8)
m += pad([36, 43, 52, 55, 60, 64], rev, T["end"] + 3, 0.34, 0.05) * np.exp(-np.clip(t - rev, 0, None) / 2.2)
# soft pulse (92 BPM) from the globe, stronger on the dive
beat = 60 / 92; pulse = np.zeros(N)
for bt in np.arange(T["globe_in"], gap - 0.05, beat):
    i = int(bt * SR); n = int(0.35 * SR); k = np.arange(n) / SR
    f = 55 + 70 * np.exp(-k * 30)
    hit = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * 9)
    lvl = 0.18 if bt < T["dive0"] else 0.32
    pulse[i:i + n] += hit[:N - i] * lvl
m += pulse
m[int(gap * SR):int(rev * SR)] = 0  # the 0.35 s silence before the reveal
m = np.tanh(m * 1.2) * 0.8
st = np.stack([m, m], 1)
with wave.open(f"{G}/music.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())

# sound effects: one per visible event
fx = [("whoosh.mp3", T["move0"], 0.5), *[("click-soft.mp3", T["x14"] + i * 0.08, 0.35) for i in range(0, 12, 2)],
      ("whoosh-cinematic.mp3", T["globe_in"] - 0.3, 0.45), ("ping.mp3", T["equator"], 0.35), ("pop.mp3", T["il"], 0.5),
      ("whoosh.mp3", T["dive0"], 0.6), ("riser.mp3", gap - 6.0, 0.35), ("impact-bass-1.mp3", rev, 0.9), ("sparkle.mp3", rev + 0.4, 0.4)]
inputs = [f"-i {G}/video.mp4", f"-i {G}/music.wav"] + [f"-i {G}/vof/l{i}.wav" for i in range(6)] + [f"-i {SFX}/{f}" for f, _, _ in fx]
parts, labels = [], []
for i, st in enumerate(T["vo"]):
    parts.append(f"[{2 + i}:a]adelay={int(st * 1000)}:all=1,volume=1.0[v{i}]"); labels.append(f"[v{i}]")
parts.append("".join(labels) + f"amix=inputs=6:normalize=0,aformat=channel_layouts=stereo,asplit=2[vo][key]")
fl = []
for j, (f, st, vol) in enumerate(fx):
    a = f"atrim=end={max(0.1, rev - 0.35 - st):.2f}," if f == "riser.mp3" else ""
    parts.append(f"[{8 + j}:a]{a}adelay={int(max(st, 0) * 1000)}:all=1,volume={vol}[f{j}]"); fl.append(f"[f{j}]")
parts.append(f"[key]apad[keyp]");parts.append(f"[1:a][keyp]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[duck]")
parts.append(f"[vo][duck]{''.join(fl)}amix=inputs={2 + len(fx)}:normalize=0:duration=longest,atrim=end={T['end']},loudnorm=I=-14:TP=-1.5:LRA=11[a]")
open(f"{G}/mix.sh", "w").write("ffmpeg -v error -y " + " ".join(inputs) + ' -filter_complex "' + ";".join(parts) +
                               f'" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$1"\n')
print("ok", len(fx), "sfx")
