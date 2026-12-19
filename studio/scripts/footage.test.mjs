import { test, beforeEach } from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { findClip, keepClips, resetUsed } from "./footage.mjs";

beforeEach(() => resetUsed());
const clip = (id, tags) => ({ id, tags, w: 1920, h: 1080, dur: 20 });
const opts = (db, extra = {}) => ({ portrait: false, needSec: 5, search: async (q) => db[q] || [], fetchClip: async (c) => `/x/${c.id}.mp4`, ...extra });

test("no good match: takes the closest clip, not the last query's junk", async () => {
  const db = { "man reading newspaper cafe": [clip("near", "man, cafe, coffee")], "person using laptop": [clip("junk", "purple, tunnel")] };
  assert.equal((await findClip(Object.keys(db), opts(db))).id, "near");
});

test("a good match on a later query beats a weak match on an earlier one", async () => {
  const db = { "man reading newspaper cafe": [clip("weak", "cafe")], "person laptop": [clip("good", "person, laptop")] };
  assert.equal((await findClip(Object.keys(db), opts(db))).id, "good");
});

test("a failed download falls back to another clip", async () => {
  const db = { "person laptop": [clip("a", "person, laptop"), clip("b", "person, laptop")] };
  const fetchClip = async (c) => { if (c.id === "a") throw new Error("404"); return c.id; };
  assert.equal((await findClip(["person laptop"], opts(db, { fetchClip }))).id, "b");
});

test("nothing found returns null", async () => {
  assert.equal(await findClip(["x"], opts({})), null);
});

test("re-render keeps good clips, and rejected ones are rejected everywhere", async () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "clips-"));
  for (const id of ["p-1", "p-2", "p-3"]) fs.writeFileSync(path.join(dir, `${id}.mp4`), "");
  const { avoid, kept } = keepClips(
    [{ clip: "p-1" }, { clip: "p-2", avoid: ["p-2"] }, { clip: "p-2" }, { clip: "gone" }, { clip: "../p-3" }, {}], { cacheDir: dir });
  assert.deepEqual(avoid, ["p-2"]);
  assert.deepEqual(kept.map((k) => k?.id ?? null), ["p-1", null, null, null, null, null]);
  const db = { person: [clip("p-1", "person"), clip("p-2", "person"), clip("p-9", "person")] };
  assert.equal((await findClip(["person"], opts(db, { avoid }))).id, "p-9");
});
