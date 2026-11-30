---
name: depth-3d
description: Turn 2D video into stereo 3D (Side-by-Side, Top-Bottom, red-cyan anaglyph, VR180) or export depth maps for 2.5D parallax and "pops out of the frame" shots - locally on CPU, no GPU or cloud. Use when a video production asks for 3D, VR, anaglyph, depth, parallax or subject/background separation.
---

# Depth and stereo 3D (CPU)

There is no GPU here or on the user's PC. This skill runs iw3 (nunif, MIT) on CPU with Video Depth Anything Small (Apache-2.0).
First use runs `setup.sh`: venv + PyTorch CPU + pinned source in `~/.local/share/depth3d` (~1.5 GB, ~1 min). Tell the user before that first run.

Run: `bash iw3.sh -i IN.mp4 -o OUT.mp4 [format] [--start-time mm:ss --end-time mm:ss]` (any other iw3 flag passes through).

| Format | Flag | For |
|---|---|---|
| Full Side-by-Side | (default) | VR headsets, XREAL glasses, 3D TVs |
| Half SBS | `--half-sbs` | Same, keeps the original frame size |
| Top-Bottom | `--tb` / `--half-tb` | VR players that want over-under |
| Anaglyph red-cyan | `--anaglyph dubois` | Any screen + red-cyan glasses |
| VR180 | `--vr180` | Headsets, VR180 players |
| Depth maps only | `--export --export-depth-only` | 2.5D parallax or subject cut-out in the 2D edit |

## Rules for productions

- **3D is an extra deliverable.** Never replace the 2D master for Reels/TikTok. Keep the 2D file and name the 3D one `<name>_3d_<format>.mp4`.
- **Convert only the scenes that gain from depth:** product or food with a clear subject, real footage with layers, camera moves. Skip text cards and flat graphics: the depth model only lifts the logo, and the text stays flat.
- **The "comes out of the screen" and parallax looks for Reels are 2D effects.** Make them from the depth maps (`--export`) in the edit, not from stereo output.
- **Cut the scene out first** (`ffmpeg -ss A -to B -i IN -c:v libx264 -crf 16 scene.mp4`), then convert it. `--start-time` snaps to keyframes and can include extra frames.
- **Speed:** about 1 s per 1080x1920 frame, plus ~30 s model load. That is ~2 min for a 3 s scene at 30 fps. Run long jobs in the background. To go faster: `--max-fps 24` or `--resolution 392`.
- **QC before delivery:** view the middle and edges of each scene. Look for flicker (try `--ema-decay 0.95`), doubled edges around the subject (`--edge-dilation 4`), and depth that is too strong (`--divergence 1.5`, default 2.0).
- **Licenses:** only VDA_S / Any_V2_S / DA3 Small-Base-MonoLarge are commercial-safe (Apache-2.0). Never use the B/L/Giant variants of V2 or VDA, DA3-Large/Giant, Depth Pro, Distill-Any B/L or StereoCrafter: they are non-commercial or unclear.
