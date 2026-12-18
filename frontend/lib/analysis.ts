import type {
  AnswerStatus,
  Conflict,
  Evidence,
  Meta,
  ScoreBreakdown,
  TemporalScope,
} from "./types";

export const tabs = [
  "Evidence",
  "Timeline",
  "Scores",
  "Conflicts",
  "Verification",
  "Decision",
  "Trace",
] as const;
export type Tab = (typeof tabs)[number];
const defaults: Record<AnswerStatus, Tab> = {
  CURRENT: "Evidence",
  INSUFFICIENT: "Evidence",
  CONTESTED: "Conflicts",
  OUTDATED: "Timeline",
  PERIOD_SPECIFIC: "Timeline",
  UNSUPPORTED: "Decision",
};
export function initialTab(status: AnswerStatus, search: string) {
  const value = new URLSearchParams(search).get("tab")?.toLowerCase();
  return tabs.find((t) => t.toLowerCase() === value) ?? defaults[status];
}

const day = 86400000;
/** §8.2. Include the publication point for unknown starts and both edges of the query. */
export function timelineDomain(
  items: Pick<Evidence, "published_date" | "valid_from" | "valid_to">[],
  scope: TemporalScope,
) {
  const dates = [
    scope.reference_date,
    scope.start,
    scope.end,
    ...items.flatMap((e) => [e.valid_from ?? e.published_date, e.valid_to]),
  ]
    .filter((d): d is string => !!d)
    .map(Date.parse);
  const start = Math.min(...dates),
    end = Math.max(...dates);
  const pad = Math.max(31 * day, (end - start) * 0.06);
  const anniversary = new Date(start);
  anniversary.setUTCFullYear(anniversary.getUTCFullYear() + 3);
  return {
    min: start - pad,
    max: end + pad,
    monthly: end < anniversary.getTime(),
  };
}
/** §8.2. A linear UTC time scale with the open interval ending at the plot edge. */
export function timelineScale(
  domain: ReturnType<typeof timelineDomain>,
  left: number,
  right: number,
) {
  return (d: string | null) =>
    d === null
      ? right
      : left +
        ((right - left) * (Date.parse(d) - domain.min)) /
          (domain.max - domain.min);
}
export function rangeBand(
  scope: TemporalScope,
  x: ReturnType<typeof timelineScale>,
) {
  if (scope.kind !== "explicit_range" || !scope.start || !scope.end)
    return null;
  return {
    left: x(scope.start),
    width: Math.max(1, x(scope.end) - x(scope.start)),
    label: scope.matched_text || scope.start + " – " + scope.end,
  };
}
export function ticks(
  domain: ReturnType<typeof timelineDomain>,
  width: number,
) {
  const d = new Date(domain.min);
  d.setUTCHours(0, 0, 0, 0);
  d.setUTCDate(1);
  if (!domain.monthly) d.setUTCMonth(0);
  const result: string[] = [];
  while (+d <= domain.max) {
    if (+d >= domain.min) result.push(d.toISOString().slice(0, 10));
    d.setUTCMonth(d.getUTCMonth() + (domain.monthly ? 1 : 12));
  }
  const stride = Math.max(
    1,
    Math.ceil((result.length * (domain.monthly ? 68 : 44)) / width),
  );
  return result.map((date, i) => ({
    date,
    label:
      i % stride
        ? ""
        : new Date(date).toLocaleDateString("en-GB", {
            year: domain.monthly ? "2-digit" : "numeric",
            month: domain.monthly ? "short" : undefined,
            timeZone: "UTC",
          }),
  }));
}
/** §8.1. Stack positive terms independently of the signed penalty. */
export function contributions(s: ScoreBreakdown, w: Meta["weights"]) {
  const positive = [w.alpha * s.R, w.beta * s.T, w.gamma * s.A, w.delta * s.E];
  const penalty = -w.lambda * s.C;
  return {
    positive,
    penalty,
    total: positive.reduce((a, b) => a + b, 0) + penalty,
  };
}
export function resolution(c: Conflict, items: Evidence[]) {
  if (!c.resolved) return "Unresolved: equally authoritative sources disagree.";
  if (c.resolution === "supersedes")
    return "Resolved: the newer version supersedes the older one.";
  if (c.resolution === "same_issuer_recency")
    return "Resolved: same issuer, newer notice wins.";
  const winner = items.find((e) => e.chunk_id === c.winner);
  const loser = items.find(
    (e) => e.chunk_id === (c.winner === c.chunk_a ? c.chunk_b : c.chunk_a),
  );
  const name = (e: Evidence) => e.title + " (" + e.authority.toFixed(2) + ")";
  return winner && loser
    ? "Resolved by authority: " +
        name(winner) +
        " outranks " +
        name(loser) +
        "."
    : "Resolved by authority: the higher-authority source wins.";
}
/** §7. Each sequential stage starts after all preceding durations. */
export function waterfall(times: Record<string, number>) {
  let total = 0;
  const stages = Object.entries(times).map(([name, ms]) => {
    const start = total;
    total += ms;
    return { name, ms, start };
  });
  return { total, stages };
}
