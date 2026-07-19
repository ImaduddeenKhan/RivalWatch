/**
 * RivalWatch — API Client
 *
 * Centralized HTTP client for communicating with the FastAPI backend.
 */

import type {
  Competitor,
  CompetitorCreate,
  CompetitorListResponse,
  Alert,
  AlertStats,
  Snapshot,
  DashboardOverview,
  TimelineEvent,
} from "@/types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
    ...options,
  });

  if (!res.ok) {
    const errorBody = await res.text().catch(() => "Unknown error");
    throw new Error(`API Error ${res.status}: ${errorBody}`);
  }

  // Handle 204 No Content
  if (res.status === 204) {
    return undefined as T;
  }

  return res.json();
}

// ─── Competitors ────────────────────────────────────────

export async function getCompetitors(
  page = 1,
  pageSize = 20,
  search?: string,
  status?: string
): Promise<CompetitorListResponse> {
  const params = new URLSearchParams({
    page: page.toString(),
    page_size: pageSize.toString(),
  });
  if (search) params.set("search", search);
  if (status) params.set("status", status);

  return apiFetch<CompetitorListResponse>(`/api/competitors?${params}`);
}

export async function getCompetitor(id: number): Promise<Competitor> {
  return apiFetch<Competitor>(`/api/competitors/${id}`);
}

export async function createCompetitor(
  data: CompetitorCreate
): Promise<Competitor> {
  return apiFetch<Competitor>("/api/competitors", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function updateCompetitor(
  id: number,
  data: Partial<CompetitorCreate & { status: string }>
): Promise<Competitor> {
  return apiFetch<Competitor>(`/api/competitors/${id}`, {
    method: "PUT",
    body: JSON.stringify(data),
  });
}

export async function deleteCompetitor(id: number): Promise<void> {
  return apiFetch<void>(`/api/competitors/${id}`, { method: "DELETE" });
}

export async function triggerScan(
  id: number
): Promise<{ message: string; result: Record<string, unknown> }> {
  return apiFetch(`/api/competitors/${id}/scan`, { method: "POST" });
}

// ─── Alerts ─────────────────────────────────────────────

export async function getAlerts(params?: {
  competitor_id?: number;
  priority?: string;
  is_read?: boolean;
  limit?: number;
}): Promise<Alert[]> {
  const searchParams = new URLSearchParams();
  if (params?.competitor_id)
    searchParams.set("competitor_id", params.competitor_id.toString());
  if (params?.priority) searchParams.set("priority", params.priority);
  if (params?.is_read !== undefined)
    searchParams.set("is_read", params.is_read.toString());
  if (params?.limit) searchParams.set("limit", params.limit.toString());

  return apiFetch<Alert[]>(`/api/alerts?${searchParams}`);
}

export async function markAlertRead(id: number): Promise<void> {
  return apiFetch(`/api/alerts/${id}/read`, { method: "PUT" });
}

export async function markAllAlertsRead(
  competitorId?: number
): Promise<void> {
  const params = competitorId
    ? `?competitor_id=${competitorId}`
    : "";
  return apiFetch(`/api/alerts/read-all${params}`, { method: "PUT" });
}

export async function getAlertStats(): Promise<AlertStats> {
  return apiFetch<AlertStats>("/api/alerts/stats");
}

// ─── Snapshots ──────────────────────────────────────────

export async function getSnapshots(
  competitorId: number,
  limit = 50
): Promise<Snapshot[]> {
  return apiFetch<Snapshot[]>(
    `/api/snapshots/competitor/${competitorId}?limit=${limit}`
  );
}

// ─── Analytics ──────────────────────────────────────────

export async function getDashboardOverview(): Promise<DashboardOverview> {
  return apiFetch<DashboardOverview>("/api/analytics/overview");
}

export async function getTimeline(
  competitorId: number,
  days = 30
): Promise<{ timeline: TimelineEvent[]; total_events: number }> {
  return apiFetch(`/api/analytics/timeline/${competitorId}?days=${days}`);
}

export async function getComparison(): Promise<{
  competitors: Record<string, unknown>[];
}> {
  return apiFetch("/api/analytics/comparison");
}

// ─── Chat ───────────────────────────────────────────────

export async function sendChatMessage(
  message: string,
  competitorId?: number
): Promise<{ response: string; sources: string[]; model_used: string }> {
  return apiFetch("/api/chat", {
    method: "POST",
    body: JSON.stringify({
      message,
      competitor_id: competitorId,
    }),
  });
}
