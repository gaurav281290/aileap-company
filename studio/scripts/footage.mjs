// Find and download one stock clip per scene from Pexels (if a key is set) and Pixabay.
// Prefers clips in the right orientation that are at least as long as the scene.
import fs from "node:fs";
import path from "node:path";

const CACHE = path.resolve(import.meta.dirname, "../cache/clips");
fs.mkdirSync(CACHE, { recursive: true });

const used = new Set(); // avoid repeating the same clip inside one video

async function pexels(query, portrait, key) {
  if (!key) return [];
  const u = `https://api.pexels.com/videos/search?query=${encodeURIComponent(query)}&per_page=15&orientation=${portrait ? "portrait" : "landscape"}`;
  const r = await fetch(u, { headers: { Authorization: key } });
  if (!r.ok) return [];
  const d = await r.json();
  return (d.videos || []).map((v) => {
    const files = (v.video_files || [])
      .filter((f) => f.file_type === "video/mp4" && f.width && f.height)
      .filter((f) => (portrait ? f.height >= 1280 : f.width >= 1280))
      .sort((a, b) => (a.width * a.height) - (b.width * b.height));
    const f = files[0];
    return f && { id: `pexels-${v.id}`, url: f.link, w: f.width, h: f.height, dur: v.duration, tags: (v.url || "").split("/video/")[1]?.replace(/[-/\d]+/g, " ") || "" };
  }).filter(Boolean);
}

async function pixabay(query, portrait, key) {
  if (!key) return [];
  const u = `https://pixabay.com/api/videos/?key=${key}&q=${encodeURIComponent(query)}&per_page=40&safesearch=true&video_type=film`;
  const r = await fetch(u);
  if (!r.ok) return [];
  const d = await r.json();
  return (d.hits || []).map((h) => {
    const sizes = ["medium", "large", "small"].map((k) => h.videos[k]).filter((s) => s && s.url);
    const s = portrait ? sizes.find((x) => x.height >= 1280) || sizes[0] : sizes.find((x) => x.width >= 1280) || sizes[0];
    return s && { id: `pixabay-${h.id}`, url: s.url, w: s.width, h: s.height, dur: h.duration, tags: h.tags || "" };
  }).filter(Boolean);
}

async function coverr(query, portrait, key) {
  if (!key) return [];
  const u = `https://api.coverr.co/videos?query=${encodeURIComponent(query)}&page_size=25&urls=true&api_key=${key}`;
  const r = await fetch(u);
  if (!r.ok) return [];
  const d = await r.json();
  return (d.hits || []).filter((h) => h.urls?.mp4 && !h.is_premium).map((h) => {
    const vertical = h.is_vertical === true || h.is_vertical === "True" || h.is_vertical === "true";
    const w = Number(h.max_width) || (vertical ? 1080 : 1920);
    const hh = Number(h.max_height) || (vertical ? 1920 : 1080);
    const tags = [h.title, h.description, ...(Array.isArray(h.tags) ? h.tags : [String(h.tags)])].join(" ");
    return { id: `coverr-${h.id}`, url: h.urls.mp4, w, h: hh, dur: Number(h.duration) || 10, tags };
  });
}

const STOP = new Set(["a", "an", "the", "of", "on", "in", "and", "with", "for", "to", "at", "close", "up"]);
function relevance(c, query) {
  const tags = c.tags.toLowerCase();
  const words = query.toLowerCase().split(/\s+/).filter((w) => w && !STOP.has(w));
  if (!words.length) return 0;
  const hit = words.filter((w) => tags.includes(w) || tags.includes(w.replace(/s$/, ""))).length;
  return hit / words.length; // 0..1
}

function score(c, portrait, needSec, query) {
  let s = relevance(c, query) * 12;
  const isPortrait = c.h > c.w;
  if (isPortrait === portrait) s += 2;
  if (c.dur >= needSec) s += 3; else s -= (needSec - c.dur);
  if (c.id.startsWith("pexels") || c.id.startsWith("coverr")) s += 1; // more modern, cinematic footage
  return s;
}

async function download(c) {
  const file = path.join(CACHE, `${c.id}.mp4`);
  if (!fs.existsSync(file)) {
    const r = await fetch(c.url);
    if (!r.ok) throw new Error(`download ${r.status}`);
    fs.writeFileSync(file, Buffer.from(await r.arrayBuffer()));
  }
  return file;
}

/**
 * queries: ordered list of search phrases for this scene (most specific first)
 * returns absolute path to a cached mp4, or null
 */
export async function findClip(queries, { portrait, needSec, pexelsKey, pixabayKey, coverrKey, avoid = [] }) {
  for (const q of queries) {
    const cands = [...(await pexels(q, portrait, pexelsKey)), ...(await coverr(q, portrait, coverrKey)), ...(await pixabay(q, portrait, pixabayKey))]
      .filter((c) => !used.has(c.id) && !avoid.includes(c.id));
    if (!cands.length) continue;
    for (const c of cands) c.score = score(c, portrait, needSec, q);
    cands.sort((a, b) => b.score - a.score);
    // need at least half the query words in the clip's tags, else try the next (broader) query
    if (relevance(cands[0], q) < 0.66 && q !== queries.at(-1)) continue;
    const top = cands.filter((c) => c.score >= cands[0].score - 1.5);
    // a little variety among the top results
    const pick = top[Math.floor(Math.random() * Math.min(3, top.length))];
    used.add(pick.id);
    try {
      const file = await download(pick);
      return { file, id: pick.id };
    } catch {
      continue;
    }
  }
  return null;
}

export function resetUsed() {
  used.clear();
}
