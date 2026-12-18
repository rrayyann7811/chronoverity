"use client";
import { useState, useEffect, type ReactNode } from "react";
import { read } from "../lib/api";
export function Resource<T>({
  load,
  children,
}: {
  load: () => Promise<T>;
  children: (data: T) => ReactNode;
}) {
  const [state, set] = useState<{ data: T } | { error: true } | null>(null);
  const [attempt, retry] = useState(0);
  useEffect(() => {
    let active = true;
    load()
      .then((data) => {
        if (active) set({ data });
      })
      .catch(() => {
        if (active) set({ error: true });
      });
    return () => {
      active = false;
    };
  }, [load, attempt]);
  if (!state)
    return (
      <section className="paper loading" role="status">
        <div />
        <div />
        Reading the archive…
      </section>
    );
  if ("error" in state)
    return (
      <section className="notice" role="alert">
        This record is unavailable. Check the API connection or the requested
        address.
        <button
          className="outline"
          onClick={() => {
            set(null);
            retry(attempt + 1);
          }}
        >
          Try again
        </button>
      </section>
    );
  return children(state.data);
}
export { read };
