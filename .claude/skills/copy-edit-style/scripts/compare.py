#!/usr/bin/env python3
"""The check loop: compare the copy with the reference and say, in numbers, what is still different.

usage: compare.py REF.mp4 COPY.mp4 OUT_DIR [--ref-start 0] [--copy-start 0] [--dur 5]
                  [--pairs 15:12,45:40]           reference_frame:copy_frame for the same beat (from the mapping table)
                  [--content-ref "x0,y0,x1,y1;..."] [--content-copy "..."]
                                                   boxes (0..1 fractions) holding CONTENT that is allowed to differ:
                                                   the screenshot inside a window, full-frame B-roll, a product photo.
                                                   The speaker is masked automatically.
                  [--mode grammar|pixel] [--cut-tol 4]

GATE checks (must pass in both modes) – they judge the EDIT:
  cuts      every reference cut has a copy cut within --cut-tol frames
  rhythm    graphic events/s within ±35 % (one shared threshold for both videos; a wipe counts once), longest hold ±0.5 s
  motion    motion curves (DTW-aligned) correlate ≥ 0.55
  timeline  per shot: elements land in the same order (rank corr ≥ 0.5) and entrances take the same time (median ±3 f)
  page      designed pages (one flat colour ≥ 60 % of the reference outside speaker+content): page colour ΔE ≤ 12
  framing   face centre within 6 %, face height within 20 % (shots where both have a face)
REPORT checks (gate only in --mode pixel; in grammar mode they are shown so you can judge):
  palette   top colours outside speaker+content, mean ΔE
  layout    graphics cells on a 9×16 grid, IoU ≥ 0.45
  pixels    SSIM of the graphics layer per --pairs pair ≥ 0.55, plus heatmaps sbs_NN.png
writes report.md / report.json / sbs_NN.png / strips.png / timeline_cmp.png. exit 0 = all gate checks pass.
"""
import argparse, json, os, sys
import cv2
import numpy as np
import vidlib as V

ap = argparse.ArgumentParser()
ap.add_argument("ref"); ap.add_argument("copy"); ap.add_argument("out")
ap.add_argument("--ref-start", type=float, default=0); ap.add_argument("--copy-start", type=float, default=0)
ap.add_argument("--dur", type=float, default=None); ap.add_argument("--pairs", default="")
ap.add_argument("--content-ref", default=""); ap.add_argument("--content-copy", default="")
ap.add_argument("--mode", choices=["grammar", "pixel"], default="grammar"); ap.add_argument("--cut-tol", type=int, default=4)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
CR, CC = V.parse_boxes(a.content_ref), V.parse_boxes(a.content_copy)

R = V.analyze(a.ref, a.ref_start, a.dur, 30, CR)
C = V.analyze(a.copy, a.copy_start, a.dur, 30, CC)
res = []


def add(name, ok, detail, fix="", gate=True):
    res.append({"check": name, "pass": bool(ok), "gate": gate, "detail": detail, "fix": fix})


# cuts
rc, cc = R["cuts"], C["cuts"]
miss = [c for c in rc if not any(abs(c - d) <= a.cut_tol for d in cc)]
extra = [d for d in cc if not any(abs(c - d) <= a.cut_tol for c in rc)]
add("cuts", not miss and not extra, f"ref {rc} · copy {cc} · missing {miss} · extra {extra}",
    "move/add/remove hard cuts. A shift forced by the user's speech or footage is allowed: write it under Deviations in spec.md")

# rhythm with ONE threshold (from the reference) so a clean synthetic page isn't counted against a grainy one
rg, cg = np.array(R["gmotion"]), np.array(C["gmotion"])
thr = max(1.5, 1.8 * float(np.median(rg)) + 0.6)
cut_r = {x + d for x in rc for d in (-1, 0, 1)}; cut_c = {x + d for x in cc for d in (-1, 0, 1)}
ra, ca = len(V.count_actions(rg, thr, cut_r)) / (len(rg) / 30), len(V.count_actions(cg, thr, cut_c)) / (len(cg) / 30)
ok_a = abs(ca - ra) / max(ra, 0.3) <= 0.35
ok_h = abs(C["longest_hold_s"] - R["longest_hold_s"]) <= 0.5
add("rhythm", ok_a and ok_h, f"events/s ref {ra:.1f} copy {ca:.1f} (threshold {thr:.2f}) · longest hold ref {R['longest_hold_s']}s copy {C['longest_hold_s']}s",
    "fewer events: add the reference's micro-moves; more: merge moves or hold longer. Longest hold off: something sits still too long (or never rests)")


# motion curve
def norm(x):
    x = np.convolve(np.array(x, float), np.ones(5) / 5, mode="same"); return (x - x.mean()) / (x.std() + 1e-6)


def dtw_pairs(x, y, band=20):
    n, m = len(x), len(y)
    D = np.full((n + 1, m + 1), np.inf); D[0, 0] = 0
    for i in range(1, n + 1):
        for j in range(max(1, i - band), min(m, i + band) + 1):
            D[i, j] = (x[i - 1] - y[j - 1]) ** 2 + min(D[i - 1, j], D[i, j - 1], D[i - 1, j - 1])
    i, j, path = n, m, []
    while i > 0 and j > 0:
        path.append((i - 1, j - 1))
        k = np.argmin([D[i - 1, j - 1], D[i - 1, j], D[i, j - 1]])
        i, j = (i - 1, j - 1) if k == 0 else (i - 1, j) if k == 1 else (i, j - 1)
    return path[::-1]


xr, xc = norm(R["motion"])[::3], norm(C["motion"])[::3]
pth = dtw_pairs(xr, xc)
mc = float(np.corrcoef([xr[i] for i, _ in pth], [xc[j] for _, j in pth])[0, 1]) if len(pth) > 2 else 0.0
add("motion", mc >= 0.55, f"DTW-aligned motion correlation {mc:.2f}", "energy over time differs: compare timeline_cmp.png; match entry/exit speeds and when things move")

# timeline per shot: order of landings and entrance length
tl_detail, tl_ok = [], True
for k, (rs, cs) in enumerate(zip(R["shots"], C["shots"])):
    tr = V.appear_timeline(R["_maps"][rs["start"]:rs["end"]]); tc = V.appear_timeline(C["_maps"][cs["start"]:cs["end"]])
    common = [c for c in tr if c in tc]
    rise_r = np.median([v[1] for v in tr.values()]) if tr else 0; rise_c = np.median([v[1] for v in tc.values()]) if tc else 0
    if len(common) >= 8 and rs["end"] - rs["start"] >= 15:
        rr = np.argsort(np.argsort([tr[c][0] for c in common])); rcc = np.argsort(np.argsort([tc[c][0] for c in common]))
        rho = float(np.corrcoef(rr, rcc)[0, 1]) if np.std(rr) and np.std(rcc) else 1.0
    else:
        rho = 1.0
    short = rs["end"] - rs["start"] < 15
    ok = short or (rho >= 0.5 and abs(rise_r - rise_c) <= 3)
    tl_ok &= ok
    tl_detail.append(f"shot{k}: " + ("too short to judge" if short else f"order ρ {rho:.2f} ({len(common)} shared cells) · entrance median ref {rise_r:.0f}f copy {rise_c:.0f}f"))
add("timeline", tl_ok, "; ".join(tl_detail), "elements land in a different order or enter faster/slower: count frames per entrance on strip_all.png and copy them")

# page colour, palette, layout, framing
pal, lay, fr, page = [], [], [], []
for k, (rs, cs) in enumerate(zip(R["shots"], C["shots"])):
    rp = [p["hex"] for p in rs["palette"][:3]]; cp = [p["hex"] for p in cs["palette"][:3]]
    de = float(np.mean([min(V.delta_e(x, y) for y in cp) for x in rp]))
    pal.append((k, rp, cp, round(de, 1)))
    if rs["palette"][0]["share"] >= 0.6:  # the REFERENCE decides: one flat colour dominates = a designed page
        page.append((k, rp[0], cp[0], round(V.delta_e(rp[0], cp[0]), 1)))
    rl, cl = np.array(rs["layout"]), np.array(cs["layout"])
    ra_, ca_ = rl > max(0.04, np.percentile(rl, 70)), cl > max(0.04, np.percentile(cl, 70))
    lay.append((k, round(float((ra_ & ca_).sum() / max(1, (ra_ | ca_).sum())), 2)))
    if rs["face"] and cs["face"]:
        fr.append((k, round(float(np.hypot(rs["face"][0] - cs["face"][0], rs["face"][1] - cs["face"][1])), 3), round(abs(cs["face"][3] - rs["face"][3]) / rs["face"][3], 2)))
if len(R["shots"]) != len(C["shots"]):
    add("shots", False, f"ref {len(R['shots'])} shots, copy {len(C['shots'])}", "same number of layouts in the same order")
add("page", all(d <= 12 for *_, d in page), "; ".join(f"shot{k}: ref {r} copy {c} ΔE {d}" for k, r, c, d in page) or "no designed page shots",
    "sample the page hex from the reference stills")
add("framing", all(dc <= 0.06 and dh <= 0.2 for _, dc, dh in fr) if fr else True,
    "; ".join(f"shot{k} centre Δ {dc} height Δ {int(dh * 100)}%" for k, dc, dh in fr) or "no shot with a face in both",
    "use face_frame.py's transform; if the footage can't be placed like that, state the deviation")
strict = a.mode == "pixel"
add("palette", all(d <= 12 for *_, d in pal), "; ".join(f"shot{k}: ref {r} copy {c} ΔE {d}" for k, r, c, d in pal),
    "outside speaker+content the colours differ: type, cards, bands, page. Footage grading: ffmpeg eq/colorbalance", gate=strict)
add("layout", all(i >= 0.45 for _, i in lay), "; ".join(f"shot{k} IoU {i}" for k, i in lay),
    "graphics sit elsewhere: measure x/y of each element on the stills. Pass --content-* boxes so screenshots don't count", gate=strict)

# pixel pairs
pix = []
for n, p in enumerate([p for p in a.pairs.split(",") if p]):
    rf, cf = (int(x) for x in p.split(":"))
    ri, ci = R["_frames"].get(rf), C["_frames"].get(cf)
    if ri is None or ci is None:
        continue
    ci = cv2.resize(ci, (ri.shape[1], ri.shape[0]))
    rgf, cgf = cv2.cvtColor(ri, cv2.COLOR_BGR2GRAY), cv2.cvtColor(ci, cv2.COLOR_BGR2GRAY)
    mask = ~(V.person_mask(rgf.shape, V.face_box(ri)) | V.person_mask(rgf.shape, V.face_box(ci)) | V.content_mask(rgf.shape, CR, rf / 30) | V.content_mask(rgf.shape, CC, cf / 30))
    rgm, cgm = np.where(mask, rgf, 0), np.where(mask, cgf, 0)
    s = V.ssim(rgm, cgm)
    diff = cv2.applyColorMap(cv2.convertScaleAbs(cv2.absdiff(ri, ci).mean(axis=2) * 2 * mask), cv2.COLORMAP_INFERNO)
    big = lambda im: cv2.resize(im, (360, int(360 * im.shape[0] / im.shape[1])))
    cv2.imwrite(os.path.join(a.out, f"sbs_{n:02d}.png"), np.hstack([big(ri), big(ci), big(diff)]))
    pix.append((rf, cf, round(s, 2)))
if pix:
    add("pixels", all(s >= 0.55 for *_, s in pix), "; ".join(f"ref f{r} / copy f{c}: SSIM {s}" for r, c, s in pix),
        "open sbs_NN.png: bright = different (position, size, weight, colour)", gate=strict)

# visuals: strips + both motion curves
rows = []
for path, start in ((a.ref, a.ref_start), (a.copy, a.copy_start)):
    ims = [f for i, f in V.frames(path, start, a.dur, 3, 120)]
    rows.append(np.hstack(ims) if ims else None)
if rows[0] is not None and rows[1] is not None:
    w = min(rows[0].shape[1], rows[1].shape[1]); cv2.imwrite(os.path.join(a.out, "strips.png"), np.vstack([rows[0][:, :w], rows[1][:, :w]]))
Wd, Hd = 900, 260
g = np.full((Hd, Wd, 3), 20, np.uint8)
for arr, col, y0 in ((rg, (230, 230, 230), 0), (cg, (80, 200, 255), Hd // 2)):
    mx = max(rg.max(), cg.max()) + 1e-6
    for i in range(1, len(arr)):
        cv2.line(g, (int((i - 1) * Wd / len(arr)), y0 + int(Hd / 2 - 8 - arr[i - 1] / mx * (Hd / 2 - 16))), (int(i * Wd / len(arr)), y0 + int(Hd / 2 - 8 - arr[i] / mx * (Hd / 2 - 16))), col, 1)
for cuts, y0 in ((rc, 0), (cc, Hd // 2)):
    for c in cuts:
        x = int(c * Wd / max(len(rg), 1)); cv2.line(g, (x, y0), (x, y0 + Hd // 2), (60, 60, 255), 2)
cv2.imwrite(os.path.join(a.out, "timeline_cmp.png"), g)

ok = all(r["pass"] for r in res if r["gate"])
with open(os.path.join(a.out, "report.md"), "w") as fh:
    fh.write(f"# copy-edit-style compare ({a.mode}) · {'PASS' if ok else 'FIX NEEDED'}\n\n| check | gate | result | numbers | how to fix |\n|---|---|---|---|---|\n")
    for r in res:
        fh.write(f"| {r['check']} | {'yes' if r['gate'] else 'report'} | {'✅' if r['pass'] else ('❌' if r['gate'] else '⚠️')} | {r['detail']} | {'' if r['pass'] else r['fix']} |\n")
    fh.write("\nLook at strips.png (top = reference, bottom = copy), timeline_cmp.png (white = reference, blue = copy, red = cuts) and every sbs_NN.png. Numbers catch drift; eyes catch taste.\n")
json.dump({"pass": ok, "mode": a.mode, "checks": res}, open(os.path.join(a.out, "report.json"), "w"), ensure_ascii=False, indent=1)
print(open(os.path.join(a.out, "report.md")).read())
sys.exit(0 if ok else 1)
