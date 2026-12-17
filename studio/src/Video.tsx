import React, { useMemo } from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  interpolate,
  OffthreadVideo,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { loadFont } from "@remotion/google-fonts/Montserrat";

const { fontFamily } = loadFont("normal", { weights: ["700", "900"], subsets: ["latin"] });

export type Scene = {
  src: string | null; // file in the job's public dir
  kind: "video" | "image";
  startFrame: number;
  durationInFrames: number;
  keyword?: string; // 1–3 words flashed on screen
};
export type Word = { text: string; startMs: number; endMs: number; end?: boolean };
export type VideoProps = {
  aspect: "9:16" | "16:9";
  fps: number;
  durationInFrames: number;
  audio: string | null;
  music: string | null;
  title: string; // hook shown at the start
  scenes: Scene[];
  words: Word[];
};

const CYAN = "#22d3ee";
const VIOLET = "#a78bfa";
const GRAD = `linear-gradient(90deg, ${CYAN}, ${VIOLET})`;

// ---------- background footage ----------
const SceneLayer: React.FC<{ scene: Scene; index: number }> = ({ scene, index }) => {
  const frame = useCurrentFrame();
  const d = scene.durationInFrames;
  // punch-in at the cut, then a slow drift; alternate direction for variety
  const punch = interpolate(frame, [0, 8], [1.18, 1.04], { extrapolateRight: "clamp" });
  const drift = interpolate(frame, [0, d], [0, 0.07]);
  const scale = punch + drift;
  const x = interpolate(frame, [0, d], index % 2 ? [-1.5, 1.5] : [1.5, -1.5]);
  const flash = interpolate(frame, [0, 4], [0.35, 0], { extrapolateRight: "clamp" });
  const style: React.CSSProperties = {
    width: "100%",
    height: "100%",
    objectFit: "cover",
    transform: `scale(${scale}) translateX(${x}%)`,
    filter: "saturate(1.15) contrast(1.05)",
  };
  return (
    <AbsoluteFill style={{ backgroundColor: "#05060c", overflow: "hidden" }}>
      {scene.src && scene.kind === "video" && (
        <OffthreadVideo src={staticFile(scene.src)} muted style={style} />
      )}
      {scene.src && scene.kind === "image" && <Img src={staticFile(scene.src)} style={style} />}
      {!scene.src && (
        <AbsoluteFill
          style={{ background: "radial-gradient(circle at 30% 25%, #1e3a8a, #0b0f24 55%, #05060c)" }}
        />
      )}
      <AbsoluteFill style={{ backgroundColor: "white", opacity: index === 0 ? 0 : flash }} />
    </AbsoluteFill>
  );
};

// ---------- word-by-word captions ----------
type Chunk = { words: Word[]; startMs: number; endMs: number };

function chunkWords(words: Word[], maxWords: number): Chunk[] {
  const chunks: Chunk[] = [];
  let cur: Word[] = [];
  for (const w of words) {
    cur.push(w);
    const endsSentence = !!w.end || /[.!?,;:]$/.test(w.text);
    if (cur.length >= maxWords || endsSentence) {
      chunks.push({ words: cur, startMs: cur[0].startMs, endMs: cur[cur.length - 1].endMs });
      cur = [];
    }
  }
  if (cur.length) chunks.push({ words: cur, startMs: cur[0].startMs, endMs: cur[cur.length - 1].endMs });
  // keep each chunk on screen until the next one starts (no flicker)
  for (let i = 0; i < chunks.length - 1; i++) chunks[i].endMs = Math.max(chunks[i].endMs, chunks[i + 1].startMs);
  return chunks;
}

const Captions: React.FC<{ words: Word[]; portrait: boolean }> = ({ words, portrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const ms = (frame / fps) * 1000;
  const chunks = useMemo(() => chunkWords(words, portrait ? 3 : 4), [words, portrait]);
  const chunk = chunks.find((c) => ms >= c.startMs && ms < c.endMs + 250);
  if (!chunk) return null;
  const local = ((ms - chunk.startMs) / 1000) * fps;
  const pop = spring({ frame: local, fps, config: { damping: 12, stiffness: 220, mass: 0.6 } });
  const size = portrait ? 92 : 78;
  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        top: portrait ? "52%" : "62%",
        height: portrait ? "24%" : "30%",
        padding: "0 70px",
      }}
    >
      <div
        style={{
          transform: `scale(${0.75 + 0.25 * pop})`,
          fontFamily,
          fontWeight: 900,
          fontSize: size,
          lineHeight: 1.1,
          textAlign: "center",
          textTransform: "uppercase",
          letterSpacing: -1,
        }}
      >
        {chunk.words.map((w, i) => {
          const active = ms >= w.startMs && ms < w.endMs + 60;
          const spoken = ms >= w.startMs;
          return (
            <span
              key={i}
              style={{
                color: active ? CYAN : "white",
                opacity: spoken ? 1 : 0.55,
                display: "inline-block",
                margin: "0 12px",
                transform: active ? "scale(1.08)" : "scale(1)",
                WebkitTextStroke: "3px black",
                paintOrder: "stroke fill",
                textShadow: "0 6px 18px rgba(0,0,0,0.75)",
              }}
            >
              {w.text.replace(/[.,;:]$/, "")}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ---------- keyword badge per scene ----------
const KeywordBadge: React.FC<{ text: string; portrait: boolean }> = ({ text, portrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const inn = spring({ frame: frame - 4, fps, config: { damping: 14, stiffness: 180 } });
  const out = interpolate(frame, [fps * 1.8, fps * 2.1], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ alignItems: "center", top: portrait ? "17%" : "12%" }}>
      <div
        style={{
          opacity: out,
          transform: `translateY(${(1 - inn) * -40}px) scale(${0.6 + 0.4 * inn}) rotate(-2deg)`,
          background: GRAD,
          color: "#05060c",
          fontFamily,
          fontWeight: 900,
          fontSize: portrait ? 64 : 56,
          textTransform: "uppercase",
          padding: "14px 34px",
          borderRadius: 20,
          boxShadow: "0 12px 40px rgba(34,211,238,0.35)",
        }}
      >
        {text}
      </div>
    </AbsoluteFill>
  );
};

// ---------- hook title at the start ----------
const Hook: React.FC<{ title: string; portrait: boolean }> = ({ title, portrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const inn = spring({ frame, fps, config: { damping: 13, stiffness: 160 } });
  const out = interpolate(frame, [fps * 2.4, fps * 2.8], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const bar = interpolate(frame, [6, 22], [0, 100], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ alignItems: "center", top: portrait ? "14%" : "10%", padding: "0 60px", opacity: out }}>
      <div
        style={{
          transform: `scale(${0.8 + 0.2 * inn})`,
          background: "rgba(5,6,12,0.82)",
          borderRadius: 28,
          padding: "26px 40px 30px",
          maxWidth: portrait ? 900 : 1300,
          textAlign: "center",
        }}
      >
        <div style={{ fontFamily, fontWeight: 900, fontSize: portrait ? 72 : 66, color: "white", lineHeight: 1.08 }}>
          {title}
        </div>
        <div style={{ height: 8, width: `${bar}%`, background: GRAD, borderRadius: 4, margin: "18px auto 0" }} />
      </div>
    </AbsoluteFill>
  );
};

// ---------- progress bar, brand tag, end CTA ----------
const Chrome: React.FC<{ portrait: boolean }> = ({ portrait }) => {
  const frame = useCurrentFrame();
  const { durationInFrames, fps } = useVideoConfig();
  const p = frame / durationInFrames;
  const ctaIn = spring({ frame: frame - (durationInFrames - fps * 2.5), fps, config: { damping: 12 } });
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", bottom: 0, left: 0, height: 10, width: `${p * 100}%`, background: GRAD }} />
      <div
        style={{
          position: "absolute",
          top: portrait ? 60 : 40,
          right: portrait ? 50 : 50,
          fontFamily,
          fontWeight: 900,
          fontSize: 34,
          color: "white",
          opacity: 0.85,
          textShadow: "0 2px 10px rgba(0,0,0,0.7)",
        }}
      >
        Ai<span style={{ color: CYAN }}>Leap</span>
      </div>
      {frame > durationInFrames - fps * 2.5 && (
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "flex-end", paddingBottom: portrait ? 260 : 120 }}>
          <div
            style={{
              transform: `scale(${ctaIn})`,
              background: "white",
              color: "#05060c",
              fontFamily,
              fontWeight: 900,
              fontSize: portrait ? 52 : 44,
              padding: "16px 36px",
              borderRadius: 999,
              boxShadow: "0 10px 40px rgba(0,0,0,0.5)",
            }}
          >
            Follow <span style={{ color: "#7c3aed" }}>@AiLeapPro</span> for more
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

export const AiLeapVideo: React.FC<VideoProps> = ({ aspect, audio, music, title, scenes, words }) => {
  const portrait = aspect === "9:16";
  return (
    <AbsoluteFill style={{ backgroundColor: "#05060c" }}>
      {scenes.map((s, i) => (
        <Sequence key={i} from={s.startFrame} durationInFrames={s.durationInFrames} premountFor={30}>
          <SceneLayer scene={s} index={i} />
        </Sequence>
      ))}
      {/* legibility gradient */}
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(0,0,0,0.45) 0%, rgba(0,0,0,0) 28%, rgba(0,0,0,0) 45%, rgba(0,0,0,0.55) 100%)",
        }}
      />
      {scenes.map((s, i) =>
        s.keyword && i > 0 ? (
          <Sequence key={`k${i}`} from={s.startFrame} durationInFrames={Math.min(s.durationInFrames, 75)}>
            <KeywordBadge text={s.keyword} portrait={portrait} />
          </Sequence>
        ) : null,
      )}
      <Captions words={words} portrait={portrait} />
      <Sequence durationInFrames={90}>
        <Hook title={title} portrait={portrait} />
      </Sequence>
      <Chrome portrait={portrait} />
      {audio && <Audio src={staticFile(audio)} />}
      {music && <Audio src={staticFile(music)} volume={0.08} />}
    </AbsoluteFill>
  );
};
