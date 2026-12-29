import assert from "node:assert/strict";
import test from "node:test";
import { overlap } from "./overlap.mjs";

const sample = {
  listings: 10,
  skills: { AWS: 4, Python: 6, SQL: 5, Git: 1 },
  pairs: [
    ["AWS", "Python", 2],
    ["Python", "SQL", 3],
  ],
};

test("pair direction and search preserve the denominator", () => {
  assert.deepEqual(
    overlap(sample, "Python").rows.map((r) => r.name),
    ["SQL", "AWS"],
  );
  assert.deepEqual(overlap(sample, "Python", " sql "), {
    total: 6,
    rows: [{ name: "SQL", count: 3, share: 0.5 }],
  });
  assert.equal(overlap(sample).rows[0].share, 0.6);
});

test("no pairs, no matches and zero totals", () => {
  assert.deepEqual(overlap(sample, "Git").rows, []);
  assert.deepEqual(overlap(sample, "", "zzz").rows, []);
  assert.deepEqual(overlap({ listings: 0, skills: {} }), {
    total: 0,
    rows: [],
  });
});
