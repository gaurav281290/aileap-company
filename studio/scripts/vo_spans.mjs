// Voice a list of spans with Kokoro; writes vo.wav + spans.json (exact span times) into the given folder.
import fs from "node:fs"; import path from "node:path";
import { KokoroTTS } from "kokoro-js";
import { loadConfig } from "./config.mjs";
const dir = process.argv[2];
const spans = JSON.parse(fs.readFileSync(path.join(dir, "script.json"), "utf8"));
const cfg = loadConfig();
const tts = await KokoroTTS.from_pretrained("onnx-community/Kokoro-82M-v1.0-ONNX", { dtype: "q8", device: "cpu" });
const parts = []; let rate = 24000;
for (const s of spans) { const a = await tts.generate(s.say || s.text, { voice: cfg.voice || "am_michael", speed: 1.0 }); rate = a.sampling_rate; parts.push(a.audio); }
const trim = (p) => { let a = 0, b = p.length; while (a < b && Math.abs(p[a]) < 0.01) a++; while (b > a && Math.abs(p[b - 1]) < 0.01) b--; return p.subarray(Math.max(0, a - 240), Math.min(p.length, b + 480)); };
const out = []; const times = []; let off = Math.round(0.04 * rate);
parts.forEach((p0, i) => { const p = trim(p0); if (i) off += Math.round((spans[i].beat ? 0.42 : 0.2) * rate); times.push([off / rate, (off + p.length) / rate]); out.push([off, p]); off += p.length; });
const all = new Float32Array(off + Math.round(0.05 * rate)); for (const [o, p] of out) all.set(p, o);
const buf = Buffer.alloc(44 + all.length * 2);
buf.write("RIFF", 0); buf.writeUInt32LE(36 + all.length * 2, 4); buf.write("WAVE", 8); buf.write("fmt ", 12); buf.writeUInt32LE(16, 16); buf.writeUInt16LE(1, 20); buf.writeUInt16LE(1, 22);
buf.writeUInt32LE(rate, 24); buf.writeUInt32LE(rate * 2, 28); buf.writeUInt16LE(2, 32); buf.writeUInt16LE(16, 34); buf.write("data", 36); buf.writeUInt32LE(all.length * 2, 40);
for (let i = 0; i < all.length; i++) buf.writeInt16LE(Math.round(Math.max(-1, Math.min(1, all[i])) * 32767), 44 + i * 2);
fs.writeFileSync(path.join(dir, "vo.wav"), buf);
fs.writeFileSync(path.join(dir, "spans.json"), JSON.stringify({ times, duration: all.length / rate }));
console.log("voice", (all.length / rate).toFixed(2), "s");
