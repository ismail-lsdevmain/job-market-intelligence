import test from "node:test";
import assert from "node:assert/strict";
import { gaps } from "./gaps.mjs";

test("coverage weights mentions and orders missing skills by count then name", () => {
  const skills = { SQL: 3, Python: 5, Git: 3, AWS: 4 };
  assert.deepEqual(gaps(skills, new Set(["Python", "Java"])), {
    total: 15,
    covered: 5,
    percent: 33,
    missing: [
      ["AWS", 4],
      ["Git", 3],
      ["SQL", 3],
    ],
  });
  assert.equal(gaps(skills, new Set()).percent, 0);
  assert.equal(gaps(skills, new Set(Object.keys(skills))).percent, 100);
});

test("empty counts cannot produce NaN or suggestions", () => {
  assert.deepEqual(gaps({ SQL: 0 }, new Set()), {
    total: 0,
    covered: 0,
    percent: 0,
    missing: [],
  });
});
