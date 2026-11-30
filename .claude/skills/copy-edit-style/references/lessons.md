# Lessons (one line each, newest last)

- The style lives in counts and frames: "letters 1.5 frames apart, semi-transparent for one frame", "2 heavy lines, the oldest replaced first", "one gold word per composition". Write those down before building.
- Speech drives timing. Keep the reference's ORDER and COUNTS, let the user's words move the frames.
- A natural cut in the user's footage near a reference cut: use it, even if it is a few frames off.
- Measure fonts with font_match.py; Inter Tight 900 beat Arial Black (0.85 vs 0.79) on a "heavy sans" that looked like Arial Black by eye.
- The footage decides framing: if the user's face is bigger and the shot can't be shrunk without uncovering the canvas, keep it and state it. The compare's "framing" fail is then expected.
- Avatar renders (HeyGen etc.) are often 25 fps: convert to 30 before cutting on frames.
- OffthreadVideo inside a conditionally mounted layer uses the absolute frame. Symptom: the speaker freezes for the last seconds. Fix: Sequence + startFrom, or no startFrom.
- Carousels/thumbnails of short clips freeze unless looped (LoopClip).
- Descenders peek out under a mask after a line "leaves": unmount at the end of the exit.
- Graphics metrics must mask the speaker, or a waving hand counts as an "action" and a plaid shirt as "layout".
- (blind test, headline style) The compare loop must not punish the user's own content: pass --content-* boxes for screenshots/B-roll; the speaker is masked automatically. Before this, a dark terminal in a window "failed" palette, layout and SSIM forever.
- Count graphic events with ONE threshold (from the reference): a clean synthetic page counts every tiny fade otherwise, and a gradual 7-frame wipe must count once (runs, not peaks).
- Some beats are not spoken (title cards, bands, windows): keep their reference frames. Mark every beat `word` or `fixed`.
- Google Fonts are variable: font_match.py --wght, or you only ever test Regular. Text inside a coloured band: --ink.
- Words, not letters, for Hebrew animation; mirror reading-direction moves only.
- sfx_onsets.py: on the editorial reference the high-band peaks landed on the heavy-line rise (f21), the italic (f63) and the second app tile (f122): the sound map is recoverable without listening.
