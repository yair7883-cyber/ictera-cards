---
name: copy-edit-style
description: Copy the editing style of any short-form video (Reel, TikTok, Short) onto the user's own footage or avatar, then prove it with a frame-by-frame, pixel-level comparison loop until it matches. Use when the user shares a reference video or link and says "edit mine like this", "copy this editing style", "same edit as @creator", "make it look like this reel", "העתק את העריכה", "תערוך כמו", or wants a side-by-side of reference vs their version. Builds the edit in Remotion (React) from measured numbers: cuts, layouts, fonts, colours, positions, animation frames and sound events.
---

# copy-edit-style

Rebuild the **editing** of a reference video on different footage: the same layouts, cuts, type, colours, motion grammar and sound rhythm, driven by the user's own words. The deliverable is a rendered MP4 plus evidence (a compare report and side-by-side sheets), never "looks about right".

Copied: structure, cut points, framing, typography, colour, positions and sizes, how each element enters / holds / leaves (frame-exact), density of actions, sound events.
Not copied: the other creator's footage, face, voice, logo, screenshots or words. The user's content goes into the style. Reference files stay private (analysis only).

## 0. Scope

Work folder: `copy/<name>/` **in the user's project root** (next to the Remotion project or inside it). Write `copy/<name>/spec.md` first (template: `references/beat-table.md`):

- **Reference**: file or URL + exact window ("0–5 s", "the hook"). One creator per style; if there are 2–3 videos of them, analyse all: a rule is a rule only if it repeats.
- **Footage**: the user's clip / avatar render / screen recordings / screenshots, and **where the audio is** (inside the clip, or a separate voice file — avatar renders often have none).
- **Words**: a transcript with word timestamps if the user already has one (whisper json, srt), else you will transcribe.
- **Fidelity**: `grammar` (default: same moves, layouts, rhythm; timing follows the user's speech; the user's own screenshots/B-roll may differ) or `pixel` (same positions, sizes, colours within thresholds; for side-by-side reveals).
- **Output**: canvas (1080×1920 for Reels), fps (30), length.

Ask only when two readings lead to different work.

## 1. Setup (once)

```bash
pip install numpy opencv-python pillow fonttools brotli
brew install ffmpeg yt-dlp            # or apt; yt-dlp only for links
npx create-video@latest               # only if there is no Remotion project yet (blank template)
```
`<skill>` = this folder. Run scripts as `cd <skill>/scripts && python3 <name>.py ...` (they import `vidlib.py`).
Transcription if needed: `pip install openai-whisper` (or `mlx-whisper` on Apple Silicon), word timestamps on.
Remotion copies `public/` on every render: keep only this copy's assets in `public/<name>/` and delete big unused files, or renders get slow.

## 2. Measure the reference (numbers first)

```bash
python3 analyze_ref.py ref.mp4 copy/<name>/ref --start 0 --dur 5
python3 sfx_onsets.py ref.mp4 --start 0 --dur 5          # where the sound effects are, by frame
```
`analysis.json` (cuts, shots with palette / luma / face box / `speaker` true|false / layout grid, actions per second, longest hold, motion curve), `strip_all.png` (EVERY frame with its number), `shot_NN.png` (first/mid/last, full size), `timeline.png`.

Read `strip_all.png` like an editor and fill the **beat table**, one row per visual event, frame-exact:
`frame · element · layer (behind/in front of the speaker) · x,y,w,h in canvas px · font/size/tracking · colour · enter (frames, easing) · hold · exit · sound · trigger`.

- **trigger** is either `word` (the element appears when a word is said: it moves with the user's speech) or `fixed` (title cards, bands, windows, page builds that are not spoken: keep the reference's frame numbers). Mark every row.
- Convert units: px_out = px_ref × (canvas_w / ref_w). Measure on full-size stills (crop/zoom with PIL): cap height, margins, line spacing, box padding, radii.
- **Colours**: sample hex from flat areas of `shot_NN.png` (page, ink, accent, band). Never eyeball.
- **Fonts**: crop one line, then
  `python3 font_match.py crop.png "EXACT TEXT" A.ttf B.ttf ... [--wght 500,700,900] [--ink #ffffff | --invert] [--index N for .ttc]`.
  Test 4–8 Google Fonts candidates of the same class, with `--wght` (Google files are variable; without it you test only Regular). Text inside a coloured band: `--ink <text colour>`. ≥ 0.8 = match.
- **Motion**: count frames between states in the strip (a word "semi → solid" in 2 frames, a line rising in 6, a band wiping in 7, a strike drawing in 4). Note staggers. Entrances are where copies go wrong: measure each one.
- **Sound**: `sfx_onsets.py` lists transients (low = thud/boom, mid = click/pop, high = tick/whoosh). A peak on the frame where an element lands is that element's sound. One sound per visual event.
- **User content regions**: note the boxes that hold content the user will replace (the screenshot inside a window, full-frame B-roll). You will pass them to compare.py so they are judged as boxes, not pixels.

## 3. Prepare the footage

1. Normalise every clip to the output fps first (`ffmpeg -i in.mp4 -vf fps=30 out.mp4`); avatar renders are often 25 fps.
2. Words: use the user's timings if given; else transcribe. Choose the footage window whose shots fit the reference's (a natural cut near a reference cut is gold).
3. **Framing**: `python3 face_frame.py ref.mp4 <t> footage.mp4 <t>` → left/top/width/height for the footage layer so the face centre and size match. If the reference itself doesn't fill the canvas with footage (speaker in a card, cut-out on a page) the "does not cover" note is expected. If the user's footage can't be placed like that without uncovering the canvas, choose the closest framing that works and write it under Deviations.
4. **Matte** (text behind the head, speaker cut out, head breaking out of a card). Check first whether one already exists for this footage (same frame count and fps). Else: macOS `swiftc -O scripts/matte_mac.swift -o seg && ./seg frames/ masks/` (Apple Vision); elsewhere `pip install rembg` or `npx hyperframes remove-background`. Merge to a transparent VP9 webm:
   `ffmpeg -framerate 30 -i frames/%04d.png -framerate 30 -i masks/%04d.png -filter_complex "[1:v]format=gray,tmix=frames=3,gblur=sigma=1.6,curves=all='0/0 0.35/0 0.65/1 1/1'[m];[0:v][m]alphamerge,format=yuva420p" -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 6M -auto-alt-ref 0 matte.webm`
   Verify alignment: overlay one matte frame on the same footage frame.
5. **The user's screenshots / B-roll** for window layouts: real images only (their product, their screen, their site). Crop to the reference window's aspect ratio. Match brightness class when possible (a white tweet in the reference → prefer a light screenshot): it changes how the layout reads.
6. Audio: if the voice is a separate file, add it as its own `<Audio>`; if it is inside the clip, play the clip's audio once (mute every other copy of the clip).

## 4. Map the beats to the user's words

Second table: reference beat → trigger (`fixed` frame, or the user's word + timestamp) → output frame. Keep the reference's ORDER and COUNTS (e.g. 2 heavy lines, the oldest replaced first; 1 gold word per composition; ≤ 4 words per caption). Only `word` beats move.

## 5. Build (Remotion)

Copy `template/StyleKit.tsx` into the project (`src/StyleKit.tsx`). It holds the moves most edits are made of:
`LetterGhost` (Latin letters one by one) · `WordGhost` (words, use for Hebrew/Arabic; `reserve` keeps space) · `MaskRise` · `HighlightBand` (wipes in, hugs its text) · `WindowFrame` (window + real screenshot, blur-in) · `ScrollZoom` (motion-blurred scroll) · `CardSpeaker` (speaker in a card, head over the edge) · `BlurBackdrop` · `Captions` · `DrawMark` · `Timecode` · `Footage` · `LoopClip` · `Sfx` · `useFonts`.
Two complete examples to read first: `template/example-editorial/` (huge serif behind the head, cut-out on a page) and `template/example-headline/` (title + band + window + speaker card; built blind by following this skill, with its real `spec.md`).

- One composition per copy (`src/<name>/`, register it in `src/Root.tsx`), canvas and fps from the spec, every number from the beat table as a named constant. Assets in `public/<name>/`.
- Hard cuts are hard. Entrances: ease-out cubic unless the strip shows overshoot (then a spring).
- **RTL (Hebrew/Arabic)**: set `dir="rtl"`; mirror direction-based motion that follows reading (wipes, underlines, typewriters run right→left); do NOT mirror camera moves, scrolls or physical motion. Never split RTL words into letters (shaping breaks): animate words. No fake italics (no slant/skew): use weight, colour or a box for the reference's italic accent. A Latin brand name inside a Hebrew line stays Latin (wrap it in `<bdi>`). Give absolutely positioned elements explicit `left/top`; use `marginInlineEnd` between word spans.
- Pitfalls that cost a full re-render:
  - `OffthreadVideo` in a layer mounted later still reads the ABSOLUTE frame: wrap in `<Sequence from={cut}>` + `startFrom`, or omit `startFrom` if the source is aligned to the timeline (symptom: the speaker freezes after a cut).
  - Short clips freeze on their last frame: `LoopClip`.
  - A line that leaves upward out of a mask still shows descenders (J, g, y): unmount when the exit ends.
  - Text overflowing its box: measure the widest line at the chosen size; shrink size/tracking, never clip.
- Render: `npx remotion render src/index.ts <Comp> out/<name>.mp4 --codec=h264 --crf=16`.

## 6. The check loop (do not skip)

```bash
python3 compare.py ref.mp4 out/<name>.mp4 copy/<name>/round1 --dur 5 \
  --pairs 15:16,45:34,80:55 \
  --content-ref "0.11,0.25,0.89,0.48@0-2" --content-copy "0.11,0.25,0.89,0.48@0-2"
```
`--pairs` = reference frame : copy frame of the same beat. `--content-*` = boxes (0..1 of the frame, optional `@t0-t1` seconds) holding user content that may differ; the speaker is masked automatically.

**Gate checks** (judge the EDIT; must pass): cuts (±4 f) · rhythm (graphic events/s ±35 %, one shared threshold; longest hold ±0.5 s) · motion (DTW-aligned curve correlation ≥ 0.55) · timeline (per shot: elements land in the same order, ρ ≥ 0.5, and entrances take the same time, median ±3 f) · page (designed page colour ΔE ≤ 12) · framing (face centre ±6 %, height ±20 %).
**Report checks** (gate only with `--mode pixel`): palette outside speaker+content · layout IoU on a 9×16 grid · SSIM per pair with heatmaps.

Loop: read `report.md`, open `strips.png` (reference row over copy row), `timeline_cmp.png` (white = reference, blue = copy, red = cuts) and every `sbs_NN.png`; fix the biggest miss; re-render; run into `round2`, `round3`… Stop when the gate passes, or after 5 rounds. A gate fail caused by the user's speech or footage (a cut that must move, a face that is bigger) is allowed only if written under Deviations with the reason.

**Numbers catch drift, eyes catch taste.** After the gate passes, look at 6 full-size frame pairs: same weight of type? same breathing room? same "expensive" feeling? Fix what the metrics can't see.

## 7. Deliver

- `out/<name>.mp4` + a loudness-normalised master (`ffmpeg -af loudnorm=I=-14:TP=-1.5:LRA=11`).
- Optional side-by-side: reference on one side, copy on the other, same height, the copy's audio. (The reference is someone else's work: show it only with the user's decision and credit, or keep the comparison private.)
- `copy/<name>/spec.md` (scope, beat table, mapping, deviations) + the last `report.md`.
- Say plainly: what matched by the numbers, what was judged by eye, what still differs and why.

## Lessons

`references/lessons.md`. Add one line every time something cost a re-render or a check misled you.
