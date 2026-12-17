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
