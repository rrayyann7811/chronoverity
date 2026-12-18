import { useEffect, useId, useRef, useState } from "react";
import { ChartGantt, Table2 } from "lucide-react";
import type { AskResponse, Evidence, TemporalScope } from "../lib/types";
import {
  timelineDomain,
  timelineScale,
  ticks,
  rangeBand,
} from "../lib/analysis";
import { format, validity } from "./Notice";

type Row = Omit<Evidence, "scores" | "answer_span" | "snippet"> & {
  supersedes?: string | null;
  version?: number | null;
};
function reason(e: Row) {
  return (
    e.set_aside_reason?.replaceAll("_", " ") ??
    (e.validity_state === "valid" && !e.valid_to
      ? "in force"
      : e.validity_state)
  );
}
function details(e: Row) {
  return [
    e.title,
    e.issuer,
    e.source_type.replaceAll("_", " "),
    validity(e),
    reason(e),
    "Published " + format(e.published_date),
  ].join(" · ");
}
function shorten(s: string, n: number) {
  return s.length > n ? s.slice(0, n - 1) + "…" : s;
}

export function Timeline({
  response: r,
  reveal,
}: {
  response: AskResponse;
  reveal: (id: string) => void;
}) {
  return (
    <NoticeTimeline
      rows={[...r.evidence, ...r.set_aside]}
      scope={r.temporal_scope}
      reveal={reveal}
    />
  );
}
export function NoticeTimeline({
  rows,
  scope,
  reveal,
  versions = false,
}: {
  rows: Row[];
  scope: TemporalScope;
  reveal: (id: string) => void;
  versions?: boolean;
}) {
  const [table, toggle] = useState(false);
  const [hover, show] = useState<number | null>(null);
  const [width, resize] = useState(840);
  const container = useRef<HTMLDivElement>(null);
  const hatch = useId();
  useEffect(() => {
    const observer = new ResizeObserver(([entry]) =>
      resize(Math.floor(entry.contentRect.width)),
    );
    observer.observe(container.current!);
    return () => observer.disconnect();
  }, []);
  const docs = rows.filter(
    (e, i, all) => all.findIndex((other) => other.doc_id === e.doc_id) === i,
  );

  const domain = timelineDomain(docs, scope);
  const small = width < 650;
  const left = small ? 10 : 242,
    right = width - 12;
  const rowHeight = small ? 100 : 74;
  const height = 82 + rowHeight * docs.length;
  const x = timelineScale(domain, left, right);
  const ref = x(scope.reference_date);
  const band = rangeBand(scope, x);
  const reference =
    (versions ? "today " : "as of ") + format(scope.reference_date);
  const label = band?.label ?? reference;
  const focusX = band ? band.left + band.width / 2 : ref;
  const labelX = Math.max(left + 65, Math.min(focusX, right - 65));
  return (
    <section className="notice analysis">
      <div className="panelHead">
        <h2>{versions ? "Version history" : "Notice timeline"}</h2>
        <button
          className="outline"
          onClick={() => {
            toggle(!table);
            show(null);
          }}
        >
          {table ? <ChartGantt /> : <Table2 />}
          {table ? "View as timeline" : "View as table"}
        </button>
      </div>
      <div ref={container} className="chart">
        {!docs.length ? (
          <p>No dated notices available.</p>
        ) : table ? (
          <div
            className="scroll"
            role="region"
            aria-label="Document validity dates"
            tabIndex={0}
          >
            <table>
              <caption>
                {label}
                {band && " · " + reference}
              </caption>
              <thead>
                <tr>
                  {[
                    "Document",
                    "Issuer",
                    "Source",
                    "Published",
                    "Validity",
                    "State",
                  ].map((t) => (
                    <th key={t}>{t}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {docs.map((e) => (
                  <tr key={e.doc_id}>
                    <td>
                      <button onClick={() => reveal(e.chunk_id)}>
                        {e.id > 0 && "[" + e.id + "] "}
                        {e.title}
                      </button>
                    </td>
                    <td>{e.issuer}</td>
                    <td>{e.source_type.replaceAll("_", " ")}</td>
                    <td>{format(e.published_date)}</td>
                    <td>{validity(e)}</td>
                    <td>{reason(e)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <>
            <div className="legend">
              <span className="solid" />
              {versions ? (
                <>
                  Validity{" "}
                  {docs.some((e) => e.supersedes) &&
                    " · ↳ Supersedes earlier version"}
                </>
              ) : (
                <>
                  Evidence <span className="striped" /> Set aside
                </>
              )}
            </div>
            <div className="plot">
              <svg
                role="img"
                aria-label={
                  docs.length +
                  " notices " +
                  label +
                  ". " +
                  docs.map((e) => e.title + " " + reason(e)).join(". ")
                }
                width="100%"
                height={height}
                viewBox={"0 0 " + width + " " + height}
              >
                <defs>
                  <pattern
                    id={hatch}
                    width="6"
                    height="6"
                    patternUnits="userSpaceOnUse"
                  >
                    <path
                      d="M-1 1L1 -1 M0 6L6 0 M5 7L7 5"
                      stroke="var(--muted)"
                      strokeWidth="1.4"
                    />
                  </pattern>
                </defs>
                {ticks(domain, right - left).map((t) => (
                  <g key={t.date}>
                    <line
                      x1={x(t.date)}
                      x2={x(t.date)}
                      y1={56}
                      y2={height}
                      stroke="var(--line)"
                      strokeDasharray="2 4"
                    />
                    <text
                      x={Math.min(right - 16, Math.max(left + 16, x(t.date)))}
                      y={51}
                      textAnchor="middle"
                    >
                      {t.label}
                    </text>
                  </g>
                ))}
                {band && (
                  <rect
                    data-testid="range-band"
                    x={band.left}
                    y={29}
                    width={band.width}
                    height={height - 29}
                    fill="var(--accent)"
                    opacity=".13"
                    stroke="var(--accent)"
                  />
                )}
                {docs.map((e, i) => {
                  const y = 74 + i * rowHeight;
                  const cy = y + (small ? 56 : 26);
                  const a = x(e.valid_from ?? e.published_date),
                    b = x(e.valid_to);
                  const aside = !!e.set_aside_reason;
                  const end = reason(e);
                  const endWidth = end.length * 7 + 8;
                  const badge =
                    e.id > 0
                      ? "[" + e.id + "]"
                      : versions && e.version
                        ? "v" + e.version
                        : "";
                  return (
                    <g key={e.doc_id}>
                      <line
                        x2={width}
                        y1={y - 8}
                        y2={y - 8}
                        stroke="var(--line)"
                      />
                      <text className="docName" x={1} y={y + 12}>
                        {shorten(e.title, small ? Math.floor(width / 8) : 27)}
                      </text>
                      <text x={1} y={y + 30}>
                        {shorten(e.issuer, small ? Math.floor(width / 7) : 30)}
                      </text>
                      {e.valid_from ? (
                        <rect
                          x={a}
                          y={cy - 10}
                          width={Math.max(2, b - a)}
                          height={20}
                          rx="2"
                          stroke={aside ? "var(--muted)" : "var(--ink)"}
                          fill={aside ? "url(#" + hatch + ")" : "var(--ink)"}
                        />
                      ) : (
                        <>
                          <line
                            x1={a}
                            x2={b}
                            y1={cy}
                            y2={cy}
                            stroke="var(--muted)"
                            strokeWidth="2"
                            strokeDasharray="2 4"
                          />
                          <circle cx={a} cy={cy} r="5" fill="var(--ink)" />
                        </>
                      )}
                      {badge && (
                        <g
                          transform={
                            "translate(" +
                            Math.min(a + (e.valid_from ? 3 : 8), right - 27) +
                            "," +
                            cy +
                            ")"
                          }
                        >
                          <rect
                            width={25}
                            y={-8}
                            height={16}
                            rx="2"
                            fill="var(--paper)"
                          />
                          <text
                            x={12.5}
                            y={4}
                            textAnchor="middle"
                            className="badgeText"
                          >
                            {badge}
                          </text>
                        </g>
                      )}
                      <text
                        x={Math.max(
                          left + endWidth,
                          Math.min(right, b) -
                            (versions && e.valid_to ? 12 : 0),
                        )}
                        y={cy + 26}
                        textAnchor="end"
                      >
                        {end}
                      </text>
                    </g>
                  );
                })}
                {versions &&
                  docs.map((d, i) => {
                    const j = docs.findIndex((e) => e.doc_id === d.supersedes);
                    if (j < 0) return null;
                    const offset = 74 + (small ? 56 : 26);
                    const y = offset + j * rowHeight + 11;
                    const bottom = offset + i * rowHeight - 12;
                    const start = x(docs[j].valid_to ?? d.valid_from);
                    const dest = x(d.valid_from);
                    return (
                      <g key={d.doc_id} pointerEvents="none">
                        <title>
                          {d.title} supersedes {docs[j].title}
                        </title>
                        <path
                          d={`M${start},${y} V${y + 6} H${dest + 9} V${bottom - 8} H${dest} V${bottom} m-4 -5 l4 5 4 -5`}
                          fill="none"
                          stroke="var(--accent)"
                          strokeWidth="2"
                        />
                      </g>
                    );
                  })}
                {!band && (
                  <g data-testid="as-of" pointerEvents="none">
                    <circle cx={ref} cy={60} r={3.5} fill="var(--accent)" />
                    <line
                      x1={ref}
                      x2={ref}
                      y1={60}
                      y2={height}
                      stroke="var(--accent)"
                      strokeWidth="2"
                      strokeDasharray="5 3"
                    />
                  </g>
                )}
                <text
                  x={labelX}
                  y={19}
                  textAnchor="middle"
                  className="axisLabel"
                >
                  {shorten(label, Math.floor((right - left) / 8))}
                </text>
              </svg>
              {docs.map((e, i) => (
                <button
                  type="button"
                  key={e.doc_id}
                  className="docRow"
                  style={{ top: 66 + i * rowHeight, height: rowHeight }}
                  aria-label={details(e)}
                  data-doc={e.doc_id}
                  data-state={e.validity_state}
                  onClick={() => reveal(e.chunk_id)}
                  onKeyDown={(ev) => {
                    if (ev.key === "Escape") show(null);
                  }}
                  onMouseEnter={() => show(i)}
                  onMouseLeave={() => show(null)}
                  onFocus={() => show(i)}
                  onBlur={() => show(null)}
                />
              ))}
            </div>
            {hover !== null && (
              <div
                role="tooltip"
                className="rowTip"
                style={{ top: 90 + hover * rowHeight }}
              >
                {details(docs[hover])}
              </div>
            )}
            <small>
              {versions
                ? "Select a version to open the document."
                : "Select a notice to read its evidence."}
            </small>
          </>
        )}
      </div>
    </section>
  );
}
