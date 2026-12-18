import { useId, useState } from "react";
import { Check, X, Copy, Download, Minus } from "lucide-react";
import type { AskResponse, Evidence, Meta } from "../lib/types";
import { contributions, resolution, waterfall } from "../lib/analysis";
import { format, Cite } from "./Notice";

type Props = { response: AskResponse };
type Weights = Meta["weights"];
const factors = {
  R: "Relevance to the question",
  T: "Fit with the requested date",
  A: "Authority of the source",
  E: "Whether the passage answers the question",
  C: "Penalty for unresolved conflicts",
  S: "Final score after the penalty",
};
const keys = Object.keys(factors) as (keyof typeof factors)[];
const shades = [
  "var(--ink)",
  "color-mix(in srgb,var(--ink) 72%,var(--paper))",
  "color-mix(in srgb,var(--ink) 38%,var(--paper))",
  "color-mix(in srgb,var(--ink) 16%,var(--paper))",
];
function ContributionBar({
  item,
  weights,
}: {
  item: Evidence;
  weights: Weights;
}) {
  const { positive, penalty, total } = contributions(item.scores, weights);
  const x = (value: number) =>
    (100 * (value + weights.lambda)) / (1 + weights.lambda) + "%";
  const size = (v: number) => (100 * v) / (1 + weights.lambda) + "%";
  const id = useId();
  return (
    <svg
      role="img"
      aria-label={
        "Weighted contributions " +
        positive.map((v, i) => keys[i] + " " + v.toFixed(3)).join(", ") +
        ", penalty " +
        penalty.toFixed(3) +
        ", total " +
        total.toFixed(3)
      }
      width="100%"
      height={56}
    >
      <defs>
        <pattern id={id} width="6" height="6" patternUnits="userSpaceOnUse">
          <path
            d="M-1 1L1 -1 M0 6L6 0 M5 7L7 5"
            stroke="var(--accent)"
            strokeWidth="2"
          />
        </pattern>
      </defs>
      <rect y="20" width="100%" height="24" fill="var(--bg)" />
      <rect
        y="20"
        x={x(penalty)}
        width={size(-penalty)}
        height="24"
        fill={"url(#" + id + ")"}
      />
      {positive.map((v, i) => {
        const start = positive.slice(0, i).reduce((a, b) => a + b, 0);
        return (
          <g key={i}>
            <rect
              x={x(start)}
              y="20"
              width={size(v)}
              height="24"
              fill={shades[i]}
            />
            {v > 0.085 && (
              <text
                x={x(start + v / 2)}
                y="36"
                textAnchor="middle"
                fill={i < 2 ? "var(--paper)" : "var(--ink)"}
              >
                {keys[i]}
              </text>
            )}
          </g>
        );
      })}
      <line x1={x(0)} x2={x(0)} y1={15} y2={50} stroke="var(--ink)" />
      <text x={x(0)} y="12" textAnchor="middle" fill="var(--muted)">
        0
      </text>
      <line
        x1={x(total)}
        x2={x(total)}
        y1={14}
        y2={50}
        stroke="var(--paper)"
        strokeWidth={4}
      />
      <line
        x1={x(total)}
        x2={x(total)}
        y1={14}
        y2={50}
        stroke="var(--accent)"
        strokeWidth={2}
      />
      <text
        x={x(total)}
        y={12}
        textAnchor={total > 0.88 ? "end" : "start"}
        fill="var(--accent)"
      >
        ▼ S
      </text>
    </svg>
  );
}
export function Scores({
  response: r,
  weights: w,
}: Props & { weights?: Weights }) {
  const [include, set] = useState(false);
  const items = include ? [...r.evidence, ...r.set_aside] : r.evidence;
  return (
    <section className="notice analysis">
      <div className="panelHead">
        <h2>Ranking scores</h2>
        <label>
          <input
            type="checkbox"
            checked={include}
            onChange={(e) => set(e.target.checked)}
          />{" "}
          Include set aside ({r.set_aside.length})
        </label>
      </div>
      <p className="equation">
        S = αR + βT + γA + δE − λC
        <br />
        {w
          ? "S = " +
            w.alpha +
            "R + " +
            w.beta +
            "T + " +
            w.gamma +
            "A + " +
            w.delta +
            "E − " +
            w.lambda +
            "C"
          : "Waiting for ranking weights"}
      </p>
      <div className="factorKey">
        {keys.map((k, i) => (
          <button key={k} aria-label={k + " · " + factors[k]}>
            <span style={{ background: shades[i] }} />
            {k}
            <span role="tooltip">{factors[k]}</span>
          </button>
        ))}
      </div>
      {!items.length && <p>No selected evidence to score.</p>}
      {items.map((e) => (
        <article
          className={"scoreRow " + (e.set_aside_reason ? "muted" : "")}
          key={e.chunk_id}
        >
          <div className="panelHead">
            <b>
              {e.id ? "[" + e.id + "] " : "Set aside · "}
              {e.title}
            </b>
            <small>S {e.scores.S.toFixed(3)}</small>
          </div>
          {w && <ContributionBar item={e} weights={w} />}
          <table aria-label={"Raw scores for " + e.title}>
            <thead>
              <tr>
                {keys.map((k) => (
                  <th key={k} title={factors[k]}>
                    {k}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              <tr>
                {keys.map((k) => (
                  <td key={k}>{e.scores[k].toFixed(3)}</td>
                ))}
              </tr>
            </tbody>
          </table>
        </article>
      ))}
    </section>
  );
}
function Gauge({
  value,
  threshold = false,
}: {
  value: number;
  threshold?: boolean;
}) {
  return (
    <div className="gauge">
      <svg
        role="img"
        aria-label={
          (value * 100).toFixed(1) + "%" + (threshold ? ", threshold 50%" : "")
        }
        width="100%"
        height="16"
      >
        <rect width="100%" height="7" y={5} rx={2} fill="var(--line)" />
        <rect
          width={value * 100 + "%"}
          height="7"
          y={5}
          rx={2}
          fill={threshold && value < 0.5 ? "var(--orange)" : "var(--seal)"}
        />
        {threshold && (
          <line
            x1="50%"
            x2="50%"
            y1="1"
            y2="16"
            stroke="var(--ink)"
            strokeWidth="2"
          />
        )}
      </svg>
      <small>{(value * 100).toFixed(1)}%</small>
    </div>
  );
}
export function Conflicts({ response: r }: Props) {
  const items = [...r.evidence, ...r.set_aside];
  if (!r.conflicts.length)
    return (
      <section className="notice analysis">
        <h2>No conflicts among the evidence</h2>
        <p>
          Sources must be in force at the same time and address the same topic
          to be compared.
        </p>
      </section>
    );
  return (
    <>
      {r.conflicts.map((c) => (
        <article className="notice analysis" key={c.chunk_a + "|" + c.chunk_b}>
          <div className="panelHead">
            <h2>{c.resolved ? "Resolved" : "Unresolved"} conflict</h2>
            <small>Contradiction probability</small>
          </div>
          <Gauge value={c.contradiction_prob} />
          <div className="sides">
            {[c.chunk_a, c.chunk_b].map((id, i) => {
              const e = items.find((item) => item.chunk_id === id);
              const winner = id === c.winner;
              return (
                <section key={id} className={winner ? "winner" : ""}>
                  <small>
                    {winner
                      ? "Winner"
                      : (e?.set_aside_reason?.replaceAll("_", " ") ??
                        "Position " + (i + 1))}
                  </small>
                  <h3>
                    {e?.id ? "[" + e.id + "] " : ""}
                    {e?.title ?? id}
                  </h3>
                  {e && (
                    <>
                      <p>
                        {e.issuer} · {format(e.published_date)}
                      </p>
                      <span className="badge">
                        {e.source_type.replaceAll("_", " ")} · A{" "}
                        {e.authority.toFixed(2)}
                      </span>
                    </>
                  )}
                  <blockquote>
                    {i === 0 ? c.sentence_a : c.sentence_b}
                  </blockquote>
                </section>
              );
            })}
          </div>
          <p className="finding">{resolution(c, items)}</p>
        </article>
      ))}
    </>
  );
}
export function Verification({ response: r }: Props) {
  const v = r.verification;
  if (!v)
    return <p className="notice">No verification was run for this answer.</p>;
  return (
    <section className="notice analysis">
      <h2>Claim verification</h2>
      <dl className="stats">
        {Object.entries({
          "Support rate": (100 * v.support_rate).toFixed(1) + "%",
          Passed: v.passed,
          Regenerated: v.regenerated,
          "Fallback used": v.regenerated && !v.passed,
        }).map(([k, val]) => (
          <div key={k}>
            <dt>{k}</dt>
            <dd>{typeof val === "boolean" ? (val ? "Yes" : "No") : val}</dd>
          </div>
        ))}
      </dl>
      <small>Entailment · The tick marks the 50% support threshold.</small>
      {v.claims.map((c, i) => {
        const meta = c.kind === "meta";
        const Icon = meta ? Minus : c.supported ? Check : X;
        const item = r.evidence.find((e) => e.id === c.evidence_id);
        return (
          <article className={"claim " + (meta ? "muted" : "")} key={i}>
            <div className="byline">
              <Icon size={17} />
              <b>
                {meta
                  ? "Meta · not checked"
                  : c.supported
                    ? "Factual · supported"
                    : "Factual · unsupported"}
              </b>
              {c.citation_repaired && (
                <span className="badge">citation repaired</span>
              )}
            </div>
            <p>
              {c.text} {item && <Cite item={item} />}
            </p>
            {!meta && <Gauge value={c.entailment} threshold />}
          </article>
        );
      })}
    </section>
  );
}
export function Trace({ response: r, meta }: Props & { meta?: Meta | null }) {
  const [message, set] = useState("");
  const t = r.trace;
  const { stages, total } = waterfall(t?.timings_ms ?? {});
  const json = JSON.stringify(r, null, 2);
  const pct = (n: number) => (100 * n) / (total || 1) + "%";
  return (
    <section className="notice analysis">
      <div className="panelHead">
        <h2>Pipeline trace</h2>
        <div className="exports">
          <button
            className="outline"
            onClick={async () => {
              try {
                await navigator.clipboard.writeText(json);
                set("Copied");
              } catch {
                set("Clipboard unavailable. Download the JSON instead.");
              }
            }}
          >
            <Copy /> Copy JSON
          </button>
          <button
            className="outline"
            onClick={() => {
              const link = document.createElement("a");
              link.href = URL.createObjectURL(
                new Blob([json], { type: "application/json" }),
              );
              link.download = "chronoverity-answer.json";
              link.click();
              setTimeout(() => URL.revokeObjectURL(link.href), 1000);
            }}
          >
            <Download />
            Download JSON
          </button>
        </div>
      </div>
      <div role="status">{message}</div>
      {!t ? (
        <p>No trace was returned.</p>
      ) : (
        <>
          <dl className="stats">
            {Object.entries({
              "Total time": total.toFixed(1) + " ms",
              Candidates: t.candidates_first_stage,
              "Set aside": t.set_aside_count,
            }).map(([k, v]) => (
              <div key={k}>
                <dt>{k}</dt>
                <dd>{v}</dd>
              </div>
            ))}
          </dl>
          {stages.map((s) => (
            <div className="stage" key={s.name}>
              <span>{s.name}</span>
              <svg
                width="100%"
                height={18}
                role="img"
                aria-label={s.name + " starts at " + s.start.toFixed(2) + " ms"}
              >
                <rect width="100%" height="18" fill="var(--bg)" />
                <rect
                  x={pct(s.start)}
                  width={pct(s.ms)}
                  height={18}
                  fill="var(--seal)"
                />
              </svg>
              <span>{s.ms.toFixed(2)} ms</span>
            </div>
          ))}
          <h3>Models</h3>
          {!meta && <p>Model metadata unavailable.</p>}
          <dl>
            {Object.entries({ ...meta?.models, LLM: t.llm_model }).map(
              ([k, v]) => (
                <div key={k}>
                  <dt>{k}</dt>
                  <dd>
                    {k === "classifier" && !r.status_decision.classifier_status
                      ? "Not used"
                      : v || "Not used"}
                  </dd>
                </div>
              ),
            )}
          </dl>
        </>
      )}
    </section>
  );
}
