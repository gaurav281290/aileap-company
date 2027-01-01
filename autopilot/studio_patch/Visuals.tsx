// Animated motion-graphics scenes (no footage needed). A scene in plan.json can carry
// "visual": { "type": ..., ... } instead of relying on a stock clip. All drawn with code in the
// AiLeap style; the spoken captions stay on top, so visuals use the upper/middle area.
import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/google-fonts/Montserrat";

const { fontFamily } = loadFont("normal", { weights: ["700", "900"], subsets: ["latin"] });
const CYAN = "#22d3ee";
const VIOLET = "#a78bfa";
const GRAD = `linear-gradient(90deg, ${CYAN}, ${VIOLET})`;

export type Visual =
  | { type: "number"; value: number; prefix?: string; suffix?: string; decimals?: number; label?: string }
  | { type: "steps"; items: string[]; title?: string }
  | { type: "checklist"; items: string[]; title?: string }
  | { type: "growth"; start: number; rate: number; years: number; prefix?: string; label?: string }
  | { type: "bars"; items: { label: string; value: number }[]; title?: string; prefix?: string; suffix?: string }
  | { type: "compare"; left: { title: string; text?: string }; right: { title: string; text?: string }; good?: "left" | "right" }
  | { type: "icon"; name: IconName; text?: string; tone?: "good" | "bad" | "neutral" };

export const ICONS = {
  lock: "M18 8h-1V6A5 5 0 0 0 7 6v2H6a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V10a2 2 0 0 0-2-2zM9 6a3 3 0 0 1 6 0v2H9V6zm3 11a2 2 0 1 1 0-4 2 2 0 0 1 0 4z",
  shield: "M12 1 3 5v6c0 5.6 3.8 10.7 9 12 5.2-1.3 9-6.4 9-12V5l-9-4zm-1.4 15.6L6.4 12.4l1.4-1.4 2.8 2.8 5.6-5.6 1.4 1.4-7 7z",
  phone: "M17 1H7a2 2 0 0 0-2 2v18a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V3a2 2 0 0 0-2-2zm0 18H7V5h10v14z",
  warning: "M1 21h22L12 2 1 21zm12-3h-2v-2h2v2zm0-4h-2v-4h2v4z",
  money: "M11.8 10.9c-2.3-.6-3-1.2-3-2.1 0-1.1 1-1.9 2.7-1.9 1.8 0 2.4.8 2.5 2.1h2.2c-.1-1.7-1.1-3.3-3.2-3.8V3h-3v2.2c-1.9.4-3.5 1.7-3.5 3.6 0 2.3 1.9 3.5 4.7 4.1 2.5.6 3 1.5 3 2.4 0 .7-.5 1.8-2.7 1.8-2.1 0-2.9-.9-3-2.1H6.3c.1 2.2 1.8 3.5 3.7 3.9V21h3v-2.2c1.9-.4 3.5-1.5 3.5-3.6 0-2.8-2.4-3.8-4.7-4.3z",
  chat: "M20 2H4a2 2 0 0 0-2 2v18l4-4h14a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2z",
  bell: "M12 22a2 2 0 0 0 2-2h-4a2 2 0 0 0 2 2zm6-6v-5c0-3.1-1.6-5.6-4.5-6.3V4a1.5 1.5 0 0 0-3 0v.7C7.6 5.4 6 7.9 6 11v5l-2 2v1h16v-1l-2-2z",
  check: "M9 16.2 4.8 12l-1.4 1.4L9 19 21 7l-1.4-1.4z",
  cross: "M19 6.4 17.6 5 12 10.6 6.4 5 5 6.4 10.6 12 5 17.6 6.4 19 12 13.4 17.6 19 19 17.6 13.4 12z",
  clock: "M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm1 11H8v-2h3V6h2v7z",
  wifi: "M1 9l2 2c5-5 13-5 18 0l2-2C16.9 2.9 7.1 2.9 1 9zm8 8 3 3 3-3a4.2 4.2 0 0 0-6 0zm-4-4 2 2a7.1 7.1 0 0 1 10 0l2-2a9.9 9.9 0 0 0-14 0z",
  card: "M20 4H4a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2zm0 14H4v-6h16v6zm0-10H4V6h16v2z",
  spark: "M12 2l2.4 7.6L22 12l-7.6 2.4L12 22l-2.4-7.6L2 12l7.6-2.4z",
  cloud: "M19.4 10A7.5 7.5 0 0 0 5.4 8 6 6 0 0 0 6 20h13a5 5 0 0 0 .4-10z",
  user: "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zm0 2c-2.7 0-8 1.3-8 4v2h16v-2c0-2.7-5.3-4-8-4z",
  qr: "M3 3h8v8H3V3zm2 2v4h4V5H5zm8-2h8v8h-8V3zm2 2v4h4V5h-4zM3 13h8v8H3v-8zm2 2v4h4v-4H5zm8-2h2v2h-2v-2zm4 0h4v2h-4v-2zm-4 4h2v4h-2v-4zm4 2h4v2h-4v-2z",
  key: "M7 14a2 2 0 1 1 0-4 2 2 0 0 1 0 4zm5.6-4A6 6 0 1 0 12.6 14H16v4h4v-4h2v-4h-9.4z",
  eye: "M12 4.5C7 4.5 2.7 7.6 1 12c1.7 4.4 6 7.5 11 7.5s9.3-3.1 11-7.5c-1.7-4.4-6-7.5-11-7.5zM12 17a5 5 0 1 1 0-10 5 5 0 0 1 0 10zm0-8a3 3 0 1 0 0 6 3 3 0 0 0 0-6z",
  home: "M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z",
};
export type IconName = keyof typeof ICONS;
const TONE = { good: "#34d399", bad: "#f43f5e", neutral: CYAN };

const Svg: React.FC<{ name: IconName; size: number; color: string }> = ({ name, size, color }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill={color}><path d={ICONS[name] || ICONS.spark} /></svg>
);

// animated backdrop: slow drifting glows and a faint grid
const Backdrop: React.FC = () => {
  const frame = useCurrentFrame();
  const a = frame / 90;
  return (
    <AbsoluteFill style={{ background: "#070a1c", overflow: "hidden" }}>
      <div style={{ position: "absolute", width: "90%", height: "60%", left: `${-10 + 8 * Math.sin(a)}%`, top: `${5 + 6 * Math.cos(a)}%`,
                    background: "radial-gradient(closest-side, rgba(34,211,238,0.28), transparent 100%)" }} />
      <div style={{ position: "absolute", width: "90%", height: "60%", right: `${-15 + 8 * Math.cos(a * 0.8)}%`, bottom: `${5 + 6 * Math.sin(a)}%`,
                    background: "radial-gradient(closest-side, rgba(167,139,250,0.28), transparent 100%)" }} />
      <AbsoluteFill style={{ opacity: 0.08, backgroundImage: "linear-gradient(white 1px, transparent 1px), linear-gradient(90deg, white 1px, transparent 1px)",
                             backgroundSize: "80px 80px", transform: `translateY(${(frame * 0.6) % 80}px)` }} />
    </AbsoluteFill>
  );
};

const pop = (frame: number, fps: number, delay = 0) => spring({ frame: frame - delay, fps, config: { damping: 12, stiffness: 170 } });
const fmt = (n: number, d = 0) => n.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });

const Title: React.FC<{ text?: string; s: number }> = ({ text, s }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!text) return null;
  const p = pop(frame, fps);
  return (
    <div style={{ transform: `scale(${0.8 + 0.2 * p})`, opacity: p, fontWeight: 900, fontSize: 58 * s, color: "white",
                  textTransform: "uppercase", marginBottom: 34 * s, textAlign: "center", letterSpacing: -1 }}>
      {text}
      <div style={{ height: 8 * s, width: 160 * s, background: GRAD, borderRadius: 4, margin: `${14 * s}px auto 0` }} />
    </div>
  );
};

const NumberViz: React.FC<{ v: Extract<Visual, { type: "number" }>; s: number }> = ({ v, s }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = interpolate(frame, [4, fps * 1.2], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const eased = 1 - Math.pow(1 - t, 3);
  const p = pop(frame, fps);
  return (
    <div style={{ textAlign: "center", transform: `scale(${0.7 + 0.3 * p})` }}>
      <div style={{ fontWeight: 900, fontSize: 230 * s, lineHeight: 1, color: CYAN,
                    textShadow: `0 0 60px rgba(34,211,238,0.45), 0 8px 0 ${VIOLET}` }}>
        {v.prefix || ""}{fmt(v.value * eased, v.decimals || 0)}{v.suffix || ""}
      </div>
      {v.label && <div style={{ fontWeight: 700, fontSize: 56 * s, color: "white", marginTop: 20 * s, opacity: t }}>{v.label}</div>}
    </div>
  );
};

const ListViz: React.FC<{ items: string[]; title?: string; check: boolean; s: number; portrait: boolean }> = ({ items, title, check, s, portrait }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const gap = Math.max(6, Math.min(fps * 0.6, (durationInFrames * 0.55) / Math.max(items.length, 1)));
  const activeIdx = Math.min(items.length - 1, Math.floor(frame / gap));
  const row = !check && !portrait && items.length <= 4;
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center" }}>
      <Title text={title} s={s} />
      <div style={{ display: "flex", flexDirection: row ? "row" : "column", gap: (row ? 18 : 22) * s, alignItems: row ? "center" : "stretch" }}>
        {items.map((it, i) => {
          const p = pop(frame, fps, 4 + i * gap);
          const on = !check && i === activeIdx;
          return (
            <React.Fragment key={i}>
              {row && i > 0 && <div style={{ color: CYAN, fontWeight: 900, fontSize: 60 * s, opacity: p }}>›</div>}
              <div style={{ transform: `translateX(${(1 - p) * 60}px) scale(${0.85 + 0.15 * p})`, opacity: p,
                            display: "flex", alignItems: "center", gap: 22 * s, padding: `${22 * s}px ${36 * s}px`, borderRadius: 24 * s,
                            background: on ? GRAD : "rgba(255,255,255,0.1)", border: on ? "none" : "2px solid rgba(255,255,255,0.25)",
                            color: on ? "#05060c" : "white", fontWeight: 900, fontSize: 50 * s, minWidth: row ? 0 : 640 * s,
                            boxShadow: on ? "0 12px 40px rgba(34,211,238,0.35)" : "none" }}>
                {check ? (
                  <div style={{ width: 62 * s, height: 62 * s, borderRadius: 999, background: TONE.good, display: "flex", alignItems: "center",
                                justifyContent: "center", transform: `scale(${pop(frame, fps, 10 + i * gap)})` }}>
                    <Svg name="check" size={44 * s} color="#05060c" />
                  </div>
                ) : (
                  !row && <div style={{ fontSize: 44 * s, opacity: 0.8 }}>{i + 1}</div>
                )}
                <span>{it}</span>
              </div>
            </React.Fragment>
          );
        })}
      </div>
    </div>
  );
};

const GrowthViz: React.FC<{ v: Extract<Visual, { type: "growth" }>; s: number; portrait: boolean }> = ({ v, s, portrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const W = portrait ? 880 : 1300, H = portrait ? 560 : 480;
  const pts = Array.from({ length: v.years + 1 }, (_, i) => v.start * Math.pow(1 + v.rate / 100, i));
  const max = pts[pts.length - 1], min = pts[0] * 0.9;
  const xy = pts.map((p, i) => [40 + (i / v.years) * (W - 80), H - 40 - ((p - min) / (max - min)) * (H - 100)]);
  const d = xy.map(([x, y], i) => `${i ? "L" : "M"}${x.toFixed(1)},${y.toFixed(1)}`).join(" ");
  const t = interpolate(frame, [6, fps * 1.8], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const idx = Math.min(v.years, Math.floor(t * v.years + 1e-6));
  const [hx, hy] = xy[idx];
  const val = pts[idx];
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center" }}>
      {v.label && <Title text={v.label} s={s} />}
      <svg width={W * s} height={H * s} viewBox={`0 0 ${W} ${H}`}>
        <defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stopColor={CYAN} /><stop offset="1" stopColor={VIOLET} /></linearGradient></defs>
        {[0.25, 0.5, 0.75].map((f) => <line key={f} x1="40" x2={W - 40} y1={H - 40 - f * (H - 100)} y2={H - 40 - f * (H - 100)} stroke="rgba(255,255,255,0.1)" strokeWidth="2" />)}
        <line x1="40" x2={W - 40} y1={H - 40} y2={H - 40} stroke="rgba(255,255,255,0.35)" strokeWidth="3" />
        <path d={d} fill="none" stroke="url(#g)" strokeWidth="12" strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray="1" strokeDashoffset={1 - t} />
        <circle cx={hx} cy={hy} r="16" fill="white" />
        <text x="40" y={H - 6} fill="rgba(255,255,255,0.7)" fontSize="30" fontFamily={fontFamily} fontWeight={700}>Year 0</text>
        <text x={W - 40} y={H - 6} fill="rgba(255,255,255,0.7)" fontSize="30" fontFamily={fontFamily} fontWeight={700} textAnchor="end">Year {v.years}</text>
      </svg>
      <div style={{ fontWeight: 900, fontSize: 96 * s, color: "white", marginTop: 10 * s }}>
        {v.prefix ?? "$"}{fmt(val)} <span style={{ fontSize: 44 * s, color: CYAN }}>after {idx} yr{idx === 1 ? "" : "s"}</span>
      </div>
    </div>
  );
};

const BarsViz: React.FC<{ v: Extract<Visual, { type: "bars" }>; s: number; portrait: boolean }> = ({ v, s, portrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const max = Math.max(...v.items.map((i) => i.value), 1);
  const H = (portrait ? 520 : 420) * s;
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center" }}>
      <Title text={v.title} s={s} />
      <div style={{ display: "flex", gap: 46 * s, alignItems: "flex-end", height: H + 110 * s }}>
        {v.items.map((it, i) => {
          const g = interpolate(frame, [6 + i * 6, 6 + i * 6 + fps * 0.9], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
          const e = 1 - Math.pow(1 - g, 3);
          return (
            <div key={i} style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 14 * s }}>
              <div style={{ fontWeight: 900, fontSize: 48 * s, color: "white", opacity: g }}>{v.prefix || ""}{fmt(it.value * e)}{v.suffix || ""}</div>
              <div style={{ width: (portrait ? 190 : 200) * s, height: Math.max(6, (it.value / max) * H * e), borderRadius: 18 * s,
                            background: i === v.items.length - 1 ? GRAD : "rgba(255,255,255,0.22)" }} />
              <div style={{ fontWeight: 700, fontSize: 38 * s, color: "rgba(255,255,255,0.85)", maxWidth: 240 * s, textAlign: "center" }}>{it.label}</div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

const CompareViz: React.FC<{ v: Extract<Visual, { type: "compare" }>; s: number; portrait: boolean }> = ({ v, s, portrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const side = (c: { title: string; text?: string }, i: number, good: boolean | undefined) => {
    const p = pop(frame, fps, 4 + i * 8);
    const color = good === undefined ? CYAN : good ? TONE.good : TONE.bad;
    return (
      <div style={{ transform: `translateY(${(1 - p) * 60}px)`, opacity: p, flex: 1, padding: `${36 * s}px ${30 * s}px`, borderRadius: 30 * s,
                    background: "rgba(255,255,255,0.08)", border: `4px solid ${color}`, textAlign: "center", minWidth: 380 * s }}>
        {good !== undefined && <Svg name={good ? "check" : "cross"} size={90 * s} color={color} />}
        <div style={{ fontWeight: 900, fontSize: 62 * s, color: "white", textTransform: "uppercase" }}>{c.title}</div>
        {c.text && <div style={{ fontWeight: 700, fontSize: 38 * s, color: "rgba(255,255,255,0.8)", marginTop: 12 * s }}>{c.text}</div>}
      </div>
    );
  };
  const vs = pop(frame, fps, 14);
  return (
    <div style={{ display: "flex", flexDirection: portrait ? "column" : "row", alignItems: "center", gap: 28 * s, width: portrait ? 820 * s : 1400 * s }}>
      {side(v.left, 0, v.good ? v.good === "left" : undefined)}
      <div style={{ transform: `scale(${vs})`, fontWeight: 900, fontSize: 64 * s, background: GRAD, color: "#05060c", borderRadius: 999,
                    width: 130 * s, height: 130 * s, display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0 }}>VS</div>
      {side(v.right, 1, v.good ? v.good === "right" : undefined)}
    </div>
  );
};

const IconViz: React.FC<{ v: Extract<Visual, { type: "icon" }>; s: number }> = ({ v, s }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const color = TONE[v.tone || "neutral"];
  const p = pop(frame, fps);
  const ring = (frame % 45) / 45;
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center" }}>
      <div style={{ position: "relative", width: 360 * s, height: 360 * s, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <div style={{ position: "absolute", inset: 0, borderRadius: 999, border: `6px solid ${color}`, opacity: 1 - ring, transform: `scale(${0.8 + 0.5 * ring})` }} />
        <div style={{ width: 300 * s, height: 300 * s, borderRadius: 999, background: "rgba(255,255,255,0.08)", display: "flex", alignItems: "center",
                      justifyContent: "center", transform: `scale(${p}) rotate(${(1 - p) * -30}deg)`, boxShadow: `0 0 80px ${color}55` }}>
          <Svg name={v.name} size={180 * s} color={color} />
        </div>
      </div>
      {v.text && <div style={{ fontWeight: 900, fontSize: 64 * s, color: "white", marginTop: 34 * s, textTransform: "uppercase", textAlign: "center",
                               opacity: interpolate(frame, [8, 18], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }}>{v.text}</div>}
    </div>
  );
};

export const VisualLayer: React.FC<{ visual: Visual; portrait: boolean }> = ({ visual, portrait }) => {
  const s = portrait ? 1 : 0.85;
  let body: React.ReactNode = null;
  switch (visual.type) {
    case "number": body = <NumberViz v={visual} s={s} />; break;
    case "steps": body = <ListViz items={visual.items} title={visual.title} check={false} s={s} portrait={portrait} />; break;
    case "checklist": body = <ListViz items={visual.items} title={visual.title} check s={s} portrait={portrait} />; break;
    case "growth": body = <GrowthViz v={visual} s={s} portrait={portrait} />; break;
    case "bars": body = <BarsViz v={visual} s={s} portrait={portrait} />; break;
    case "compare": body = <CompareViz v={visual} s={s} portrait={portrait} />; break;
    case "icon": body = <IconViz v={visual} s={s} />; break;
  }
  return (
    <AbsoluteFill style={{ fontFamily }}>
      <Backdrop />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "flex-start", paddingTop: portrait ? "22%" : "7%" }}>{body}</AbsoluteFill>
    </AbsoluteFill>
  );
};
