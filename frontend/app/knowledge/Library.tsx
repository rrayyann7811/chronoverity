"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useState } from "react";
import { ArrowUpRight, Search, LibraryBig } from "lucide-react";
import Markdown from "react-markdown";
import { NoticeTimeline } from "../../components/Timeline";
import { validity, format } from "../../components/Notice";
import { Resource, read } from "../../components/Resource";
import { today } from "../../lib/api";
import type { DocumentSummary as Doc, DocumentDetail } from "../../lib/types";
import "./library.css";
const loadDocs = () => read<Doc[]>("documents");
const title = (s: string) =>
  s.replaceAll("-", " ").replace(/^./, (c) => c.toUpperCase());
const path = (s: string) => "/knowledge/" + encodeURIComponent(s);
const topicUrl = (s: string) => "/knowledge?topic=" + encodeURIComponent(s);
function state(d: Doc, date: string) {
  if (!d.valid_from) return "unknown";
  if (d.valid_from > date) return "future";
  if (d.valid_to && d.valid_to < date) return "expired";
  return "valid";
}
function Chip({ doc }: { doc: Doc }) {
  const s = state(doc, today());
  return (
    <span className={"chip " + s}>
      {
        {
          valid: "In force",
          expired: "Expired",
          future: "Not yet in force",
          unknown: "Unknown",
        }[s]
      }
    </span>
  );
}
function Intro() {
  return (
    <>
      <div className="kicker">
        <LibraryBig size={16} />
        Kestrelwood Institute of Technology
      </div>
      <p className="fiction">
        Kestrelwood Institute of Technology and all its documents are fictional.
      </p>
    </>
  );
}
function AskLink({ topic }: { topic: string }) {
  return (
    <Link
      className="askLink"
      href={
        "/?" +
        new URLSearchParams({
          draft:
            "What is the current policy on " + topic.replaceAll("-", " ") + "?",
        })
      }
    >
      Ask about this topic <ArrowUpRight size={16} />
    </Link>
  );
}
export function Library({ topic }: { topic?: string }) {
  return (
    <main className="library">
      <Intro />
      <h1>Knowledge base</h1>
      <Resource load={loadDocs}>
        {(docs) => <Browser docs={docs} topic={topic} />}
      </Resource>
    </main>
  );
}
function Browser({ docs, topic }: { docs: Doc[]; topic?: string }) {
  const router = useRouter();
  const [q, search] = useState("");
  const [source, filter] = useState("");
  const date = today();
  const matches = docs.filter(
    (d) =>
      (!source || d.source_type === source) &&
      [d.title, d.topic, title(d.topic), d.issuer, d.doc_id]
        .join(" ")
        .toLowerCase()
        .includes(q.toLowerCase().trim()),
  );
  const topics = [...new Set(matches.map((d) => d.topic))].sort();
  const current = topic && topics.includes(topic) ? topic : topics[0];
  const visible = matches.filter((d) => d.topic === current);
  if (!docs.length)
    return (
      <p className="notice">
        No documents have been indexed. Run <code>make ingest</code> to populate
        the archive.
      </p>
    );
  return (
    <>
      <div className="filters">
        <label>
          <Search size={18} />
          <input
            type="search"
            placeholder="Search titles, topics or issuers"
            aria-label="Search documents"
            value={q}
            onChange={(e) => search(e.target.value)}
          />
        </label>
        <select
          aria-label="Source type"
          value={source}
          onChange={(e) => filter(e.target.value)}
        >
          <option value="">All source types</option>
          {[...new Set(docs.map((d) => d.source_type))].sort().map((s) => (
            <option key={s} value={s}>
              {s.replaceAll("_", " ")}
            </option>
          ))}
        </select>
      </div>
      {!current ? (
        <p className="notice" role="status">
          No documents match these filters.
          <button
            onClick={() => {
              search("");
              filter("");
            }}
          >
            Clear filters
          </button>
        </p>
      ) : (
        <div className="shelves">
          <aside aria-label="Topics">
            <h2>
              Topics <small>{topics.length}</small>
            </h2>
            {topics.map((t) => (
              <Link
                key={t}
                href={topicUrl(t)}
                scroll={false}
                aria-current={current === t ? "true" : undefined}
              >
                {title(t)}{" "}
                <small>{matches.filter((d) => d.topic === t).length}</small>
              </Link>
            ))}
          </aside>
          <section className="catalog">
            <div className="panelHead">
              <h2>{title(current)}</h2>
              <AskLink topic={current} />
            </div>
            <NoticeTimeline
              versions
              key={current + source + q}
              scope={{ kind: "implicit_now", reference_date: date }}
              rows={visible.map((d) => ({
                ...d,
                id: 0,
                chunk_id: d.doc_id,
                validity_state: state(d, date),
              }))}
              reveal={(id) => router.push(path(id))}
            />
            {visible.map((d) => (
              <Link
                key={d.doc_id}
                href={path(d.doc_id)}
                className="notice docCard"
              >
                <div className="panelHead">
                  <span className="badge">
                    {d.source_type.replaceAll("_", " ")}
                  </span>
                  <Chip doc={d} />
                </div>
                <h3>
                  {d.title} <ArrowUpRight size={18} />
                </h3>
                <p>
                  {d.issuer} · Authority {d.authority.toFixed(2)}
                </p>
                <small>{validity(d)}</small>
              </Link>
            ))}
          </section>
        </div>
      )}
    </>
  );
}
export function DocumentView({ id }: { id: string }) {
  const load = useCallback(
    () => read<DocumentDetail>("documents/" + encodeURIComponent(id)),
    [id],
  );
  return (
    <main className="library">
      <Intro />
      <Link className="askLink" href="/knowledge">
        All topics
      </Link>
      <Resource load={load}>
        {(d) => (
          <>
            <h1>{d.title}</h1>
            <div className="reading">
              <article className="paper">
                <Markdown skipHtml>
                  {d.content.replace(/^# [^\n]+\n/, "")}
                </Markdown>
              </article>
              <aside className="notice">
                <Chip doc={d} />
                <dl>
                  {Object.entries({
                    Topic: (
                      <Link href={topicUrl(d.topic)}>{title(d.topic)}</Link>
                    ),
                    Issuer: d.issuer,
                    Source: d.source_type.replaceAll("_", " "),
                    Authority: d.authority.toFixed(2),
                    Published: format(d.published_date),
                    Validity: validity(d),
                    Version: d.version ?? "Unknown",
                    Identifier: id,
                    Supersedes: d.supersedes && (
                      <Link href={path(d.supersedes)}>{d.supersedes}</Link>
                    ),
                    "Superseded by": d.superseded_by && (
                      <Link href={path(d.superseded_by)}>
                        {d.superseded_by}
                      </Link>
                    ),
                  }).map(
                    ([k, v]) =>
                      v != null && (
                        <div key={k}>
                          <dt>{k}</dt>
                          <dd>{v}</dd>
                        </div>
                      ),
                  )}
                </dl>
                <AskLink topic={d.topic} />
              </aside>
            </div>
          </>
        )}
      </Resource>
    </main>
  );
}
