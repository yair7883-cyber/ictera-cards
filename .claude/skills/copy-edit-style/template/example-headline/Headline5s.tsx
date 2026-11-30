// SkillTest2: the "headline" grammar of reference Video-97418 (0–5 s) on avatar.mp4 (0–5 s), Hebrew RTL.
// Every number comes from copy/spec.md (beat table measured on the reference at 1080x1920 scale).
import React from "react";
import { AbsoluteFill, Audio, Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame } from "remotion";
import { ramp, useFonts } from "./StyleKit";

const A = (n: string) => staticFile(`skilltest2/${n}`);
export const ST2_FRAMES = 150;

// ---- palette (sampled) ----
const PAPER_C = "#f0eeed", PAPER_E = "#d7e5eb", INK = "#111316", CAP_INK = "#1a1a1a", BAND = "#0083fc", BORDER = "#3b8cff", NIGHT = "#040611", WHITE = "#f5f5f5", EMPH = "#2f86ff";
// ---- layout (canvas px) ----
const CUT = 60;
const TITLE_Y = 222, TITLE_SIZE = 82;
const BAND_Y = 321, BAND_H = 129, BAND_SIZE = 108, BAND_PAD = 34;
const WIN_A = { x: 116, y: 472, w: 848, h: 458, r: 18 };
const CARD = { x: 80, y: 1340, w: 920, r: 60 };
const FOOT = { left: 42, top: 847, width: 988, height: 1757 }; // face_frame.py
const CAP_A_Y = 1007, CAP_A_SIZE = 72, CAP_B_Y = 1395, CAP_B_SIZE = 104;
const WIN_B0 = { x: 30, y: 100, w: 1020, h: 1170 }, WIN_B1 = { x: 100, y: 210, w: 885, h: 1020 };
// ---- beats (frames) ----
const TITLE = [["מעתיקים", 1], ["כל", 3], ["סגנון", 6], ["עריכה", 8]] as const;
const BAND_IN = 5, BAND_DUR = 7;
const BANDW = [["עם", 9], ["קלוד", 12], ["קוד", 15]] as const;
const INNER_CUT = 24, WIN_IN_DUR = 5;
const SCROLL_IN = 72, SCROLL_DUR = 7, ZOOM_OUT = 115, ZOOM_OUT_DUR = 6;

// words → frame (vo_words.json × 30); עריכת pinned to the cut
const W: [string, number, boolean?][] = [["קלוד", 0], ["יכול", 7], ["עכשיו", 14], ["להעתיק", 24], ["כל", 37], ["סגנון", 49], ["עריכת", 60], ["וידאו", 72, true], ["אם", 86], ["אתם", 100], ["עורכים", 106], ["סרטונים", 115, true], ["בעזרת", 129], ["קלוד", 142]];
const GROUPS: [number, number][] = [[0, 2], [2, 4], [4, 6], [6, 8], [8, 10], [10, 12], [12, 14]];

const ghost = (f: number, at: number) => (f < at ? 0 : f < at + 2 ? 0.35 : 1);

const Caption: React.FC<{ f: number; dark: boolean }> = ({ f, dark }) => {
  let g = 0;
  GROUPS.forEach(([a], i) => { if (f >= W[a][1]) g = i; });
  const [a, b] = GROUPS[g];
  return (
    <div style={{ position: "absolute", left: 0, width: 1080, top: (dark ? CAP_B_Y : CAP_A_Y) - 70, height: 140, display: "flex", direction: "rtl", justifyContent: "center", alignItems: "center", gap: dark ? 26 : 18 }}>
      {W.slice(a, b).map(([w, at, em], i) => {
        const o = f < at ? 0 : interpolate(f, [at, at + 4], [0.3, 1], { extrapolateRight: "clamp" });
        const isEm = dark && em;
        return (
          <span key={i} style={{ opacity: o, fontFamily: isEm ? "ST2Serif" : "ST2Sans", fontWeight: isEm ? 900 : 800, fontSize: (dark ? CAP_B_SIZE : CAP_A_SIZE) * (isEm ? 1.05 : 1), color: isEm ? EMPH : dark ? WHITE : CAP_INK, lineHeight: 1, textShadow: dark ? "0 4px 18px rgba(0,0,0,.5)" : "none" }}>{w}</span>
        );
      })}
    </div>
  );
};

const ShotA: React.FC<{ f: number }> = ({ f }) => {
  // ref f1–5: window fades in (≈0.15 → 1) while un-blurring, solid at f5
  const winK = ramp(f, 0, WIN_IN_DUR);
  const winO = winK, winBlur = 8 * (1 - winK);
  const bandK = ramp(f, BAND_IN, BAND_IN + BAND_DUR);
  return (
    <AbsoluteFill>
      {/* paper page */}
      <AbsoluteFill style={{ background: `radial-gradient(120% 80% at 55% 35%, ${PAPER_C} 0%, #e6ecee 55%, ${PAPER_E} 100%)` }} />
      <AbsoluteFill style={{ background: "radial-gradient(60% 30% at 8% 12%, rgba(120,140,150,.18), transparent 70%), radial-gradient(40% 25% at 92% 30%, rgba(120,140,150,.12), transparent 70%)" }} />
      {/* speaker: room inside a rounded card, cut-out head above it */}
      <div style={{ position: "absolute", left: CARD.x, top: CARD.y, width: CARD.w, height: 1920 - CARD.y + CARD.r, borderRadius: CARD.r, overflow: "hidden" }}>
        <div style={{ position: "absolute", left: FOOT.left - CARD.x, top: FOOT.top - CARD.y, width: FOOT.width, height: FOOT.height }}>
          <OffthreadVideo src={staticFile("cmp03/avatar.mp4")} muted style={{ width: "100%", height: "100%" }} />
        </div>
      </div>
      <div style={{ position: "absolute", ...FOOT }}>
        <OffthreadVideo src={staticFile("cmp03/avatar_matte.webm")} transparent muted style={{ width: "100%", height: "100%" }} />
      </div>
      {/* title: words ghost in, right to left */}
      <div style={{ position: "absolute", top: TITLE_Y - 10, left: 0, width: 1080, display: "flex", direction: "rtl", justifyContent: "center", gap: 18, fontFamily: "ST2Sans", fontWeight: 800, fontSize: TITLE_SIZE, lineHeight: "90px", color: INK, letterSpacing: -1 }}>
        {TITLE.map(([w, at], i) => <span key={i} style={{ opacity: ghost(f, at) }}>{w}</span>)}
      </div>
      {/* blue band hugs its text and wipes in from the right (RTL mirror of the L→R wipe) */}
      <div style={{ position: "absolute", left: 0, width: 1080, top: BAND_Y, height: BAND_H, display: "flex", justifyContent: "center" }}>
        <div style={{ position: "relative", height: BAND_H, padding: `0 ${BAND_PAD}px`, display: "flex", direction: "rtl", alignItems: "center", gap: 24, fontFamily: "ST2Serif", fontWeight: 900, fontSize: BAND_SIZE, color: "#fff", lineHeight: 1 }}>
          <div style={{ position: "absolute", inset: 0, background: BAND, borderRadius: 4, transform: `scaleX(${bandK})`, transformOrigin: "100% 50%" }} />
          {BANDW.map(([w, at], i) => <span key={i} style={{ position: "relative", opacity: ghost(f, at) }}>{w}</span>)}
        </div>
      </div>
      {/* window with the real screenshot; inner hard cut */}
      <div style={{ position: "absolute", left: WIN_A.x, top: WIN_A.y, width: WIN_A.w, height: WIN_A.h, borderRadius: WIN_A.r, border: `4px solid ${BORDER}`, overflow: "hidden", opacity: winO, filter: `blur(${winBlur}px)`, background: "#111", boxSizing: "border-box" }}>
        <Img src={A(f < INNER_CUT ? "shotA1.png" : "shotA2.png")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </div>
      <Caption f={f} dark={false} />
    </AbsoluteFill>
  );
};

const lerp = (k: number, a: number, b: number) => a + (b - a) * k;

const ShotB: React.FC<{ f: number }> = ({ f }) => {
  const k = ramp(f, SCROLL_IN, SCROLL_IN + SCROLL_DUR);
  const z = ramp(f, ZOOM_OUT, ZOOM_OUT + ZOOM_OUT_DUR);
  const push = interpolate(f, [SCROLL_IN + SCROLL_DUR, ZOOM_OUT], [0, 0.08], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const r = { x: lerp(k, WIN_B0.x, WIN_B1.x), y: lerp(k, WIN_B0.y, WIN_B1.y), w: lerp(k, WIN_B0.w, WIN_B1.w), h: lerp(k, WIN_B0.h, WIN_B1.h) };
  const scale = 1 + (0.55 * k + push) * (1 - z);
  const ty = -6 * k * (1 - z); // % scroll
  const speedIn = f >= SCROLL_IN && f <= SCROLL_IN + SCROLL_DUR ? Math.sin(Math.PI * (f - SCROLL_IN) / SCROLL_DUR) : 0;
  const speedOut = f >= ZOOM_OUT && f <= ZOOM_OUT + ZOOM_OUT_DUR ? Math.sin(Math.PI * (f - ZOOM_OUT) / ZOOM_OUT_DUR) : 0;
  const blur = 7 * Math.max(speedIn, speedOut);
  return (
    <AbsoluteFill style={{ background: NIGHT }}>
      <Img src={A("shotB.png")} style={{ position: "absolute", left: -300, top: -200, width: 1680, height: 2320, objectFit: "cover", filter: "blur(38px) brightness(0.45) saturate(1.3)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,6,17,.35), rgba(4,6,17,.7) 70%, rgba(4,6,17,.9))" }} />
      <div style={{ position: "absolute", left: r.x, top: r.y, width: r.w, height: r.h, borderRadius: 22, border: "3px solid #4d9bff", boxShadow: "0 0 34px rgba(60,140,255,.55)", overflow: "hidden", background: "#0e0f12", boxSizing: "border-box" }}>
        <Img src={A("shotB.png")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `translateY(${ty}%) scale(${scale})`, transformOrigin: "50% 38%", filter: blur > 0.2 ? `blur(${blur}px)` : undefined }} />
      </div>
      <Caption f={f} dark />
    </AbsoluteFill>
  );
};

export const SkillTest2: React.FC = () => {
  useFonts([
    { family: "ST2Sans", file: "skilltest2/Heebo-800.ttf", weight: "800" },
    { family: "ST2Serif", file: "skilltest2/FrankRuhlLibre-900.ttf", weight: "900" },
  ]);
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={A("vo5.wav")} />
      {f < CUT ? <ShotA f={f} /> : <ShotB f={f} />}
    </AbsoluteFill>
  );
};
