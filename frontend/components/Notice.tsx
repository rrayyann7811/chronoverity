import { useId, useState } from "react";
import type { Evidence } from "../lib/types";
export const format = (d: string) =>
  new Date(d).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  });
export function validity(e: Pick<Evidence, "valid_from" | "valid_to">) {
  return (
    (e.valid_from ? format(e.valid_from) : "Start unknown") +
    " – " +
    (e.valid_to ? format(e.valid_to) : "Open")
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
export function Notice({ item: e }: { item: Evidence }) {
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
export function Cite({ item }: { item: Evidence }) {
  const id = useId();
  const [dismissed, dismiss] = useState(false);
  const [{ left, above }, setPosition] = useState({ left: 0, above: false });
  const position = (target: HTMLElement) => {
    dismiss(false);
    const rect = target.getBoundingClientRect();
    setPosition({ left: rect.left, above: rect.top > window.innerHeight / 2 });
  };
  return (
    <span
      className="cite"
      onKeyDown={(e) => {
        if (e.key === "Escape") dismiss(true);
      }}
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
          ...(dismissed ? { display: "none" } : {}),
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
