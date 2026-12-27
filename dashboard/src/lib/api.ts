/**
 * RivalWatch — API Client
 *
 * Centralized HTTP client for communicating with the FastAPI backend.
 */

import type {
  Analysis,
  Competitor,
  CompetitorCreate,
  CompetitorListResponse,
  Alert,
  AlertStats,
  DigestResponse,
  Snapshot,
  SnapshotDiffResponse,
  DashboardOverview,
  ScanStatusResponse,
  SystemStatus,
  TimelineEvent,
} from "@/types";

export const API_BASE =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
    ...options,
  });

  if (!res.ok) {
    const raw = await res.text().catch(() => "Unknown error");
    let message = raw;
    try {
      const parsed = JSON.parse(raw);
      if (typeof parsed.detail === "string") {
        message = parsed.detail;
      } else if (Array.isArray(parsed.detail) && parsed.detail[0]?.msg) {
        message = parsed.detail[0].msg;
      }
    } catch {
      // Keep raw text when response isn't JSON
    }
    throw new Error(message || `API Error ${res.status}`);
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
  id: number,
  wait = false
): Promise<{ message: string; status?: string; result?: Record<string, unknown> }> {
  return apiFetch(`/api/competitors/${id}/scan?wait=${wait}`, { method: "POST" });
}

export async function getScanStatus(id: number): Promise<ScanStatusResponse> {
  return apiFetch<ScanStatusResponse>(`/api/competitors/${id}/scan-status`);
}

export function getCompetitorReportUrl(id: number): string {
  return `${API_BASE}/api/competitors/${id}/report`;
}

// ─── Analyses (Pricing & SWOT) ──────────────────────────

export async function getAnalyses(
  competitorId: number,
  analysisType?: string
): Promise<Analysis[]> {
  const qs = analysisType ? `?analysis_type=${encodeURIComponent(analysisType)}` : "";
  return apiFetch<Analysis[]>(`/api/competitors/${competitorId}/analyses${qs}`);
}

export async function runPricingAnalysis(competitorId: number): Promise<Analysis> {
  return apiFetch<Analysis>(`/api/competitors/${competitorId}/analyze/pricing`, {
    method: "POST",
  });
}

export async function runSwotAnalysis(competitorId: number): Promise<Analysis> {
  return apiFetch<Analysis>(`/api/competitors/${competitorId}/analyze/swot`, {
    method: "POST",
  });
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

export async function deleteAlert(id: number): Promise<void> {
  return apiFetch<void>(`/api/alerts/${id}`, { method: "DELETE" });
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

export async function getSnapshotDiff(
  snapshotNewId: number,
  snapshotOldId: number
): Promise<SnapshotDiffResponse> {
  return apiFetch<SnapshotDiffResponse>(
    `/api/snapshots/${snapshotNewId}/diff?compare_with=${snapshotOldId}`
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

export async function getDigest(days = 7): Promise<DigestResponse> {
  return apiFetch<DigestResponse>(`/api/analytics/digest?days=${days}`);
}

export async function sendDigest(
  days = 7
): Promise<{ digest: DigestResponse; results: Record<string, boolean>; ok: boolean }> {
  return apiFetch(`/api/analytics/digest/send?days=${days}`, { method: "POST" });
}

// ─── Chat ───────────────────────────────────────────────

export async function sendChatMessage(
  message: string,
  competitorId?: number,
  history: { role: string; content: string }[] = []
): Promise<{ response: string; sources: string[]; model_used: string }> {
  return apiFetch("/api/chat", {
    method: "POST",
    body: JSON.stringify({
      message,
      competitor_id: competitorId,
      history,
    }),
  });
}

// ─── System ─────────────────────────────────────────────

export async function getSystemStatus(): Promise<SystemStatus> {
  return apiFetch<SystemStatus>("/api/system/status");
}

export async function testNotification(
  channel: "email" | "slack" | "discord" | "all"
): Promise<{ results: Record<string, boolean>; ok: boolean }> {
  return apiFetch("/api/system/test-notification", {
    method: "POST",
    body: JSON.stringify({ channel }),
  });
}
