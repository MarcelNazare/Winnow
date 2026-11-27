import type { HealthResponse } from "@/types/api";

const BASE = "http://127.0.0.1:8756/api";

async function get<T>(path: string, timeoutMs = 1500): Promise<T> {
  const ctrl = new AbortController();
  const t = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const res = await fetch(`${BASE}${path}`, { signal: ctrl.signal });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return (await res.json()) as T;
  } finally { clearTimeout(t); }
}

export function health(): Promise<HealthResponse> {
  return get<HealthResponse>("/health");
}