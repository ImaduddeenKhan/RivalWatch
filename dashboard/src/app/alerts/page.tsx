"use client";

import { useCallback, useEffect, useState } from "react";
import {
  Check,
  CheckCheck,
  ExternalLink,
  ShieldAlert,
  Trash2,
} from "lucide-react";
import {
  deleteAlert,
  getAlerts,
  getAlertStats,
  markAlertRead,
  markAllAlertsRead,
} from "@/lib/api";
import type { Alert, AlertStats } from "@/types";
import {
  formatRelativeTime,
  getPriorityBadge,
  formatAlertType,
  cn,
} from "@/lib/utils";

export default function AlertsPage() {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [stats, setStats] = useState<AlertStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filter, setFilter] = useState<string>("");

  const fetchData = useCallback(async () => {
    try {
      const params: Parameters<typeof getAlerts>[0] = { limit: 100 };
      if (filter) params.priority = filter;

      const [alertsData, statsData] = await Promise.all([
        getAlerts(params),
        getAlertStats(),
      ]);
      setAlerts(alertsData);
      setStats(statsData);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to fetch alerts.");
    } finally {
      setLoading(false);
    }
  }, [filter]);

  useEffect(() => {
    let active = true;
    const params: Parameters<typeof getAlerts>[0] = { limit: 100 };
    if (filter) params.priority = filter;

    Promise.all([getAlerts(params), getAlertStats()])
      .then(([alertsData, statsData]) => {
        if (!active) return;
        setAlerts(alertsData);
        setStats(statsData);
        setError(null);
      })
      .catch((err) => {
        if (!active) return;
        setError(err instanceof Error ? err.message : "Failed to fetch alerts.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [filter]);

  async function handleMarkRead(id: number) {
    try {
      await markAlertRead(id);
      setAlerts((prev) =>
        prev.map((a) => (a.id === id ? { ...a, is_read: true } : a))
      );
      setStats((prev) =>
        prev ? { ...prev, unread: Math.max(0, prev.unread - 1) } : prev
      );
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to mark alert read."
      );
    }
  }

  async function handleDelete(id: number) {
    try {
      await deleteAlert(id);
      await fetchData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete alert.");
    }
  }

  async function handleMarkAllRead() {
    try {
      await markAllAlertsRead();
      await fetchData();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to mark all alerts read."
      );
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-zinc-800 pb-5">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white">
            Security & Intel Alerts
          </h1>
          <p className="mt-1 text-xs font-mono text-zinc-400">
            {stats?.unread ?? 0} UNREAD · {stats?.total ?? 0} TOTAL DISPATCHED
          </p>
        </div>
        <button
          onClick={handleMarkAllRead}
          className="flex items-center gap-2 rounded-md border border-zinc-700 bg-zinc-900 px-3.5 py-2 text-xs font-bold text-white transition-colors hover:bg-zinc-800"
        >
          <CheckCheck className="h-4 w-4" />
          Mark All Read
        </button>
      </div>

      {error && (
        <div className="rounded-lg border border-red-800/60 bg-red-950/30 px-4 py-3 text-xs text-red-300">
          {error}
        </div>
      )}

      {/* Stats Filter Cards */}
      {stats && (
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          {(["critical", "high", "medium", "low"] as const).map((priority) => (
            <button
              key={priority}
              onClick={() => setFilter(filter === priority ? "" : priority)}
              className={cn(
                "contrast-card p-4 text-center transition-all cursor-pointer",
                filter === priority && "border-white bg-zinc-900"
              )}
            >
              <p className="text-2xl font-extrabold font-mono text-white">
                {stats.by_priority[priority] ?? 0}
              </p>
              <p
                className={cn(
                  "text-[10px] font-mono font-bold uppercase tracking-wider mt-1",
                  priority === "critical" && "text-red-400",
                  priority === "high" && "text-amber-400",
                  priority === "medium" && "text-sky-400",
                  priority === "low" && "text-emerald-400"
                )}
              >
                {priority}
              </p>
            </button>
          ))}
        </div>
      )}

      {/* Alert Feed */}
      {loading ? (
        <div className="flex h-40 items-center justify-center">
          <div className="h-7 w-7 animate-spin rounded-full border-2 border-zinc-400 border-t-white" />
        </div>
      ) : alerts.length === 0 ? (
        <div className="contrast-card flex flex-col items-center justify-center rounded-xl py-20 text-center">
          <ShieldAlert className="mb-3 h-10 w-10 text-zinc-700" />
          <h3 className="text-sm font-bold text-white">No alerts found</h3>
          <p className="mt-1 text-xs text-zinc-500">
            {filter
              ? `No ${filter} priority alerts`
              : "System has detected no competitor updates"}
          </p>
        </div>
      ) : (
        <div className="space-y-2.5">
          {alerts.map((alert) => (
            <div
              key={alert.id}
              className={cn(
                "contrast-card flex items-start gap-4 p-4 transition-colors",
                !alert.is_read && "border-l-4 border-l-amber-500 bg-zinc-950/80"
              )}
            >
              <div className="mt-0.5 shrink-0">
                <span
                  className={cn(
                    "inline-flex items-center rounded px-2 py-0.5 text-[10px] font-mono font-bold uppercase tracking-wider border",
                    getPriorityBadge(alert.priority)
                  )}
                >
                  {alert.priority}
                </span>
              </div>

              <div className="flex-1 min-w-0">
                <p
                  className={cn(
                    "text-xs font-bold tracking-tight",
                    alert.is_read ? "text-zinc-400" : "text-white"
                  )}
                >
                  {alert.title}
                </p>
                <p className="mt-1 text-xs text-zinc-400 leading-relaxed">
                  {alert.summary}
                </p>
                <div className="mt-2.5 flex flex-wrap items-center gap-3 text-[11px] font-mono text-zinc-500">
                  <span className="font-bold text-zinc-300">
                    {alert.competitor_name}
                  </span>
                  <span>·</span>
                  <span>{formatAlertType(alert.alert_type)}</span>
                  <span>·</span>
                  <span>{formatRelativeTime(alert.created_at)}</span>
                  {alert.source_url && (
                    <>
                      <span>·</span>
                      <a
                        href={alert.source_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-1 text-zinc-300 hover:text-white hover:underline"
                      >
                        <ExternalLink className="h-3 w-3" />
                        Source Link
                      </a>
                    </>
                  )}
                </div>
              </div>

              <div className="flex shrink-0 gap-1">
                {!alert.is_read && (
                  <button
                    onClick={() => handleMarkRead(alert.id)}
                    title="Mark as read"
                    className="rounded border border-zinc-800 bg-zinc-900 p-1.5 text-zinc-400 hover:border-zinc-700 hover:text-emerald-400"
                  >
                    <Check className="h-4 w-4" />
                  </button>
                )}
                <button
                  onClick={() => handleDelete(alert.id)}
                  title="Delete alert"
                  className="rounded border border-zinc-800 bg-zinc-900 p-1.5 text-zinc-400 hover:border-zinc-700 hover:text-red-400"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
