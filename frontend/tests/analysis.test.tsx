import { expect, it } from "vitest";
import {
  contributions,
  initialTab,
  rangeBand,
  resolution,
  timelineDomain,
  timelineScale,
  ticks,
  waterfall,
} from "../lib/analysis";
import type { Conflict, Evidence, TemporalScope } from "../lib/types";
const scope: TemporalScope = {
  kind: "implicit_now",
  reference_date: "2026-12-15",
};
const doc = {
  valid_from: "2020-01-01",
  valid_to: null,
  published_date: "2019-06-30",
} as Evidence;
it("pads the time domain and extends open notices to the plot edge", () => {
  const d = timelineDomain([doc], scope),
    x = timelineScale(d, 10, 500);
  expect(x(doc.valid_from)).toBeGreaterThan(10);
  expect(x(null)).toBe(500);
  expect(x(scope.reference_date)).toBeLessThan(500);
  expect(d.monthly).toBe(false);
  expect(rangeBand(scope, x)).toBeNull();
});
it("places unknown validity at publication even before the earliest known start", () => {
  const d = timelineDomain([doc, { ...doc, valid_from: null }], scope);
  expect(d.min).toBeLessThan(Date.parse(doc.published_date));
  expect(d.max).toBeGreaterThan(Date.parse(scope.reference_date));
});
it("scales a year band with monthly ticks", () => {
  const range: TemporalScope = {
    kind: "explicit_range",
    start: "2023-01-01",
    end: "2023-12-31",
    reference_date: "2023-04-02",
    matched_text: "in 2023",
  };
  const d = timelineDomain([], range),
    x = timelineScale(d, 0, 800);
  expect(d.monthly).toBe(true);
  expect(ticks(d, 800).length).toBeGreaterThanOrEqual(12);
  expect(rangeBand(range, x)).toEqual({
    left: x("2023-01-01"),
    width: x("2023-12-31") - x("2023-01-01"),
    label: "in 2023",
  });
});
it("subtracts conflict penalties from the positive stack", () => {
  const result = contributions(
    { R: 1, T: 0.5, A: 0.5, E: 0.25, C: 0.5, S: 0.4 },
    { alpha: 0.3, beta: 0.1, gamma: 0.2, delta: 0.4, lambda: 0.3 },
  );
  expect(result.positive).toEqual([0.3, 0.05, 0.1, 0.1]);
  expect(result.penalty).toBe(-0.15);
  expect(result.total).toBeCloseTo(0.4);
});
it("explains authority using the actual winner, including side B", () => {
  const c = {
    resolved: true,
    resolution: "authority",
    winner: "b",
    chunk_a: "a",
    chunk_b: "b",
  } as Conflict;
  const sources = [
    { title: "Blog", authority: 0.3, chunk_id: "a" },
    { title: "Handbook", authority: 0.9, chunk_id: "b" },
  ] as Evidence[];
  expect(resolution(c, sources)).toContain(
    "Handbook (0.90) outranks Blog (0.30)",
  );
});
it.each([
  ["supersedes", "newer version"],
  ["same_issuer_recency", "same issuer"],
  [null, "Unresolved"],
] as const)("explains %s", (kind, msg) => {
  expect(
    resolution({ resolved: !!kind, resolution: kind } as Conflict, []),
  ).toContain(msg);
});
it("accumulates waterfall offsets in trace order", () => {
  const w = waterfall({ scope: 2.5, retrieve: 10, score: 0, verify: 4 });
  expect(w.stages.map((s) => s.start)).toEqual([0, 2.5, 12.5, 12.5]);
  expect(w.total).toBe(16.5);
});
it("respects a shared tab and ignores invalid tabs", () => {
  expect(initialTab("CURRENT", "?tab=scores")).toBe("Scores");
  expect(initialTab("UNSUPPORTED", "?tab=no")).toBe("Decision");
});
