# Example: 5 seconds in the "editorial" style

Reference grammar (0–5 s, 30 fps): room + top serif line (frames 0–6) · hard cut to the speaker cut out on a
forest-green page (7) · a display serif word ghosting in letter by letter BEHIND the head (8–15) · two heavy-sans
lines rising out of masks, the oldest line replaced first, a running timecode under them (20–61) · an italic line,
cream then one gold word (62–85) · hard cut back to the room · two app-style tiles pop at the top and get a
hand-drawn mark (93–133) · a caption slip at 70.7 % height the whole time, words switching sage → cream.

`Editorial5s.tsx` applies that grammar to another speaker's clip, with triggers moved to his words.
Assets it expects in `public/cmp03/`: `src.mp4` (the 5 s footage, 30 fps), `matte.webm` (the cut-out),
the theme fonts (Instrument Serif, Inter Tight 900/600, JetBrains Mono) and sound effects (key, slide, thud, tick,
swish, ding, shutter, click). Rename the folder and the paths for your project.
