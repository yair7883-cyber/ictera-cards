// 5 seconds of the Hormozi clip (20.5–25.5s) edited in the "editorial" grammar of reference 66150 (0–5s).
// Frame map of the reference (30fps): room+top serif 0–6 · cut to green cut-out 7 · display letters ghost in 8–15 ·
// heavy sans lines rise from masks, oldest slot replaced · timecode under the headline · italic cream + gold word ·
// hard cut to room · app tiles pop at the top with a hand-drawn mark · caption slip at 70.7% height throughout.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Audio, OffthreadVideo, Sequence, continueRender, delayRender, interpolate, staticFile, useCurrentFrame, Easing } from "remotion";

const F = (n: string) => staticFile(`cmp03/${n}`);
const GREEN = "#163227", GREEN2 = "#1d3d30", CREAM = "#ede9df", GOLD = "#c1a85e", SAGE = "#8ea595", RED = "#d8392b";
export const CMP03_FRAMES = 150;

const useFonts = () => {
  const [h] = useState(() => delayRender("fonts"));
  useEffect(() => {
    const list: [string, string, FontFaceDescriptors][] = [
      ["EdSerif", "instrument-serif-latin-400-normal.woff2", {}],
      ["EdItalic", "instrument-serif-latin-400-italic.woff2", { style: "normal" }],
      ["EdSans", "inter-tight-latin-900-normal.woff2", { weight: "900" }],
      ["EdSansM", "inter-tight-latin-600-normal.woff2", { weight: "600" }],
      ["EdMono", "jetbrains-mono-latin-500-normal.woff2", {}],
    ];
    Promise.all(list.map(([fam, file, d]) => new FontFace(fam, `url(${F(file)})`, d).load().then((ff) => (document.fonts as any).add(ff))))
      .then(() => continueRender(h));
  }, [h]);
};

const out = Easing.out(Easing.cubic);
const ramp = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: out });

// ---------- footage ----------
const CUT_GREEN = 6, CUT_ROOM = 69;
const CloseFootage: React.FC<{ matte?: boolean }> = ({ matte }) => (
  <div style={{ position: "absolute", left: 0, top: 300, width: 1080, height: 1042 * (1080 / 598) }}>
    {matte ? (
      <OffthreadVideo src={F("matte.webm")} transparent muted style={{ width: "100%", height: "100%" }} />
    ) : (
      <OffthreadVideo src={F("src.mp4")} muted style={{ width: "100%", height: "100%" }} />
    )}
  </div>
);
const WideFootage: React.FC = () => {
  const s = 2.65;
  return (
    <div style={{ position: "absolute", left: -499, top: 30, width: 598 * s, height: 1042 * s }}>
      <OffthreadVideo src={F("src.mp4")} muted style={{ width: "100%", height: "100%" }} />
    </div>
  );
};

// ---------- type ----------
// display serif: letters ghost in one by one (semi → solid), leave one by one falling + fading
const Display: React.FC<{ text: string; f: number; start: number; step: number; exit: number; top: number; size: number }> = ({ text, f, start, step, exit, top, size }) => (
  <div style={{ position: "absolute", top, left: 0, width: 1080, textAlign: "center", fontFamily: "EdSerif", fontSize: size, lineHeight: 0.86, color: CREAM, letterSpacing: -2, whiteSpace: "nowrap" }}>
    {text.split("").map((ch, i) => {
      const a = start + i * step;
      const inO = f < a ? 0 : f < a + 1.5 ? 0.35 : 1;
      const e = exit + i * 1;
      const outK = ramp(f, e, e + 5);
      return (
        <span key={i} style={{ display: "inline-block", opacity: inO * (1 - outK), transform: `translateY(${outK * 70}px)` }}>{ch}</span>
      );
    })}
  </div>
);

// heavy sans line inside a mask: rises in, leaves upward
const Heavy: React.FC<{ text: string; f: number; inAt: number; outAt?: number; y: number }> = ({ text, f, inAt, outAt, y }) => {
  if (f < inAt) return null;
  const k = ramp(f, inAt, inAt + 6);
  const o = outAt === undefined ? 0 : ramp(f, outAt, outAt + 4);
  if (o >= 1) return null;
  const ty = (1 - k) * 175 - o * 175;
  return (
    <div style={{ position: "absolute", left: 60, top: y, height: 178, width: 1000, overflow: "hidden" }}>
      <div style={{ fontFamily: "EdSans", fontWeight: 900, fontSize: 170, lineHeight: "178px", color: CREAM, letterSpacing: -6, transform: `translateY(${ty}px)`, whiteSpace: "nowrap" }}>{text}</div>
    </div>
  );
};

const Timecode: React.FC<{ f: number }> = ({ f }) => {
  const t = 20.5 + f / 30; // the clip's real time
  const ss = Math.floor(t), ff = Math.floor((t - ss) * 30);
  const p = (n: number) => String(n).padStart(2, "0");
  return (
    <div style={{ position: "absolute", left: 62, top: 668, fontFamily: "EdMono", fontSize: 40, letterSpacing: 4, color: SAGE }}>
      00:00:<span style={{ color: CREAM }}>{p(ss)}</span><span style={{ color: SAGE }}>:</span><span style={{ color: GOLD }}>{p(ff)}</span>
    </div>
  );
};

const Italic: React.FC<{ f: number }> = ({ f }) => {
  const a = 44, b = 51;
  const s1 = interpolate(f, [a, a + 3], [1.07, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: out });
  const s2 = interpolate(f, [b, b + 3], [1.14, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: out });
  return (
    <div style={{ position: "absolute", top: 360, left: 0, width: 1080, textAlign: "center", fontFamily: "EdItalic", fontSize: 236, lineHeight: 1, color: CREAM, whiteSpace: "nowrap", transform: `scale(${s1})`, transformOrigin: "50% 60%" }}>
      to do{" "}
      <span style={{ color: GOLD, display: "inline-block", opacity: f >= b ? 1 : 0, transform: `scale(${s2})`, transformOrigin: "0% 70%" }}>this.</span>
    </div>
  );
};

// ---------- caption slip (≤4 words, unspoken words sage) ----------
const W: [string, number][] = [["I'd", 0.06], ["just", 0.1], ["be", 0.12], ["like,", 0.2], ["listen,", 0.36], ["it's", 0.56], ["gonna", 0.62], ["cost", 0.68], ["me", 0.88], ["30%", 0.98], ["more", 1.34], ["to", 1.48], ["do", 1.6], ["this.", 1.7], ["But", 2.26], ["if", 2.5], ["they're", 2.58], ["already", 2.72], ["making", 2.82], ["the", 3.08], ["decision", 3.2], ["that", 3.46], ["they", 3.62], ["need", 3.72], ["to", 3.82], ["do", 3.9], ["that,", 4.0], ["then", 4.16], ["they've", 4.22], ["decided", 4.38]];
const PH = [[0, 4], [4, 5], [5, 9], [9, 11], [11, 14], [14, 17], [17, 19], [19, 21], [21, 24], [24, 27], [27, 30]];
const Caption: React.FC<{ f: number }> = ({ f }) => {
  const t = f / 30;
  let pi = 0;
  for (let i = 0; i < PH.length; i++) if (t >= W[PH[i][0]][1] - 0.02) pi = i;
  const [a, b] = PH[pi];
  return (
    <div style={{ position: "absolute", top: 1320, left: 0, width: 1080, display: "flex", justifyContent: "center" }}>
      <div style={{ background: GREEN2, opacity: 0.96, height: 77, padding: "0 18px", display: "flex", alignItems: "center", fontFamily: "EdSerif", fontSize: 54, whiteSpace: "nowrap" }}>
        {W.slice(a, b).map(([w, s], i) => (
          <span key={i} style={{ color: t >= s ? CREAM : SAGE, marginInlineEnd: i < b - a - 1 ? 13 : 0 }}>{w}</span>
        ))}
      </div>
    </div>
  );
};

// ---------- app-style tiles with a hand-drawn mark ----------
const Tile: React.FC<{ f: number; at: number; x: number; dark?: boolean; label: string; children: React.ReactNode; mark: "strike" | "check"; markAt: number }> = ({ f, at, x, dark, label, children, mark, markAt }) => {
  if (f < at) return null;
  const k = ramp(f, at, at + 4);
  const m = ramp(f, markAt, markAt + 5);
  const len = 330;
  return (
    <div style={{ position: "absolute", left: x, top: 264, width: 222, opacity: k, transform: `scale(${0.7 + 0.3 * k})`, transformOrigin: "50% 50%" }}>
      <div style={{ width: 222, height: 222, borderRadius: 52, background: dark ? "linear-gradient(160deg,#2a2a2e,#121214)" : "#f4f4f2", boxShadow: "0 10px 30px rgba(0,0,0,.35)", display: "flex", alignItems: "center", justifyContent: "center" }}>
        {children}
      </div>
      <div style={{ marginTop: 14, textAlign: "center", fontFamily: "EdSansM", fontWeight: 600, fontSize: 30, color: "#fff" }}>{label}</div>
      <svg width={300} height={260} viewBox="0 0 300 260" style={{ position: "absolute", left: -39, top: -19, overflow: "visible" }}>
        {mark === "strike" ? (
          <path d="M28 214 C 110 150, 190 95, 272 46" stroke={RED} strokeWidth={15} strokeLinecap="round" fill="none" strokeDasharray={len} strokeDashoffset={len * (1 - m)} />
        ) : (
          <path d="M92 132 L 132 176 L 214 82" stroke={GOLD} strokeWidth={16} strokeLinecap="round" strokeLinejoin="round" fill="none" strokeDasharray={len} strokeDashoffset={len * (1 - m)} />
        )}
      </svg>
    </div>
  );
};

// ---------- sfx ----------
const SFX: React.FC<{ at: number; s: string; v?: number }> = ({ at, s, v = 0.35 }) => (
  <Sequence from={at} durationInFrames={30}><Audio src={F(s)} volume={v} /></Sequence>
);

export const Editorial5s: React.FC = () => {
  useFonts();
  const f = useCurrentFrame();
  const green = f >= CUT_GREEN && f < CUT_ROOM;
  const LIST = "LISTEN,";
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={F("src.mp4")} />
      {f < CUT_GREEN && <CloseFootage />}
      {green && (
        <>
          <AbsoluteFill style={{ background: GREEN }} />
          {/* display word sits behind the head */}
          <Display text={LIST} f={f} start={8} step={1.5} exit={16} top={430} size={360} />
          <CloseFootage matte />
        </>
      )}
      {f >= CUT_ROOM && <WideFootage />}

      {/* top serif line (over the room, then over the page) */}
      {f < 44 && (() => {
        const o = ramp(f, 18, 22);
        if (o >= 1) return null;
        return (
          <div style={{ position: "absolute", top: 180, left: 0, width: 1080, height: 240, overflow: "hidden" }}>
            <div style={{ textAlign: "center", fontFamily: "EdSerif", fontSize: 270, lineHeight: "240px", color: CREAM, letterSpacing: -3, transform: `translateY(${-o * 240}px)` }}>I'D JUST</div>
          </div>
        );
      })()}

      {green && f < 44 && (
        <>
          <Heavy text="IT'S GONNA" f={f} inAt={18} outAt={29} y={250} />
          <Heavy text="30%" f={f} inAt={29} y={250} />
          <Heavy text="COST ME" f={f} inAt={21} outAt={40} y={420} />
          <Heavy text="MORE." f={f} inAt={40} y={420} />
          {f >= 22 && <Timecode f={f} />}
        </>
      )}
      {green && f >= 44 && <Italic f={f} />}

      {f >= CUT_ROOM && (
        <>
          <Tile f={f} at={82} x={294} label="Cost" mark="strike" markAt={96}>
            <span style={{ fontFamily: "EdSans", fontWeight: 900, fontSize: 76, color: "#111", letterSpacing: -3 }}>+30%</span>
          </Tile>
          <Tile f={f} at={131} x={564} dark label="Decided" mark="check" markAt={137}>
            <span style={{ fontFamily: "EdSerif", fontSize: 120, color: CREAM, lineHeight: 1 }}>✓</span>
          </Tile>
        </>
      )}

      <Caption f={f} />

      {/* foley */}
      {LIST.split("").map((_, i) => <SFX key={i} at={Math.round(8 + i * 1.5)} s="key.wav" v={0.22} />)}
      <SFX at={18} s="slide.wav" /><SFX at={21} s="slide.wav" v={0.25} /><SFX at={29} s="slide.wav" /><SFX at={40} s="thud.wav" v={0.3} />
      <SFX at={22} s="tick.wav" v={0.15} />
      <SFX at={44} s="swish.wav" v={0.3} /><SFX at={51} s="ding.wav" v={0.22} />
      <SFX at={CUT_ROOM} s="shutter.wav" v={0.25} />
      <SFX at={82} s="click.wav" /><SFX at={96} s="swish.wav" v={0.3} />
      <SFX at={131} s="click.wav" /><SFX at={137} s="ding.wav" v={0.25} />
    </AbsoluteFill>
  );
};
