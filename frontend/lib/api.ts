import type { AskRequest, AskResponse } from "./types";

const baseUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function ask(request: AskRequest): Promise<AskResponse> {
  const response = await fetch(`${baseUrl}/api/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  });
  if (!response.ok) throw new Error(`Request failed (HTTP ${response.status})`);
  return response.json();
}

export async function read<T>(resource: string): Promise<T> {
  const response = await fetch(baseUrl + "/api/" + resource, {
    cache: "no-store",
    signal: AbortSignal.timeout(10000),
  });
  if (!response.ok) throw Error("API unavailable");
  return response.json();
}
export function today() {
  const d = new Date();
  return new Date(d.getTime() - 60000 * d.getTimezoneOffset())
    .toISOString()
    .slice(0, 10);
}
export function queryUrl(question: string, as_of: string) {
  return "/?" + new URLSearchParams({ q: question.trim(), as_of });
}
export function queryState(search: string) {
  const p = new URLSearchParams(search);
  const date = p.get("as_of") || "";
  return {
    question: (p.get("q") || "").trim().slice(0, 500),
    as_of:
      /^\d{4}-\d\d-\d\d$/.test(date) &&
      Number.isFinite(Date.parse(date)) &&
      new Date(date).toISOString().startsWith(date)
        ? date
        : today(),
  };
}
