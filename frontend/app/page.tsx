"use client";
import { useCallback, useContext, useEffect, useRef, useState } from "react";
import {
  ArrowRight,
  ArrowUpRight,
  BookOpen,
  CornerDownLeft,
  LibraryBig,
} from "lucide-react";
import { Runtime } from "../components/Shell";
import { AnswerCard, Panels, statuses } from "../components/Verdict";
import { ask, read, today, queryUrl, queryState } from "../lib/api";
import type { AnswerStatus, AskResponse } from "../lib/types";

type Example = { status: AnswerStatus; question: string; as_of: string };
export default function Ask() {
  const [examples, setExamples] = useState<Example[]>([]);
  const [failed, fail] = useState(false);
  const [question, setQuestion] = useState("");
  const [date, setDate] = useState("");
  const [result, setResult] = useState<AskResponse>();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const serial = useRef(0);
  const { meta, refresh } = useContext(Runtime);
  const online = !!meta;
  useEffect(() => {
    if (online)
      read<Example[]>("examples")
        .then((rows) => {
          setExamples(rows);
          fail(false);
        })
        .catch(() => fail(true));
  }, [online]);
  const run = useCallback(
    (q: string, d: string, push = true) => {
      const current = ++serial.current;
      setQuestion(q);
      setDate(d);
      setResult(undefined);
      setError("");
      setBusy(!!q);
      if (!q) return;
      const url = queryUrl(q, d);
      if (push && location.pathname + location.search !== url)
        history.pushState(null, "", url);
      ask({ question: q, as_of: d })
        .then((data) => {
          if (current === serial.current) setResult(data);
        })
        .catch(() => {
          if (current === serial.current)
            setError(
              "We couldn’t retrieve an answer. Check the API connection and try again.",
            );
        })
        .finally(() => {
          if (current === serial.current) {
            setBusy(false);
            refresh();
          }
        });
    },
    [refresh],
  );
  useEffect(() => {
    const restore = () => {
      const { question, as_of } = queryState(location.search);
      const draft = new URLSearchParams(location.search).get("draft");
      run(draft ? "" : question, as_of, false);
      if (draft) setQuestion(draft.slice(0, 500));
    };
    const timer = setTimeout(restore, 0);
    window.addEventListener("popstate", restore);
    return () => {
      clearTimeout(timer);
      window.removeEventListener("popstate", restore);
    };
  }, [run]);
  const active = busy || !!result || !!error;
  return (
    <main className={active ? "active" : ""}>
      <div className="kicker">
        <LibraryBig size={16} /> Kestrelwood Institute of Technology{" "}
        <span>Policy archive</span>
      </div>
      {active && <h1 className="srOnly">Ask the archive</h1>}
      {!active && (
        <>
          <h1>Ask the archive</h1>
          <p className="intro">
            ChronoVerity checks dated notices for changes and conflicts, then
            cites the evidence for its answer.
          </p>
        </>
      )}
      <form
        aria-label="Ask the archive"
        onSubmit={(e) => {
          e.preventDefault();
          if (question.trim() && !busy) run(question.trim(), date || today());
        }}
      >
        <textarea
          aria-label="Question"
          required
          maxLength={500}
          placeholder="What would you like to know about institute policy?"
          rows={2}
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={(e) => {
            if ((e.ctrlKey || e.metaKey) && e.key === "Enter")
              e.currentTarget.form?.requestSubmit();
          }}
        />
        <div className="actions">
          <label>
            As of{" "}
            <input
              type="date"
              required
              value={date}
              onChange={(e) => setDate(e.target.value)}
            />
          </label>
          <button
            className="reset"
            type="button"
            onClick={() => setDate(today())}
          >
            Today
          </button>
          <small>
            ⌘ / Ctrl <CornerDownLeft size={13} />
          </small>
          <button className="primary" disabled={busy || !question.trim()}>
            Ask <ArrowRight size={17} />
          </button>
        </div>
      </form>
      {error && <p role="alert">{error}</p>}
      {busy && (
        <section role="status" className="paper loading">
          <div />
          <div />
          <div />
          <p>
            Reading the time in your question · Searching notices · Checking
            validity and conflicts · Writing and verifying the answer
          </p>
        </section>
      )}
      {result && (
        <>
          <AnswerCard response={result} />
          <Panels response={result} meta={meta} />
        </>
      )}
      <details key={String(active)} open={!active} className="examples">
        <summary>
          <BookOpen size={17} /> Example questions
        </summary>
        {failed && (
          <p>Examples are unavailable. You can still type a question.</p>
        )}
        <div className="examplesGrid">
          {statuses.map((status) => {
            const items = examples.filter((e) => e.status === status);
            return (
              items.length > 0 && (
                <section key={status}>
                  <h3 data-status={status}>
                    <i />
                    {status.replace("_", " ")}
                  </h3>
                  {items.map((e) => (
                    <button
                      key={e.question}
                      disabled={busy}
                      onClick={() => {
                        run(e.question, e.as_of);
                        window.scrollTo(0, 0);
                      }}
                    >
                      {e.question}
                      <ArrowUpRight size={15} />
                    </button>
                  ))}
                </section>
              )
            );
          })}
        </div>
      </details>
    </main>
  );
}
