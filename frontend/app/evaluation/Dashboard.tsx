"use client";
import { useState } from "react";
import { Resource, read } from "../../components/Resource";
import "./dashboard.css";
type Interval = [number, number];
type Metric = { accuracy: number; macro_f1: number };
type Model = Metric & {
  accuracy_ci: Interval;
  macro_f1_ci: Interval;
  mean_latency_ms: number;
  per_class_f1: Record<string, number>;
  confusion_matrix: number[][];
};
type Training = { test: Metric; val: Metric };
type Probe = Record<
  string,
  { total: number; correct: number; correct_changes: number }
>;
type Tuning = {
  questions: number;
  mode: string;
  threshold: number;
  rules: number;
  grid: Record<string, number>;
};
type Evaluation = {
  questions: number;
  bootstrap: { resamples: number; confidence: number };
  labels: string[];
  configurations: Record<string, Model>;
  generation: {
    answered: number;
    targets: number;
    answer_contains_accuracy: number | null;
    citation_validity: number;
    mean_support_rate: number | null;
    fallback_rate: number | null;
  } | null;
  generation_missing_ids: string[];
};
type Retrieval = {
  queries: number;
  configurations: Record<
    string,
    {
      recall_1: number;
      recall_5: number;
      mrr: number;
      wrongly_set_aside: number;
    }
  >;
};
const names: Record<string, string> = {
  vanilla: "Plain RAG",
  "+temporal": "+ Temporal",
  "+authority+conflict": "+ Authority & conflict",
  "full-rules": "Full rules",
  "classifier-v1-only": "Classifier v1",
  "classifier-only": "Classifier v2",
  "full-hybrid": "ChronoVerity",
};
const pct = (v: number | null) =>
  v == null ? "Unavailable" : (100 * v).toFixed(1) + "%";
async function load() {
  const [report, v1, v2, tuning, probes, retrieval, calibration] =
    await Promise.all([
      read<Evaluation>("eval/latest"),
      read<Training>("eval/classifier_training_metrics"),
      read<Training>("eval/classifier_v2_training_metrics"),
      read<Tuning>("eval/hybrid_tuning"),
      read<{ fresh: Probe; frozen: Probe }>("eval/probe_comparison"),
      read<Retrieval>("eval/retrieval_check"),
      read<{ thresholds: Record<string, number> }>("eval/calibration"),
    ]);
  return { report, v1, v2, tuning, probes, retrieval, calibration };
}
function Estimate({
  value,
  interval: [low, high],
}: {
  value: number;
  interval: Interval;
}) {
  const x = (n: number) => 100 * n + "%";
  return (
    <div className="estimate">
      <svg height="22" width="100%" aria-hidden="true">
        <line x1="0" x2="100%" y1={11} y2={11} stroke="var(--line)" />
        <g stroke="currentColor" strokeWidth="2">
          <line x1={x(low)} x2={x(high)} y1={11} y2={11} />
          {[low, high].map((n, i) => (
            <line key={i} x1={x(n)} x2={x(n)} y1={6} y2={16} />
          ))}
        </g>
        <circle cx={x(value)} cy={11} r={5} fill="currentColor" />
      </svg>
      <span>
        {value.toFixed(3)}{" "}
        <small>
          ({low.toFixed(3)}–{high.toFixed(3)})
        </small>
      </span>
    </div>
  );
}
function Matrix({ report: r }: { report: Evaluation }) {
  const [rules, set] = useState(false);
  const matrix =
    r.configurations[rules ? "full-rules" : "full-hybrid"].confusion_matrix;
  const max = Math.max(1, ...matrix.flat());
  return (
    <>
      <div className="panelHead">
        <h2>Confusion matrix</h2>
        <button className="outline" onClick={() => set(!rules)}>
          Show {rules ? "full hybrid" : "full rules"}
        </button>
      </div>
      <p>
        {rules ? "Full rules" : "Full hybrid"} · Rows show the expected status.
        Columns show the prediction.
      </p>
      <div
        className="dataScroll"
        role="region"
        aria-label="Confusion matrix"
        tabIndex={0}
      >
        <table className="matrix">
          <thead>
            <tr>
              <th scope="col">Expected</th>
              {r.labels.map((s) => (
                <th key={s} scope="col">
                  {s.replace("_", " ")}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {matrix.map((row, i) => (
              <tr key={r.labels[i]}>
                <th scope="row">{r.labels[i]}</th>
                {row.map((n, j) => (
                  <td
                    key={j}
                    style={{
                      background: n
                        ? "color-mix(in srgb,var(--" +
                          (i === j ? "seal" : "accent") +
                          ") " +
                          Math.round((n / max) * 22 + 5) +
                          "%,var(--paper))"
                        : undefined,
                    }}
                  >
                    {n}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
function TuningChart({ data: d }: { data: Tuning }) {
  const rows = Object.entries(d.grid)
    .map(([k, v]) => [Number(k), v])
    .sort((a, b) => a[0] - b[0]);
  if (!rows.length) return <p>No validation scores available.</p>;
  const low = Math.min(d.rules, ...rows.map((r) => r[1])) - 0.03,
    high = Math.max(d.rules, ...rows.map((r) => r[1])) + 0.03;
  const x = (i: number) => 65 + (i * 590) / Math.max(1, rows.length - 1);
  const y = (v: number) => 25 + (155 * (high - v)) / (high - low);
  return (
    <>
      <h2>Choosing a confidence threshold</h2>
      <p>
        Validation macro-F1 on {d.questions} questions. The selected mode was{" "}
        {d.mode} at {d.threshold.toFixed(2)}.
      </p>
      <div
        className="dataScroll"
        role="region"
        aria-label="Confidence threshold chart"
        tabIndex={0}
      >
        <svg
          className="tuning"
          viewBox="0 0 700 222"
          role="img"
          aria-label={
            "Validation macro-F1 by threshold. Rules " +
            d.rules +
            ". " +
            rows.map(([t, v]) => t + " at " + v).join(", ")
          }
        >
          <line
            x1="55"
            x2="680"
            y1={y(d.rules)}
            y2={y(d.rules)}
            stroke="var(--accent)"
            strokeDasharray="6 4"
          />
          <text x="2" y={y(d.rules) + 4} fill="var(--accent)">
            Rules
          </text>
          <polyline
            points={rows.map(([, v], i) => x(i) + "," + y(v)).join(" ")}
            fill="none"
            stroke="var(--seal)"
            strokeWidth={2}
          />
          {rows.map(([t, v], i) => (
            <g key={t}>
              <circle
                cx={x(i)}
                cy={y(v)}
                r={t === d.threshold ? 7 : 4}
                fill={t === d.threshold ? "var(--accent)" : "var(--seal)"}
              />
              <text
                textAnchor="middle"
                x={x(i)}
                y={y(v) - 13}
                fill="var(--ink)"
              >
                {v.toFixed(3)}
              </text>
              <text x={x(i)} y="201" textAnchor="middle" fill="var(--muted)">
                {t.toFixed(2)}
              </text>
            </g>
          ))}
        </svg>
      </div>
      <small>
        Horizontal axis · Confidence threshold. Dashed line · Rules baseline{" "}
        {d.rules.toFixed(3)}.
      </small>
    </>
  );
}
function overlap(a: Interval, b: Interval) {
  return a[1] >= b[0] && b[1] >= a[0];
}
function Results({ data }: { data: Awaited<ReturnType<typeof load>> }) {
  const { report: r, tuning, v1, v2, probes, retrieval, calibration } = data;
  const c = r.configurations,
    plain = c?.vanilla,
    hybrid = c?.["full-hybrid"],
    rules = c?.["full-rules"],
    g = r.generation;
  if (!r.questions || !plain || !hybrid || !rules)
    return <p className="notice">No complete evaluation is available yet.</p>;
  const selected = [
    "vanilla",
    "full-rules",
    "classifier-only",
    "full-hybrid",
  ].filter((k) => c[k]);
  const confidence = Math.round(100 * r.bootstrap.confidence) + "%";
  return (
    <>
      <p className="intro">
        Answer status accuracy on {r.questions} handwritten test questions
      </p>
      <div className="headline">
        {[
          ["Plain RAG", pct(plain.accuracy)],
          ["ChronoVerity", pct(hybrid.accuracy)],
        ].map(([k, v]) => (
          <div key={k}>
            <span>{k}</span>
            <strong>{v}</strong>
          </div>
        ))}
      </div>
      <section className="notice analysis">
        <h2>Configuration comparison</h2>
        <p>
          Dots show estimates and whiskers show {confidence} confidence
          intervals. Latency excludes answer generation and verification.
        </p>
        <div
          className="dataScroll"
          role="region"
          aria-label="Configuration comparison"
          tabIndex={0}
        >
          <table>
            <thead>
              <tr>
                <th>Configuration</th>
                <th className="metric">Accuracy</th>
                <th className="metric">Macro-F1</th>
                <th>Mean latency</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(c).map(([k, m]) => (
                <tr key={k}>
                  <th scope="row">{names[k] ?? k}</th>
                  <td>
                    <Estimate value={m.accuracy} interval={m.accuracy_ci} />
                  </td>
                  <td>
                    <Estimate value={m.macro_f1} interval={m.macro_f1_ci} />
                  </td>
                  <td>{m.mean_latency_ms.toFixed(1)} ms</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
      <section className="notice analysis">
        <h2>F1 by status</h2>
        <div
          className="dataScroll"
          role="region"
          aria-label="F1 by status"
          tabIndex={0}
        >
          <table>
            <thead>
              <tr>
                <th>Status</th>
                {selected.map((k) => (
                  <th key={k}>{names[k]}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {r.labels.map((s) => (
                <tr key={s}>
                  <th scope="row">{s}</th>
                  {selected.map((k) => (
                    <td key={k}>{c[k].per_class_f1[s].toFixed(3)}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <Matrix report={r} />
      </section>
      <section className="notice analysis">
        <h2>Classifier training</h2>
        <p>
          V1 used template data. V2 trained on retrieved evidence and reserved
          one organisation for validation. These scores measure synthetic
          performance.
        </p>
        <div
          className="dataScroll"
          role="region"
          aria-label="Classifier training"
          tabIndex={0}
        >
          <table>
            <thead>
              <tr>
                <th>Model and split</th>
                <th>Accuracy</th>
                <th>Macro-F1</th>
              </tr>
            </thead>
            <tbody>
              {(
                [
                  ["V1 · in-domain test", v1.test],
                  ["V1 · in-domain validation", v1.val],
                  ["V2 · in-domain test", v2.test],
                  ["V2 · held-out organisation", v2.val],
                ] as const
              ).map(([k, m]) => (
                <tr key={k}>
                  <th scope="row">{k}</th>
                  <td>{pct(m.accuracy)}</td>
                  <td>{m.macro_f1.toFixed(3)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <TuningChart data={tuning} />
      </section>
      <section className="notice analysis">
        <h2>Shortcut probes</h2>
        <p>
          Correct predictions out of all examples, with the same edited text in
          both columns.
        </p>
        <div
          className="dataScroll"
          role="region"
          aria-label="Shortcut probes"
          tabIndex={0}
        >
          <table>
            <thead>
              <tr>
                <th>Intervention</th>
                <th>Original signals</th>
                <th>Recomputed signals</th>
              </tr>
            </thead>
            <tbody>
              {Object.keys(probes.fresh).map((k) => (
                <tr key={k}>
                  <th scope="row">
                    {k
                      .replaceAll("_", " ")
                      .replace(/^./, (s) => s.toUpperCase())}
                  </th>
                  {[probes.frozen, probes.fresh].map((p, i) => (
                    <td key={i}>
                      {p[k].correct} / {p[k].total}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="finding">
          V2 can still label agreeing duplicate notices CONTESTED. In hybrid
          mode, the rules check for distinct answers and overlapping dates. They
          govern low-confidence predictions, but a confident classifier can
          still override them.
        </p>
      </section>
      <section className="notice analysis">
        <h2>Answer generation</h2>
        {g ? (
          <>
            <p>
              Full hybrid · {g.targets} questions with expected terms and{" "}
              {g.answered} verified answers.
            </p>
            <dl className="stats">
              {Object.entries({
                "Expected terms found": g.answer_contains_accuracy,
                "Citation validity": g.citation_validity,
                "Mean support": g.mean_support_rate,
                "Fallback rate": g.fallback_rate,
              }).map(([k, v]) => (
                <div key={k}>
                  <dt>{k}</dt>
                  <dd>{pct(v)}</dd>
                </div>
              ))}
            </dl>
            {r.generation_missing_ids.length > 0 && (
              <p>
                Partial results. {r.generation_missing_ids.length} questions are
                missing.
              </p>
            )}
          </>
        ) : (
          <p>Generation was not evaluated in this run.</p>
        )}
      </section>
      <section className="notice analysis">
        <h2>Methodology</h2>
        <p>
          The handwritten test set was never used for tuning. Thresholds and the
          hybrid mode were selected on validation sets. The intervals use{" "}
          {r.bootstrap.resamples.toLocaleString("en-US")} bootstrap resamples of
          test questions.
        </p>
        {overlap(hybrid.accuracy_ci, rules.accuracy_ci) &&
          overlap(hybrid.macro_f1_ci, rules.macro_f1_ci) && (
            <p>
              The hybrid and rules intervals overlap for both metrics. This
              small test set leaves uncertainty about the size of the
              improvement.
            </p>
          )}
        <details>
          <summary>Retrieval and calibration</summary>
          <p>Retrieval validation · {retrieval.queries} queries</p>
          <div
            className="dataScroll"
            role="region"
            aria-label="Retrieval validation"
            tabIndex={0}
          >
            <table>
              <thead>
                <tr>
                  <th>Method</th>
                  <th>Recall@1</th>
                  <th>Recall@5</th>
                  <th>MRR</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(retrieval.configurations).map(([k, v]) => (
                  <tr key={k}>
                    <th>{k}</th>
                    <td>{pct(v.recall_1)}</td>
                    <td>{pct(v.recall_5)}</td>
                    <td>{v.mrr.toFixed(4)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <dl>
            {Object.entries(calibration.thresholds).map(([k, v]) => (
              <div key={k}>
                <dt>{k}</dt>
                <dd>{v.toFixed(5)}</dd>
              </div>
            ))}
          </dl>
        </details>
      </section>
    </>
  );
}
export default function Dashboard() {
  return <Resource load={load}>{(data) => <Results data={data} />}</Resource>;
}
