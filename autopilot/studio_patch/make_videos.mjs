#!/usr/bin/env node
// AiLeap video maker: plan.json -> voice (Kokoro) -> word timings (whisper.cpp)
// -> one matching stock clip per scene (Pexels/Pixabay) -> Remotion render -> <9.5 MB mp4.
//
// Usage: node studio/scripts/make_videos.mjs daily/<date>/plan.json [--only slug]
//
// plan.json video shape:
// { "slug": "short-1-x", "format": "short" | "long", "title": "...", "hook": "On-screen hook",
//   "scenes": [ { "text": "One or two spoken sentences.", "queries": ["specific", "broader"], "keyword": "1-3 WORDS" } ],
//   "description": "...", "tags": [] }
// Each video gets "file" + "status" ("rendered" | "render_failed") written back into plan.json.

import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { KokoroTTS } from "kokoro-js";
import { transcribe, toCaptions } from "@remotion/install-whisper-cpp";
import { findClip, keepClips, resetUsed } from "./footage.mjs";
import { loadConfig } from "./config.mjs";
import { jobDir } from "./safe.mjs";

const STUDIO = path.resolve(import.meta.dirname, "..");
const CONFIG = loadConfig();
const FPS = 30;
const GAP_SEC = 0.12; // pause between scenes
const LIMIT_BYTES = 9_500_000; // browser/Studio upload helper limit

let ttsPromise;
const getTTS = () =>
  (ttsPromise ??= KokoroTTS.from_pretrained("onnx-community/Kokoro-82M-v1.0-ONNX", { dtype: "q8", device: "cpu" }));

function writeWav(file, samples, rate) {
  const buf = Buffer.alloc(44 + samples.length * 2);
  buf.write("RIFF", 0); buf.writeUInt32LE(36 + samples.length * 2, 4); buf.write("WAVE", 8);
  buf.write("fmt ", 12); buf.writeUInt32LE(16, 16); buf.writeUInt16LE(1, 20); buf.writeUInt16LE(1, 22);
  buf.writeUInt32LE(rate, 24); buf.writeUInt32LE(rate * 2, 28); buf.writeUInt16LE(2, 32); buf.writeUInt16LE(16, 34);
  buf.write("data", 36); buf.writeUInt32LE(samples.length * 2, 40);
  for (let i = 0; i < samples.length; i++) {
    const s = Math.max(-1, Math.min(1, samples[i]));
    buf.writeInt16LE(Math.round(s * 32767), 44 + i * 2);
  }
  fs.writeFileSync(file, buf);
}

const ff = (args) => execFileSync("ffmpeg", ["-y", "-loglevel", "error", ...args], { stdio: "inherit" });
const probeDur = (f) =>
  parseFloat(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).toString());

function scenesFromLegacy(v) {
  // old plans: one script + a few terms
  const sentences = v.script.match(/[^.!?]+[.!?]+/g) || [v.script];
  return sentences.map((t, i) => ({ text: t.trim(), queries: [v.terms?.[i % (v.terms?.length || 1)] || "technology"], keyword: "" }));
}

async function makeOne(v, planDir, log) {
  const portrait = v.format !== "long";
  const job = jobDir(planDir, v.slug); // refuses unsafe slugs before anything is deleted
  fs.rmSync(job, { recursive: true, force: true });
  fs.mkdirSync(path.join(job, "clips"), { recursive: true });
  const scenes = v.scenes?.length ? v.scenes : scenesFromLegacy(v);

  // 1. voice per scene, concatenated with short gaps
  const tts = await getTTS();
  const parts = [];
  let rate = 24000;
  for (const s of scenes) {
    const a = await tts.generate(s.text, { voice: CONFIG.voice || "am_michael", speed: CONFIG.speed || 1.05 });
    rate = a.sampling_rate;
    parts.push(a.audio);
  }
  const gap = new Float32Array(Math.round(GAP_SEC * rate));
  const total = parts.reduce((n, p) => n + p.length + gap.length, 0);
  const all = new Float32Array(total);
  const sceneTimes = [];
  let off = 0;
  for (const p of parts) {
    sceneTimes.push({ start: off / rate, dur: (p.length + gap.length) / rate });
    all.set(p, off); off += p.length + gap.length;
  }
  writeWav(path.join(job, "voice.wav"), all, rate);
  const audioSec = total / rate;
  log(`voice ${audioSec.toFixed(1)}s, ${scenes.length} scenes`);

  // 2. word timings
  ff(["-i", path.join(job, "voice.wav"), "-ar", "16000", "-ac", "1", path.join(job, "voice16k.wav")]);
  const out = await transcribe({
    inputPath: path.join(job, "voice16k.wav"),
    whisperPath: path.join(STUDIO, "whisper.cpp"),
    whisperCppVersion: "1.5.5",
    model: "base.en",
    tokenLevelTimestamps: true,
    printOutput: false,
  });
  const { captions } = toCaptions({ whisperCppOutput: out });
  const heard = captions
    .map((c) => ({ text: c.text.trim(), startMs: c.startMs, endMs: c.endMs }))
    .filter((w) => w.text);
  // Captions show the SCRIPT words (whisper mishears unusual words and splits them);
  // whisper is only used for timing: each scene's script letters are mapped onto the
  // timeline of the letters whisper heard inside that scene's time window.
  const letters = (t) => t.toLowerCase().replace(/[^a-z0-9]/g, "");
  const words = [];
  scenes.forEach((s, i) => {
    const t0 = sceneTimes[i].start * 1000;
    const t1 = (sceneTimes[i].start + sceneTimes[i].dur - GAP_SEC) * 1000;
    const timeline = []; // one timestamp per heard letter, plus a final end time
    let lastEnd = t0;
    for (const h of heard) {
      const mid = (h.startMs + h.endMs) / 2;
      if (mid < t0 || mid >= t1 + GAP_SEC * 1000) continue;
      const n = letters(h.text).length;
      for (let k = 0; k < n; k++) timeline.push(h.startMs + ((h.endMs - h.startMs) * k) / n);
      if (n) lastEnd = h.endMs;
    }
    if (timeline.length < 2) { timeline.length = 0; timeline.push(t0); lastEnd = t1; }
    timeline.push(Math.min(Math.max(lastEnd, timeline.at(-1)), t1 + GAP_SEC * 1000));
    const at = (frac) => {
      const x = Math.min(Math.max(frac, 0), 1) * (timeline.length - 1);
      const lo = Math.floor(x), hi = Math.min(lo + 1, timeline.length - 1);
      return timeline[lo] + (timeline[hi] - timeline[lo]) * (x - lo);
    };
    const toks = s.text.split(/\s+/).filter(Boolean);
    const total = toks.reduce((n, w) => n + Math.max(letters(w).length, 1), 0);
    let done = 0;
    for (const w of toks) {
      const n = Math.max(letters(w).length, 1);
      const text = w.replace(/^[^A-Za-z0-9']+|[^A-Za-z0-9'?%]+$/g, "");
      if (text) words.push({ text, startMs: Math.round(at(done / total)), endMs: Math.round(at((done + n) / total)), end: /[.!?,;:]$/.test(w) });
      done += n;
    }
    if (words.length) words.at(-1).end = true;
  });

  // 3. footage per scene
  resetUsed();
  const { avoid, kept } = keepClips(scenes);
  const outScenes = [];
  for (let i = 0; i < scenes.length; i++) {
    const s = scenes[i];
    const t = sceneTimes[i];
    const queries = [...(s.queries || []), ...(v.fallbackQueries || []), "person using laptop", "people walking city"];
    let src = null;
    // an animated scene (s.visual) is drawn by code and needs no stock clip
    const clip = s.visual ? null : kept[i] || await findClip(queries, {
      portrait, needSec: t.dur, pexelsKey: CONFIG.pexelsKey, pixabayKey: CONFIG.pixabayKey, coverrKey: CONFIG.coverrKey,
      avoid,
    });
    if (clip) {
      src = `clips/s${i}.mp4`;
      fs.copyFileSync(clip.file, path.join(job, src));
    }
    s.clip = clip?.id || null; // recorded in plan.json; add to "avoid" to swap it
    log(`scene ${i + 1}: ${s.visual ? `animation "${s.visual.type}"` : `"${queries[0]}" -> ${clip ? clip.id : "none"}${kept[i] ? " (kept)" : ""}`}`);
    const startFrame = Math.round(t.start * FPS);
    const endFrame = i === scenes.length - 1 ? Math.ceil((audioSec + 0.6) * FPS) : Math.round((t.start + t.dur) * FPS);
    outScenes.push({ src, kind: "video", startFrame, durationInFrames: endFrame - startFrame, keyword: s.keyword || "", visual: s.visual || null });
  }

  // 4. render
  const durationInFrames = outScenes.at(-1).startFrame + outScenes.at(-1).durationInFrames;
  const props = {
    aspect: portrait ? "9:16" : "16:9", fps: FPS, durationInFrames,
    audio: "voice.wav", music: fs.existsSync(path.join(job, "music.mp3")) ? "music.mp3" : null,
    title: v.hook || v.title, scenes: outScenes, words,
  };
  fs.writeFileSync(path.join(job, "props.json"), JSON.stringify(props, null, 1));
  const raw = path.join(job, "render.mp4");
  execFileSync(
    path.join(STUDIO, "node_modules/.bin/remotion"),
    ["render", "src/index.ts", "AiLeap", raw, `--props=${path.join(job, "props.json")}`,
     `--public-dir=${job}`, "--concurrency=2", "--crf=18", "--log=error"],
    { cwd: STUDIO, stdio: "inherit" },
  );

  // 5. fit under upload size limit (2-pass, 720p)
  const dest = path.join(planDir, "videos", `${v.slug}.mp4`);
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  if (fs.statSync(raw).size <= LIMIT_BYTES) {
    fs.copyFileSync(raw, dest);
  } else {
    const dur = probeDur(raw);
    const vk = Math.floor((LIMIT_BYTES * 8) / 1000 / dur * 0.93) - 128;
    const scale = portrait ? "scale=720:1280" : "scale=1280:720";
    const pl = path.join(job, "pass");
    const base = ["-i", raw, "-vf", scale, "-c:v", "libx264", "-preset", "slow", "-b:v", `${vk}k`, "-passlogfile", pl];
    ff([...base, "-pass", "1", "-an", "-f", "mp4", "/dev/null"]);
    ff([...base, "-pass", "2", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", dest]);
  }
  // contact sheet: one frame from the middle of each scene, labelled, for a visual check
  const sheet = path.join(planDir, "videos", `${v.slug}-sheet.jpg`);
  const frames = [];
  outScenes.forEach((sc, i) => {
    const t = ((sc.startFrame + sc.durationInFrames / 2) / FPS).toFixed(2);
    const f = path.join(job, `frame${i}.jpg`);
    ff(["-ss", t, "-i", raw, "-frames:v", "1", "-vf", `scale=${portrait ? 270 : 480}:-1`, f]);
    frames.push(f);
  });
  ff([...frames.flatMap((f) => ["-i", f]), "-filter_complex",
      `${frames.map((_, i) => `[${i}:v]`).join("")}xstack=inputs=${frames.length}:layout=${frames.map((_, i) => {
        const cols = portrait ? 6 : 4; const W = portrait ? 270 : 480; const H = portrait ? 480 : 270;
        return `${(i % cols) * W}_${Math.floor(i / cols) * H}`; }).join("|")}:fill=black`, sheet]);
  v.sheet = sheet;
  log(`done ${dest} ${(fs.statSync(dest).size / 1e6).toFixed(1)} MB, sheet ${sheet}`);
  return dest;
}

const planPath = path.resolve(process.argv[2]);
const only = process.argv.includes("--only") ? process.argv[process.argv.indexOf("--only") + 1] : null;
const plan = JSON.parse(fs.readFileSync(planPath, "utf8"));
const planDir = path.dirname(planPath);
const logFile = path.join(planDir, "render.log");
for (const v of plan.videos) {
  if (only && v.slug !== only) continue;
  if (!only && ["rendered", "uploaded"].includes(v.status)) continue;
  const log = (m) => { const line = `[${new Date().toISOString().slice(11, 19)}] ${v.slug}: ${m}`; console.log(line); fs.appendFileSync(logFile, line + "\n"); };
  try {
    v.file = await makeOne(v, planDir, log);
    v.status = "rendered";
    delete v.error;
  } catch (e) {
    v.status = "render_failed";
    v.error = String(e?.message || e).slice(0, 500);
    log(`FAILED ${v.error}`);
  }
  fs.writeFileSync(planPath, JSON.stringify(plan, null, 2));
}
for (const v of plan.videos) console.log(`${v.slug}: ${v.status} ${v.file || v.error || ""}`);
