import { useState, useId } from "react";
import { ShieldCheck, ShieldAlert, FileText } from "lucide-react";
import type {
  AnswerStatus,
  AskResponse,
  Evidence,
  StatusDecision,
  Claim,
} from "../lib/types";
export const statuses: AnswerStatus[] = [
  "CURRENT",
  "OUTDATED",
  "PERIOD_SPECIFIC",
  "CONTESTED",
  "INSUFFICIENT",
  "UNSUPPORTED",
];
const format = (d: string) =>
  new Date(d).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  });
function validity(e: Evidence) {
  return (
    (e.valid_from ? format(e.valid_from) : "Start unknown") +
    " – " +
    (e.valid_to ? format(e.valid_to) : "Open")
  );
}
export function explanation(s: AnswerStatus, items: Evidence[]) {
  const e = items[0];
  switch (s) {
    case "CURRENT":
      return "The evidence supports this answer on the reference date.";
    case "OUTDATED":
      return e?.valid_to
        ? "The latest notice expired on " + format(e.valid_to) + "."
        : "The available guidance has expired.";
    case "PERIOD_SPECIFIC":
      return e?.valid_from
        ? "Applies from " +
            format(e.valid_from) +
            (e.valid_to ? " to " + format(e.valid_to) : " onward") +
            "."
        : "The answer applies to the requested period.";
    case "CONTESTED":
      return "The notices disagree and neither takes precedence.";
    case "INSUFFICIENT":
      return "The notices cover the topic but leave a key detail out.";
    case "UNSUPPORTED":
      return "No relevant notice was found in this archive.";
  }
}
export function StatusStamp({
  decision,
  evidence,
}: {
  decision: StatusDecision;
  evidence: Evidence[];
}) {
  return (
    <div className="verdict" data-status={decision.status}>
      <strong className="stamp" data-testid="stamp">
        {decision.status}
      </strong>
      <div>
        <small>
          {Math.round(decision.confidence * 100)}% confidence ·{" "}
          {decision.source}
        </small>
        <p>{explanation(decision.status, evidence)}</p>
      </div>
    </div>
  );
}
function Snippet({ item: e }: { item: Evidence }) {
  const lines = e.snippet.replace(/^#{1,6}\s+/gm, "").split("\n");
  if (lines[0].trim() === e.title) lines.shift();
  const snippet = lines.join("\n").trim();
  const i = e.answer_span ? snippet.indexOf(e.answer_span) : -1;
  return (
    <span className="snippet">
      {i < 0 || !e.answer_span ? (
        snippet
      ) : (
        <>
          {snippet.slice(0, i)}
          <mark>{e.answer_span}</mark>
          {snippet.slice(i + e.answer_span.length)}
        </>
      )}
    </span>
  );
}
function Notice({ item: e }: { item: Evidence }) {
  return (
    <>
      <b>{e.title}</b>
      <span className="byline">
        {e.issuer}{" "}
        <span className="badge">{e.source_type.replaceAll("_", " ")}</span>
      </span>
      <small>{validity(e)}</small>
      <Snippet item={e} />
    </>
  );
}
export function citationParts(answer: string) {
  return answer
    .split(/(\[\s*\d+(?:\s*,\s*\d+)*\s*\])/g)
    .flatMap((part, i): Array<number | string> =>
      i % 2 ? part.slice(1, -1).split(",").map(Number) : part ? [part] : [],
    );
}
function Cite({ item }: { item: Evidence }) {
  const id = useId();
  const [{ left, above }, setPosition] = useState({ left: 0, above: false });
  const position = (target: HTMLElement) => {
    const rect = target.getBoundingClientRect();
    setPosition({ left: rect.left, above: rect.top > window.innerHeight / 2 });
  };
  return (
    <span
      className="cite"
      onMouseEnter={(e) => position(e.currentTarget)}
      onFocus={(e) => position(e.currentTarget)}
    >
      <button
        aria-label={"Citation " + item.id}
        aria-describedby={id}
        onClick={(e) => e.currentTarget.focus()}
      >
        [{item.id}]
      </button>
      <span
        className="tip"
        role="tooltip"
        id={id}
        style={{
          ...(above ? { bottom: "100%", top: "auto" } : {}),
          left:
            "clamp(" +
            (12 - left) +
            "px, -80px, calc(100vw - " +
            (left + 12) +
            "px - min(350px, 92vw)))",
        }}
      >
        <Notice item={item} />
      </span>
    </span>
  );
}
// The verifier strips citation markers and adjacent spaces before punctuation.
function failedRanges(clean: string, claims: Claim[]) {
  const indices: number[] = [];
  let compact = "";
  for (let i = 0; i < clean.length; i++)
    if (!/\s/.test(clean[i])) {
      indices.push(i);
      compact += clean[i];
    }
  let cursor = 0;
  const ranges: number[][] = [];
  for (const c of claims) {
    const match = c.text.replace(/\s/g, "").replace(/[.!?]$/, "");
    if (!match) continue;
    const start = compact.indexOf(match, cursor);
    if (start < 0) continue;
    cursor = start + match.length;
    if (c.kind === "factual" && !c.supported)
      ranges.push([indices[start], indices[cursor - 1] + 1]);
  }
  return ranges;
}
export function AnswerText({
  answer,
  claims,
  evidence,
}: {
  answer: string;
  claims: Claim[];
  evidence: Evidence[];
}) {
  const parts = citationParts(answer);
  const clean = parts.filter((p) => typeof p === "string").join("");
  const ranges = failedRanges(clean, claims);
  return (
    <div className="answer">
      {parts.map((p, i) => {
        if (typeof p === "number") {
          const e = evidence.find((e) => e.id === p);
          return e ? <Cite key={i} item={e} /> : null;
        }
        const start = parts
          .slice(0, i)
          .filter((t) => typeof t === "string")
          .join("").length;
        const cuts = [
          0,
          ...ranges
            .flat()
            .map((x) => x - start)
            .filter((x) => x > 0 && x < p.length)
            .sort((a, b) => a - b),
          p.length,
        ];
        return cuts.slice(1).map((end, j) => {
          const a = cuts[j],
            text = p.slice(a, end);
          return ranges.some(([l, r]) => start + a >= l && start + a < r) ? (
            <span
              key={j}
              className="unsupported"
              tabIndex={0}
              aria-description="Not supported by the cited notice"
              title="Not supported by the cited notice"
            >
              {text}
            </span>
          ) : (
            text
          );
        });
      })}
    </div>
  );
}
export function AnswerCard({ response: r }: { response: AskResponse }) {
  const v = r.verification;
  const facts = v?.claims.filter((c) => c.kind === "factual") || [];
  const fallback = v?.regenerated && !v.passed;
  return (
    <article className="paper" aria-live="polite">
      <div className="folio">
        <FileText size={16} /> Archive finding{" "}
        <time>{format(r.temporal_scope.reference_date)}</time>
      </div>
      <StatusStamp decision={r.status_decision} evidence={r.evidence} />
      <AnswerText
        answer={r.answer}
        claims={v?.claims || []}
        evidence={r.evidence}
      />
      {v && (
        <div className="verified">
          {facts.every((c) => c.supported) ? (
            <ShieldCheck size={18} />
          ) : (
            <ShieldAlert size={18} />
          )}{" "}
          Verified {facts.filter((c) => c.supported).length}/{facts.length}{" "}
          claims
          {fallback && (
            <span>
              Extractive fallback used. Showing passages from the notices.
            </span>
          )}
        </div>
      )}
    </article>
  );
}
const reasons = {
  expired: "Expired before the requested date",
  future: "Takes effect later",
  superseded: "Replaced by a newer notice",
  overridden_by_authority: "A higher-authority source takes precedence",
  overridden_by_recency: "A later notice from the same issuer takes precedence",
};
function EvidenceCard({ item: e }: { item: Evidence }) {
  return (
    <article className="notice">
      <div className="folio">
        {e.set_aside_reason ? reasons[e.set_aside_reason] : "[" + e.id + "]"}
        <small>Authority {e.authority.toFixed(2)}</small>
      </div>
      <Notice item={e} />
    </article>
  );
}
export function Decision({
  decision: d,
  threshold,
}: {
  decision: StatusDecision;
  threshold?: number;
}) {
  return (
    <section className="notice">
      <h2>Final decision · {d.status}</h2>
      <dl>
        {Object.entries({
          Rules: d.rule_status,
          Classifier: d.classifier_status ?? "Unavailable",
          Threshold: threshold?.toFixed(2) ?? "Unavailable",
        }).map(([k, v]) => (
          <div key={k}>
            <dt>{k}</dt>
            <dd>{v}</dd>
          </div>
        ))}
      </dl>
      {d.classifier_probs ? (
        statuses.map((s) => {
          const p = d.classifier_probs?.[s] ?? 0;
          return (
            <label key={s} data-status={s} className="prob">
              {s}
              <meter min={0} max={1} value={p} />
              {(p * 100).toFixed(1)}%
            </label>
          );
        })
      ) : (
        <p>Classifier probabilities unavailable.</p>
      )}
      <ul>
        {d.reasons.map((r, i) => (
          <li key={i}>{r}</li>
        ))}
      </ul>
    </section>
  );
}
const tabs = [
  "Evidence",
  "Timeline",
  "Scores",
  "Conflicts",
  "Verification",
  "Decision",
  "Trace",
];
export function Panels({
  response: r,
  threshold,
}: {
  response: AskResponse;
  threshold?: number;
}) {
  const [tab, select] = useState("Evidence");
  return (
    <>
      <div
        role="tablist"
        aria-label="Analysis"
        onKeyDown={(e) => {
          const step =
            e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
          if (step) {
            const i = (tabs.indexOf(tab) + step + tabs.length) % tabs.length;
            select(tabs[i]);
            (e.currentTarget.children[i] as HTMLElement).focus();
          }
        }}
      >
        {tabs.map((t) => (
          <button
            role="tab"
            id={t}
            aria-controls="panel"
            aria-selected={t === tab}
            tabIndex={t === tab ? 0 : -1}
            key={t}
            onClick={() => select(t)}
          >
            {t}
          </button>
        ))}
      </div>
      <section role="tabpanel" tabIndex={0} aria-labelledby={tab} id="panel">
        {tab === "Evidence" ? (
          <>
            {!r.evidence.length && <p>No evidence selected.</p>}
            {r.evidence.map((e) => (
              <EvidenceCard key={e.chunk_id} item={e} />
            ))}
            <details>
              <summary>Set aside ({r.set_aside.length})</summary>
              {r.set_aside.map((e) => (
                <EvidenceCard key={e.chunk_id} item={e} />
              ))}
            </details>
          </>
        ) : tab === "Decision" ? (
          <Decision decision={r.status_decision} threshold={threshold} />
        ) : (
          <p>Coming in M7b</p>
        )}
      </section>
    </>
  );
}
