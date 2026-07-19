/**
 * RivalWatch — TypeScript Type Definitions
 */

// ─── Competitor ────────────────────────────────────────
export interface Competitor {
  id: number;
  name: string;
  website: string;
  description: string | null;
  logo_url: string | null;
  industry: string | null;
  monitoring_urls: string[];
  monitoring_frequency: string;
  status: "active" | "paused" | "error";
  last_scanned_at: string | null;
  created_at: string;
  updated_at: string;
  total_alerts: number;
  unread_alerts: number;
  total_snapshots: number;
}

export interface CompetitorCreate {
  name: string;
  website: string;
  description?: string;
  logo_url?: string;
  industry?: string;
  monitoring_urls?: string[];
  monitoring_frequency?: string;
}

export interface CompetitorListResponse {
  items: Competitor[];
  total: number;
  page: number;
  page_size: number;
}

// ─── Alert ─────────────────────────────────────────────
export type AlertPriority = "critical" | "high" | "medium" | "low";
export type AlertType =
  | "price_change"
  | "new_product"
  | "offer_launched"
  | "content_update"
  | "new_feature"
  | "hiring_signal"
  | "news_mention"
  | "review_trend"
  | "app_update"
  | "sec_filing"
  | "social_media"
  | "general";

export interface Alert {
  id: number;
  competitor_id: number;
  competitor_name: string;
  alert_type: AlertType;
  priority: AlertPriority;
  title: string;
  summary: string;
  details: Record<string, unknown> | null;
  source_url: string | null;
  is_read: boolean;
  is_notified: boolean;
  created_at: string;
}

export interface AlertStats {
  total: number;
  unread: number;
  by_priority: Record<string, number>;
  by_type: Record<string, number>;
  last_24h: number;
  last_7d: number;
}

// ─── Snapshot ──────────────────────────────────────────
export interface Snapshot {
  id: number;
  competitor_id: number;
  url: string;
  content_hash: string;
  page_title: string | null;
  extracted_data: Record<string, unknown> | null;
  has_changes: boolean;
  change_summary: string | null;
  created_at: string;
}

// ─── Analytics ─────────────────────────────────────────
export interface DashboardOverview {
  total_competitors: number;
  active_competitors: number;
  total_alerts: number;
  unread_alerts: number;
  critical_alerts: number;
  total_snapshots: number;
  alerts_today: number;
  active_jobs: number;
  scheduled_jobs: ScheduledJob[];
}

export interface ScheduledJob {
  id: string;
  name: string;
  next_run: string | null;
  trigger: string;
}

export interface TimelineEvent {
  id: number;
  type: string;
  alert_type: string;
  priority: AlertPriority;
  title: string;
  summary: string;
  source_url: string | null;
  timestamp: string;
}

// ─── Chat ──────────────────────────────────────────────
export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  sources?: string[];
  model_used?: string;
  timestamp: Date;
}
