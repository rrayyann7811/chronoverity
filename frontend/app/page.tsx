"use client";

import { useState, type FormEvent } from "react";
import { ArrowRight, Clock3 } from "lucide-react";
import { ask } from "@/lib/api";
import type { AskResponse } from "@/lib/types";

export default function Home() {
  const [result, setResult] = useState<AskResponse | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const question = String(new FormData(event.currentTarget).get("question"));
    setBusy(true);
    setError("");
    setResult(null);
    try {
      setResult(await ask({ question }));
    } catch {
      setError("Could not load the response. Check that the backend is running.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="mx-auto max-w-3xl px-5 py-16">
      <h1 className="flex items-center gap-3 text-3xl font-semibold tracking-tight">
        <Clock3 className="text-primary" size={32} /> ChronoVerity AI
      </h1>
      <p className="mt-3 text-slate-600">Every question returns the same mock attendance policy.</p>
      <form onSubmit={submit} className="my-8">
        <label htmlFor="question" className="font-medium">Question</label>
        <div className="mt-2 flex flex-col gap-2 sm:flex-row">
          <input id="question" name="question" required maxLength={500}
            placeholder="What is the minimum attendance requirement?"
            className="min-w-0 flex-1 rounded-lg border border-border bg-white p-3 outline-primary" />
          <button disabled={busy} className="flex items-center justify-center gap-2 rounded-lg bg-primary px-6 py-3 text-primary-foreground disabled:opacity-60">
            {busy ? "Sending…" : "Ask"} <ArrowRight size={18} />
          </button>
        </div>
      </form>
      {error && <p role="alert">{error}</p>}
      {result && <pre className="overflow-auto rounded-lg bg-slate-900 p-5 text-sm text-slate-100">{JSON.stringify(result, null, 2)}</pre>}
    </main>
  );
}
