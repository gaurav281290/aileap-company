// A video's working folder, only for safe slugs: the slug comes from an agent-written plan,
// and make_videos deletes this folder recursively before rendering.
import path from "node:path";

const SLUG_RE = /^[a-z0-9][a-z0-9-]{0,80}$/;

export function jobDir(planDir, slug) {
  if (!SLUG_RE.test(slug || "")) throw new Error(`unsafe video slug: ${JSON.stringify(slug)}`);
  const jobs = path.join(planDir, "jobs");
  const dir = path.join(jobs, slug);
  if (path.dirname(dir) !== jobs) throw new Error(`unsafe video slug: ${JSON.stringify(slug)}`);
  return dir;
}
