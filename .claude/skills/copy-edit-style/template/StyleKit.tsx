// StyleKit: the moves that short-form edits are made of, as small Remotion components.
// Copy this file into your Remotion project (src/StyleKit.tsx). Every number has a default measured on real reels;
// replace them with the numbers you measured on YOUR reference (analysis + strip_all.png), never leave guesses.
import React, { useEffect, useState } from "react";
import { Audio, Easing, Loop, OffthreadVideo, Sequence, continueRender, delayRender, interpolate, spring, staticFile, useVideoConfig } from "remotion";

export const out = Easing.out(Easing.cubic);
export const ramp = (f: number, a: number, b: number, e = out) => interpolate(f, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: e });
export const pop = (f: number, at: number, fps: number, damping = 12, stiffness = 200) => spring({ frame: f - at, fps, config: { damping, stiffness, mass: 0.8 } });

// Fonts from files in public/ (woff2/ttf). Rendering waits until they are loaded, so no frame shows a fallback font.
export const useFonts = (list: { family: string; file: string; weight?: string; style?: string }[]) => {
  const [h] = useState(() => delayRender("fonts"));
  useEffect(() => {
    Promise.all(list.map((x) => new FontFace(x.family, `url(${staticFile(x.file)})`, { weight: x.weight ?? "normal", style: x.style ?? "normal" }).load().then((ff) => (document.fonts as any).add(ff))))
      .then(() => continueRender(h))
      .catch((e) => { console.error(e); continueRender(h); });
  }, [h]);
};

// Footage placed by face_frame.py numbers. `startAt` is the source frame to show at this component's frame 0.
// PITFALL: inside a component that is only mounted later (f >= cut), OffthreadVideo still uses the ABSOLUTE frame.
// Wrap it in <Sequence from={cut}> and use startFrom, or omit startFrom if the source is already aligned to the timeline.
export const Footage: React.FC<{ src: string; left: number; top: number; width: number; height: number; matte?: boolean }> = ({ src, left, top, width, height, matte }) => (
  <div style={{ position: "absolute", left, top, width, height }}>
    <OffthreadVideo src={staticFile(src)} transparent={matte} muted style={{ width: "100%", height: "100%" }} />
  </div>
);

// A short clip that keeps playing for as long as it is on screen (carousels, thumbnails, picture-in-picture).
// Without Loop a 3 s clip freezes on its last frame and reads as a still image.
export const LoopClip: React.FC<{ src: string; frames: number; style?: React.CSSProperties }> = ({ src, frames, style }) => (
  <Loop durationInFrames={frames} layout="none"><OffthreadVideo src={staticFile(src)} muted style={{ width: "100%", height: "100%", objectFit: "cover", ...style }} /></Loop>
);

// Letters that ghost in one by one (semi-transparent for ~1–2 frames, then solid) and leave one by one.
export const LetterGhost: React.FC<{ text: string; f: number; start: number; step: number; exit?: number; exitStep?: number; style: React.CSSProperties }> = ({ text, f, start, step, exit, exitStep = 1, style }) => (
  <div style={{ whiteSpace: "nowrap", ...style }}>
    {Array.from(text).map((ch, i) => {
      const a = start + i * step;
      const o = f < a ? 0 : f < a + 1.5 ? 0.35 : 1;
      const k = exit === undefined ? 0 : ramp(f, exit + i * exitStep, exit + i * exitStep + 5);
      return <span key={i} style={{ display: "inline-block", opacity: o * (1 - k), transform: `translateY(${k * 70}px)` }}>{ch}</span>;
    })}
  </div>
);

// A line that rises out of a mask and later leaves upward (the "headline replaces headline" move).
export const MaskRise: React.FC<{ text: React.ReactNode; f: number; inAt: number; outAt?: number; x: number; y: number; h: number; dur?: number; style: React.CSSProperties }> = ({ text, f, inAt, outAt, x, y, h, dur = 6, style }) => {
  if (f < inAt) return null;
  const k = ramp(f, inAt, inAt + dur), o = outAt === undefined ? 0 : ramp(f, outAt, outAt + 4);
  if (o >= 1) return null;
  return (
    <div style={{ position: "absolute", left: x, top: y, height: h, overflow: "hidden", whiteSpace: "nowrap" }}>
      <div style={{ lineHeight: `${h}px`, transform: `translateY(${(1 - k) * h - o * h}px)`, ...style }}>{text}</div>
    </div>
  );
};

// Word-by-word captions: groups of ≤ N words; spoken words switch colour at their timestamp.
export const Captions: React.FC<{ f: number; fps: number; words: [string, number][]; groups: [number, number][]; box: React.CSSProperties; on: string; off: string; gap?: number }> = ({ f, fps, words, groups, box, on, off, gap = 12 }) => {
  const t = f / fps;
  let g = 0;
  groups.forEach(([a], i) => { if (t >= words[a][1] - 0.02) g = i; });
  const [a, b] = groups[g];
  return (
    <div style={box}>
      {words.slice(a, b).map(([w, s], i) => <span key={i} style={{ color: t >= s ? on : off, marginInlineEnd: i < b - a - 1 ? gap : 0 }}>{w}</span>)}
    </div>
  );
};

// A hand-drawn mark (strike, check, circle, underline) that draws itself over `dur` frames.
export const DrawMark: React.FC<{ d: string; f: number; at: number; dur?: number; color: string; width?: number; len?: number; box: [number, number] }> = ({ d, f, at, dur = 5, color, width = 14, len = 400, box }) => {
  const k = ramp(f, at, at + dur);
  return (
    <svg width={box[0]} height={box[1]} viewBox={`0 0 ${box[0]} ${box[1]}`} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
      <path d={d} stroke={color} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round" fill="none" strokeDasharray={len} strokeDashoffset={len * (1 - k)} />
    </svg>
  );
};

// Running timecode hh:mm:ss:ff, each part in its own colour.
export const Timecode: React.FC<{ seconds: number; fps: number; colors: [string, string, string]; style: React.CSSProperties }> = ({ seconds, fps, colors, style }) => {
  const s = Math.floor(seconds), ff = Math.floor((seconds - s) * fps), p = (n: number) => String(n).padStart(2, "0");
  return <div style={style}><span style={{ color: colors[0] }}>00:00:</span><span style={{ color: colors[1] }}>{p(s)}</span><span style={{ color: colors[0] }}>:</span><span style={{ color: colors[2] }}>{p(ff)}</span></div>;
};

// One sound per visual event, placed on the exact frame of the event.
export const Sfx: React.FC<{ at: number; src: string; volume?: number }> = ({ at, src, volume = 0.35 }) => (
  <Sequence from={Math.round(at)} durationInFrames={60}><Audio src={staticFile(src)} volume={volume} /></Sequence>
);

export const useFps = () => useVideoConfig().fps;

// ---------- added after the blind test (headline style) ----------

// Words (not letters) that ghost in: use this for Hebrew/Arabic – splitting into characters breaks shaping.
// `reserve`: words not yet shown keep their space (the line never jumps), as most caption styles do.
export const WordGhost: React.FC<{ words: [string, number][]; f: number; ghost?: number; reserve?: boolean; gap?: number; style?: React.CSSProperties; wordStyle?: (i: number) => React.CSSProperties }> = ({ words, f, ghost = 2, reserve = true, gap = 14, style, wordStyle }) => (
  <div style={{ whiteSpace: "nowrap", ...style }}>
    {words.map(([w, at], i) => {
      const o = f < at ? 0 : f < at + ghost ? 0.35 : 1;
      if (!reserve && o === 0) return null;
      return <span key={i} style={{ display: "inline-block", opacity: o, marginInlineEnd: i < words.length - 1 ? gap : 0, ...(wordStyle?.(i) ?? {}) }}>{w}</span>;
    })}
  </div>
);

// A highlight band that wipes in behind its text and hugs it (padding, not a fixed width). `rtl` wipes from the right.
export const HighlightBand: React.FC<{ f: number; at: number; dur?: number; color: string; pad?: [number, number]; rtl?: boolean; children: React.ReactNode; style?: React.CSSProperties }> = ({ f, at, dur = 6, color, pad = [14, 28], rtl, children, style }) => {
  const k = ramp(f, at, at + dur);
  return (
    <span style={{ position: "relative", display: "inline-block", padding: `${pad[0]}px ${pad[1]}px`, ...style }}>
      <span style={{ position: "absolute", inset: 0, background: color, transformOrigin: rtl ? "100% 50%" : "0% 50%", transform: `scaleX(${k})` }} />
      <span style={{ position: "relative" }}>{children}</span>
    </span>
  );
};

// App / browser window with a real screenshot (or a looping clip) inside. Enters with a short blur → sharp fade.
export const WindowFrame: React.FC<{ f: number; at: number; x: number; y: number; w: number; h: number; radius?: number; border?: string; glow?: string; bar?: boolean; children: React.ReactNode }> = ({ f, at, x, y, w, h, radius = 18, border = "4px solid #3b8cff", glow, bar = true, children }) => {
  const k = ramp(f, at, at + 5);
  if (f < at) return null;
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, height: h, borderRadius: radius, border, overflow: "hidden", background: "#fff", opacity: k, filter: `blur(${(1 - k) * 12}px)`, boxShadow: glow ? `0 0 60px ${glow}` : "0 20px 60px rgba(0,0,0,.25)" }}>
      {bar && <div style={{ height: 34, background: "#f3f3f3", display: "flex", gap: 8, alignItems: "center", padding: "0 14px" }}>{["#ff5f57", "#febc2e", "#28c840"].map((c) => <i key={c} style={{ width: 12, height: 12, borderRadius: 6, background: c }} />)}</div>}
      <div style={{ position: "absolute", inset: bar ? "34px 0 0 0" : 0 }}>{children}</div>
    </div>
  );
};

// Scroll/zoom inside a window with motion blur proportional to speed. p: 0..1 progress you drive with ramp().
export const ScrollZoom: React.FC<{ p: number; v: number; fromY: number; toY: number; fromS?: number; toS?: number; children: React.ReactNode }> = ({ p, v, fromY, toY, fromS = 1, toS = 1, children }) => (
  <div style={{ position: "absolute", inset: 0, transform: `translateY(${fromY + (toY - fromY) * p}px) scale(${fromS + (toS - fromS) * p})`, filter: `blur(${Math.min(8, Math.abs(v) * 0.15)}px)`, transformOrigin: "50% 0%" }}>{children}</div>
);

// The speaker in a rounded card with the head breaking out above the card's top edge (needs a matte webm).
export const CardSpeaker: React.FC<{ footage: string; matte: string; card: { x: number; y: number; w: number; h: number; r: number }; place: { left: number; top: number; width: number; height: number }; cardBg?: string }> = ({ footage, matte, card, place, cardBg }) => (
  <>
    <div style={{ position: "absolute", left: card.x, top: card.y, width: card.w, height: card.h, borderRadius: card.r, overflow: "hidden", background: cardBg }}>
      <div style={{ position: "absolute", left: place.left - card.x, top: place.top - card.y, width: place.width, height: place.height }}>
        <OffthreadVideo src={staticFile(cardBg ? matte : footage)} transparent={!!cardBg} muted style={{ width: "100%", height: "100%" }} />
      </div>
    </div>
    <div style={{ position: "absolute", left: 0, top: 0, right: 0, height: card.y + 2, overflow: "hidden" }}>
      <div style={{ position: "absolute", left: place.left, top: place.top, width: place.width, height: place.height }}>
        <OffthreadVideo src={staticFile(matte)} transparent muted style={{ width: "100%", height: "100%" }} />
      </div>
    </div>
  </>
);

// Blurred, darkened copy of an image as a backdrop (the "glowing window on dark" page).
export const BlurBackdrop: React.FC<{ src: string; blur?: number; dim?: number }> = ({ src, blur = 40, dim = 0.7 }) => (
  <div style={{ position: "absolute", inset: -80, backgroundImage: `url(${staticFile(src)})`, backgroundSize: "cover", backgroundPosition: "center", filter: `blur(${blur}px) brightness(${1 - dim})` }} />
);
