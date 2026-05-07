import type {
  DashboardResponse,
  JudgmentReviewOut,
  UploadResponse,
  VerifyRequest,
  VerifyResponse
} from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

async function httpJson<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, init);
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`HTTP ${res.status} ${res.statusText}${text ? `: ${text}` : ""}`);
  }
  return (await res.json()) as T;
}

export function getDashboard(): Promise<DashboardResponse> {
  return httpJson<DashboardResponse>("/api/dashboard", { method: "GET" });
}

export async function uploadJudgment(file: File): Promise<UploadResponse> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${API_BASE}/api/judgments/upload`, { method: "POST", body: form });
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`HTTP ${res.status} ${res.statusText}${text ? `: ${text}` : ""}`);
  }
  return (await res.json()) as UploadResponse;
}

export function getJudgmentReview(judgmentId: string): Promise<JudgmentReviewOut> {
  return httpJson<JudgmentReviewOut>(`/api/judgments/${judgmentId}/review`, { method: "GET" });
}

export function verifyElement(judgmentId: string, payload: VerifyRequest): Promise<VerifyResponse> {
  return httpJson<VerifyResponse>(`/api/judgments/${judgmentId}/verify`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(payload)
  });
}

