# SkillTest2 — "headline" style (Video-97418, 0–5 s) on avatar.mp4 (0–5 s)

Scope: ref 0–5 s (720x1280 @30, scale x1.5). Footage avatar.mp4 0–5 s (1080x1920 @30, no audio track; audio = vo.mp3). Fidelity: grammar. Output 1080x1920 @30, 150 frames.

## Beat table (reference, canvas px)

| # | frames | element | layer | x,y,w,h | font/size | colour | enter | hold | exit | sound |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0–59 | paper bg (palm shadow) | back | full | – | #e3e9ec (#f0eeed centre, #d7e5eb edges) | – | – | hard cut 60 | – |
| 2 | 0–59 | speaker: room in rounded card + cut-out head above it | front of bg | card 80–1000, top 1340, r≈60; face centre (0.504,0.757) h 0.235 | – | – | present | – | cut 60 | – |
| 3 | 1,3,6,8 | title words "Remove/Your/TV's/Ads" | over bg | centred, cap 228–289 (≈68 px) | Inter 800 (IoU .736) | #111316 | word ghost ~0.35 → solid in 2 f | to 59 | cut | – |
| 4 | 5–9 | blue band wipe L→R | – | 132–947 × 321–450 | – | #0083fc | width grows 4 f | | cut | – |
| 5 | 9,12,15 | band words "With/Claude/Code" | in band | centred | heavy italic serif ≈100 px | white | ghost→solid | | cut | – |
| 6 | 1–5 | window with real screenshot | – | 116–964 × 472–930, r≈18, 4 px blue border | – | border #3b8cff | ghost/blur 1–4, solid 5 | | cut | – |
| 7 | 23 | inner image cut (screenshot 1 → 2) | in window | – | – | – | hard | | | – |
| 8 | all | captions ≤3 words, group centred as a whole, next word fades in ~4 f | – | centre y≈1003 (A) / 1350 (B) | grotesk bold ≈72 px | #1a1a1a (A) / #f5f5f5 (B), emphasis = blue italic serif | per word | | group replaced | – |
| 9 | 60 | HARD CUT to dark page: blurred dark copy of screenshot, no speaker | – | – | – | #040611 | cut | | | ? (not heard) |
| 10 | 60–66 | big browser window | – | 30–1050 × 100–1270 | – | white, blue glow | | | | |
| 11 | 67–74 | scroll + shrink with motion blur, window → 100–985 × 210–1230 | – | | | | 7 f | | | |
| 12 | 75–106 | slow push-in on the image | | | | | | | | |
| 13 | 107–112 | zoom-out/scroll with blur, then hold to 149 | | | | | | | | |

## Mapping to the user's words (vo_words.json)

| ref beat | ref f | user word (t) | copy f |
|---|---|---|---|
| title words ×4 | 1,3,6,8 | (headline, not spoken) "מעתיקים כל סגנון עריכה" | 1,3,6,8 |
| band ×3 | 9,12,15 | "עם קלוד קוד" | 9,12,15 |
| inner cut | 23 | עכשיו/להעתיק (0.8 s) | 24 |
| cut to dark | 60 | עריכת (2.02 s) | 60 |
| scroll/shrink | 67–74 | וידאו (2.4 s) | 72–79 |
| zoom out | 107–112 | סרטונים (3.84 s) | 115–121 |
| emphasis words | bloatware / internet | וידאו / סרטונים | 72 / 115 |

## Deviations
- Speaker size: framing per face_frame.py (left 42 top 847 988x1757). Avatar wears no hoodie; room is light grey.
- Screenshot content: terminal frames from car2.mp4 (dark), reference shows photo/tweet (light) -> palette of shot B differs.
- Hebrew: no italic; emphasis = Frank Ruhl Libre 900 blue, band = Frank Ruhl Libre 900 white.
- Palm-shadow texture of the page: approximated with gradient + noise.
- SFX: not measured (no listening tool); none added except the VO.
