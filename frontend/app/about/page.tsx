import Link from "next/link";
import "./about.css";
export const metadata = { title: "About" };
const stages = [
  ["Question", "Read the request"],
  ["Time scope", "Find the date or period"],
  ["Hybrid retrieval", "Combine keyword and vector search"],
  ["Validity", "Set aside inactive notices"],
  ["Evidence checks", "Authority, answerability and conflicts"],
  ["Scoring", "Rank the passages"],
  ["Status", "Combine rules and classifier"],
  ["Generation", "Write an answer with citations"],
  ["Verification", "Check claims against the sources"],
];
function Pipeline({ mobile = false }: { mobile?: boolean }) {
  const label = stages.map(([name, task]) => name + ". " + task).join(". ");
  const cols = mobile ? 1 : 3;
  const position = (i: number) => {
    const row = Math.floor(i / cols);
    return {
      x: 4 + (row % 2 ? cols - 1 - (i % cols) : i % cols) * 300,
      y: 4 + row * 122,
    };
  };
  return (
    <svg
      role="img"
      aria-label={label}
      className={mobile ? "vertical" : "horizontal"}
      viewBox={mobile ? "0 0 278 1070" : "0 0 878 336"}
    >
      {stages.map(([name, task], i) => {
        const { x, y } = position(i);
        const next = position(i + 1);
        const right = next.x > x;
        return (
          <g key={name} transform={"translate(" + x + " " + y + ")"}>
            <rect
              width={270}
              height={84}
              rx={5}
              stroke="var(--line)"
              fill={i === 0 || i === 8 ? "var(--seal)" : "var(--paper)"}
            />
            <g fill={i === 0 || i === 8 ? "var(--paper)" : "var(--ink)"}>
              <text x={16} y={32} className="index">
                0{i + 1}
              </text>
              <text x={47} y={33} className="step">
                {name}
              </text>
              <text x={16} y={61} className="task">
                {task}
              </text>
            </g>
            {i < stages.length - 1 && (
              <path
                d={
                  next.y > y
                    ? "M135 88v29m-5 -5 5 5 5 -5"
                    : right
                      ? "M273 42h23m-5 -5 5 5 -5 5"
                      : "M-3 42h-23m5 -5 -5 5 5 5"
                }
                stroke="var(--accent)"
                strokeWidth={2}
                fill="none"
              />
            )}
          </g>
        );
      })}
    </svg>
  );
}
const examples = [
  [
    "CURRENT",
    "What attendance do I need?",
    "The revised policy requires 80% attendance.",
  ],
  [
    "OUTDATED",
    "How much is a year in the hostel?",
    "The last fee was ₹70,000. That notice expired on 30 June 2025.",
  ],
  [
    "PERIOD_SPECIFIC",
    "What attendance did I need in 2021?",
    "The 75% minimum applied from July 2019 through June 2023.",
  ],
  [
    "CONTESTED",
    "How much does re-evaluation cost?",
    "The Examination Cell says ₹500 per paper. The Finance Office says ₹750.",
  ],
  [
    "INSUFFICIENT",
    "What CGPA earns a merit scholarship?",
    "The policy mentions an annual cut-off but gives no figure.",
  ],
  [
    "UNSUPPORTED",
    "What is the placement rate?",
    "The archive contains no placement information.",
  ],
];
export default function About() {
  return (
    <main className="about">
      <div className="kicker">About ChronoVerity</div>
      <h1>How the archive answers</h1>
      <p className="intro">
        A policy can change, expire or disagree with another notice.
        ChronoVerity checks which sources apply to your question and shows the
        evidence behind its answer.
      </p>
      <section className="notice">
        <h2>From question to verified claims</h2>
        <Pipeline />
        <Pipeline mobile />
        <p>
          When no relevant notice exists, the system stops before generation. If
          verification fails twice, it shows extracts from the notices and flags
          the fallback.
        </p>
      </section>
      <h2>Six possible findings</h2>
      <div className="findings">
        {examples.map(([s, q, a]) => (
          <article className="notice" key={s}>
            <h3 data-status={s}>
              <i />
              {s}
            </h3>
            <b>{q}</b>
            <p>{a}</p>
          </article>
        ))}
      </div>
      <section className="notice">
        <h2>How sources are ranked</h2>
        <p className="equation">S = αR + βT + γA + δE − λC</p>
        <p>
          The Greek letters weight each factor. Higher scores move a passage
          closer to the top of the evidence list.
        </p>
        <dl>
          {[
            ["R", "Relevance", "Does the passage address the question?"],
            ["T", "Timing", "Does the notice apply on the requested date?"],
            [
              "A",
              "Authority",
              "How much weight does this kind of source carry?",
            ],
            [
              "E",
              "Answerability",
              "Does the passage contain an answer of the right kind?",
            ],
            [
              "C",
              "Conflict",
              "How strongly does another source contradict it after resolution? This term reduces the score.",
            ],
          ].map(([k, n, d]) => (
            <div key={k}>
              <dt>
                {k} · {n}
              </dt>
              <dd>{d}</dd>
            </div>
          ))}
        </dl>
      </section>
      <section className="notice">
        <h2>The trained classifier</h2>
        <p>
          We fine-tuned DeBERTa-v3-xsmall on questions and notices from
          fictional organisations. The model reads the question, dates, passages
          and grouped pipeline scores to predict one of six statuses. Hybrid
          mode accepts a sufficiently confident prediction unless the rules find
          no relevant evidence.
        </p>
        <h2>Where to be careful</h2>
        <ul>
          <li>
            Kestrelwood Institute of Technology and its small collection of
            notices are fictional.
          </li>
          <li>
            The test set contains only 48 questions. Results may change with a
            different corpus.
          </li>
          <li>
            The classifier can mistake two notices that agree for a conflict.
          </li>
          <li>
            The free-tier language model has request and token limits. Answers
            may be delayed or unavailable.
          </li>
        </ul>
        <Link href="/evaluation">Read the evaluation</Link>
      </section>
    </main>
  );
}
