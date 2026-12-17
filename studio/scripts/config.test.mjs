import { test } from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { loadConfig } from "./config.mjs";

const emptyDir = () => fs.mkdtempSync(path.join(os.tmpdir(), "cfg-"));

test("env key wins when there is no config file", () => {
  const cfg = loadConfig({ dir: emptyDir(), env: { PIXABAY_KEY: "abc" } });
  assert.equal(cfg.pixabayKey, "abc");
});

test("defaults when neither file nor env", () => {
  const cfg = loadConfig({ dir: emptyDir(), env: {} });
  assert.equal(cfg.pixabayKey, "");
  assert.equal(cfg.coverrKey, "");
  assert.equal(cfg.voice, "am_michael");
});

test("env overrides the file, file fills the rest", () => {
  const dir = emptyDir();
  fs.writeFileSync(path.join(dir, "config.json"), JSON.stringify({ pixabayKey: "file", coverrKey: "c", speed: 1.08 }));
  const cfg = loadConfig({ dir, env: { PIXABAY_KEY: "env" } });
  assert.equal(cfg.pixabayKey, "env");
  assert.equal(cfg.coverrKey, "c");
  assert.equal(cfg.speed, 1.08);
});
