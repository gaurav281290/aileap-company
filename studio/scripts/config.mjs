// Studio settings: studio/config.json (local, never committed) overridden by env vars.
// In GitHub Actions the API keys come only from secrets (PIXABAY_KEY, COVERR_KEY, PEXELS_KEY).
import fs from "node:fs";
import path from "node:path";

const ENV_KEYS = { pixabayKey: "PIXABAY_KEY", coverrKey: "COVERR_KEY", pexelsKey: "PEXELS_KEY" };

export function loadConfig({ dir = path.resolve(import.meta.dirname, ".."), env = process.env } = {}) {
  const file = path.join(dir, "config.json");
  const fromFile = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, "utf8")) : {};
  const cfg = { voice: "am_michael", speed: 1.05, pixabayKey: "", coverrKey: "", pexelsKey: "", ...fromFile };
  for (const [k, name] of Object.entries(ENV_KEYS)) if (env[name]) cfg[k] = env[name];
  return cfg;
}
