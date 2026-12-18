import { test } from "node:test";
import assert from "node:assert/strict";
import path from "node:path";
import { jobDir } from "./safe.mjs";

test("good slug gives a folder inside jobs", () => {
  assert.equal(jobDir("/p/daily/x", "short-08-a"), path.join("/p/daily/x", "jobs", "short-08-a"));
});

test("traversal and odd slugs are refused", () => {
  for (const s of ["../../company/tools", "a/b", "A b", "", ".."]) assert.throws(() => jobDir("/p/daily/x", s));
});
