"use client";

import { useEffect, useState } from "react";
import {
  Users,
  Bell,
  AlertTriangle,
  Activity,
  Shield,
  Clock,
  Zap,
  ArrowUpRight,
} from "lucide-react";
import Link from "next/link";
import { getDashboardOverview, getAlerts } from "@/lib/api";
import type { DashboardOverview, Alert } from "@/types";
import { formatRelativeTime, getPriorityBadge } from "@/lib/utils";

function StatCard({
  icon: Icon,
  label,
  value,
  accent,
  indicatorColor,
}: {
  icon: React.ElementType;
  label: string;
  value: string | number;
  accent: string;
  indicatorColor: string;
}) {
  return (
    <div className="contrast-card p-5 relative overflow-hidden group">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-[11px] font-mono font-semibold uppercase tracking-wider text-zinc-400">
            {label}
          </p>
          <p className="mt-2 text-3xl font-extrabold text-white tracking-tight">
            {value}
          </p>
        </div>
        <div className={`flex h-11 w-11 items-center justify-center rounded-lg border ${accent}`}>
          <Icon className="h-5 w-5" />
        </div>
      </div>
      <div className={`absolute bottom-0 left-0 right-0 h-[2px] ${indicatorColor} opacity-70 group-hover:opacity-100 transition-opacity`} />
    </div>
  );
}

export default function DashboardPage() {
  const [overview, setOverview] = useState<DashboardOverview | null>(null);
  const [recentAlerts, setRecentAlerts] = useState<Alert[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    async function fetchData() {
      try {
        const [overviewData, alertsData] = await Promise.all([
          getDashboardOverview(),
          getAlerts({ limit: 5, is_read: false }),
        ]);
        if (active) {
          setOverview(overviewData);
          setRecentAlerts(alertsData);
          setError(null);
        }
      } catch (err) {
        if (active) {
          setError(
            err instanceof Error
              ? err.message
              : "Could not connect to the RivalWatch API."
          );
        }
      } finally {
        if (active) setLoading(false);
      }
    }
    fetchData();
    const timer = setInterval(fetchData, 30000);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, []);

  if (loading) {
    return (
      <div className="flex h-[60vh] items-center justify-center">
        <div className="flex flex-col items-center gap-3">
          <div className="h-7 w-7 animate-spin rounded-full border-2 border-zinc-400 border-t-white" />
          <p className="text-xs font-mono text-zinc-500">INITIALIZING DASHBOARD...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-zinc-800 pb-5">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white">
            System Overview
          </h1>
          <p className="mt-1 text-xs text-zinc-400">
            Real-time competitor intelligence & threat monitoring
          </p>
        </div>
        <div className="flex items-center gap-2 rounded-md border border-zinc-800 bg-zinc-950 px-3 py-1.5 text-xs text-zinc-300">
          <div className={`h-2 w-2 rounded-full ${error ? "bg-red-500" : "bg-emerald-500 animate-pulse-dot"}`} />
          <span className="font-mono text-[11px] uppercase tracking-wider text-zinc-400">
            {error ? "API Unreachable" : "System Active"}
          </span>
        </div>
      </div>

      {error && (
        <div className="rounded-lg border border-red-800/60 bg-red-950/30 px-4 py-3 text-xs text-red-300">
          <strong className="font-semibold">Backend connection error:</strong> {error}. Make sure the FastAPI server is running on <code className="rounded bg-black/50 px-1">http://localhost:8000</code>.
        </div>
      )}

      {/* Stats Grid */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          icon={Users}
          label="Competitors"
          value={overview?.active_competitors ?? 0}
          accent="bg-zinc-900 border-zinc-700 text-white"
          indicatorColor="bg-zinc-400"
        />
        <StatCard
          icon={Bell}
          label="Unread Alerts"
          value={overview?.unread_alerts ?? 0}
          accent="bg-amber-950/40 border-amber-800/60 text-amber-400"
          indicatorColor="bg-amber-500"
        />
        <StatCard
          icon={AlertTriangle}
          label="Critical Threats"
          value={overview?.critical_alerts ?? 0}
          accent="bg-red-950/40 border-red-800/60 text-red-400"
          indicatorColor="bg-red-500"
        />
        <StatCard
          icon={Activity}
          label="24H Scans"
          value={overview?.snapshots_today ?? 0}
          accent="bg-emerald-950/40 border-emerald-800/60 text-emerald-400"
          indicatorColor="bg-emerald-500"
        />
      </div>

      {/* Two-column layout */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Recent Alerts */}
        <div className="contrast-card p-6">
          <div className="mb-5 flex items-center justify-between border-b border-zinc-800/80 pb-3">
            <div className="flex items-center gap-2">
              <Bell className="h-4 w-4 text-amber-400" />
              <h2 className="text-sm font-bold tracking-tight text-white uppercase font-mono">
                Recent Alerts
              </h2>
            </div>
            <Link
              href="/alerts"
              className="flex items-center gap-1 text-xs font-semibold text-zinc-400 hover:text-white transition-colors"
            >
              View all <ArrowUpRight className="h-3 w-3" />
            </Link>
          </div>

          {recentAlerts.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-12 text-center">
              <Shield className="mb-3 h-9 w-9 text-zinc-700" />
              <p className="text-xs font-medium text-zinc-400">No unread alerts</p>
              <p className="mt-1 text-[11px] text-zinc-600">
                All monitoring systems report nominal status
              </p>
            </div>
          ) : (
            <div className="space-y-2.5">
              {recentAlerts.map((alert) => (
                <div
                  key={alert.id}
                  className="flex items-start gap-3 rounded-lg border border-zinc-800 bg-black p-3.5 transition-colors hover:border-zinc-700"
                >
                  <div className="mt-0.5">
                    <span
                      className={`inline-flex items-center rounded px-2 py-0.5 text-[10px] font-mono font-bold uppercase ${getPriorityBadge(alert.priority)}`}
                    >
                      {alert.priority}
                    </span>
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-xs font-semibold text-white truncate">
                      {alert.title}
                    </p>
                    <p className="mt-1 text-[11px] text-zinc-400 font-mono">
                      {alert.competitor_name} · {formatRelativeTime(alert.created_at)}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Scheduled Jobs */}
        <div className="contrast-card p-6">
          <div className="mb-5 flex items-center justify-between border-b border-zinc-800/80 pb-3">
            <div className="flex items-center gap-2">
              <Zap className="h-4 w-4 text-emerald-400" />
              <h2 className="text-sm font-bold tracking-tight text-white uppercase font-mono">
                Active Scanners
              </h2>
            </div>
            <span className="rounded bg-zinc-900 border border-zinc-800 px-2 py-0.5 text-[10px] font-mono text-zinc-300">
              {overview?.active_jobs ?? 0} RUNNING
            </span>
          </div>

          {(overview?.scheduled_jobs ?? []).length === 0 ? (
            <div className="flex flex-col items-center justify-center py-12 text-center">
              <Clock className="mb-3 h-9 w-9 text-zinc-700" />
              <p className="text-xs font-medium text-zinc-400">No active scanners</p>
              <p className="mt-1 text-[11px] text-zinc-600">
                Add competitors to enable automated scanning
              </p>
            </div>
          ) : (
            <div className="space-y-2.5">
              {(overview?.scheduled_jobs ?? []).map((job) => (
                <div
                  key={job.id}
                  className="flex items-center justify-between rounded-lg border border-zinc-800 bg-black p-3.5"
                >
                  <div className="flex items-center gap-3">
                    <div className="h-2 w-2 rounded-full bg-emerald-500" />
                    <div>
                      <p className="text-xs font-semibold text-white">
                        {job.name}
                      </p>
                      <p className="text-[11px] font-mono text-zinc-500">{job.trigger}</p>
                    </div>
                  </div>
                  {job.next_run && (
                    <span className="text-[11px] font-mono text-zinc-400 border border-zinc-800 bg-zinc-950 px-2 py-1 rounded">
                      Next: {formatRelativeTime(job.next_run)}
                    </span>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Quick Stats Footer */}
      <div className="grid grid-cols-3 gap-4 border-t border-zinc-800/80 pt-6">
        <div className="contrast-card p-4 text-center">
          <p className="text-2xl font-bold font-mono text-white">
            {overview?.total_snapshots ?? 0}
          </p>
          <p className="text-[11px] font-mono text-zinc-500 uppercase mt-0.5">Total Snapshots</p>
        </div>
        <div className="contrast-card p-4 text-center">
          <p className="text-2xl font-bold font-mono text-white">
            {overview?.total_alerts ?? 0}
          </p>
          <p className="text-[11px] font-mono text-zinc-500 uppercase mt-0.5">Total Alerts</p>
        </div>
        <div className="contrast-card p-4 text-center">
          <p className="text-2xl font-bold font-mono text-white">
            {overview?.total_competitors ?? 0}
          </p>
          <p className="text-[11px] font-mono text-zinc-500 uppercase mt-0.5">Total Competitors</p>
        </div>
      </div>
    </div>
  );
}
