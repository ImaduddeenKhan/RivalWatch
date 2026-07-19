"use client";

import { useEffect, useState } from "react";
import { BarChart3, TrendingUp, Users } from "lucide-react";
import { getComparison, getAlertStats } from "@/lib/api";
import type { AlertStats } from "@/types";
import { formatRelativeTime, cn } from "@/lib/utils";

interface ComparisonItem {
  id: number;
  name: string;
  website: string;
  industry: string | null;
  status: string;
  total_alerts: number;
  alerts_last_7d: number;
  total_snapshots: number;
  last_scanned_at: string | null;
  monitoring_frequency: string;
}

export default function AnalyticsPage() {
  const [competitors, setCompetitors] = useState<ComparisonItem[]>([]);
  const [stats, setStats] = useState<AlertStats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchData() {
      try {
        const [compData, statsData] = await Promise.all([
          getComparison(),
          getAlertStats(),
        ]);
        setCompetitors((compData.competitors as unknown) as ComparisonItem[]);
        setStats(statsData);
      } catch (error) {
        console.error("Failed to fetch analytics:", error);
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, []);

  if (loading) {
    return (
      <div className="flex h-[60vh] items-center justify-center">
        <div className="h-7 w-7 animate-spin rounded-full border-2 border-zinc-400 border-t-white" />
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="border-b border-zinc-800 pb-5">
        <h1 className="text-2xl font-bold tracking-tight text-white">
          Intelligence & Analytics
        </h1>
        <p className="mt-1 text-xs text-zinc-400">
          Aggregated trend distribution & competitor matrix
        </p>
      </div>

      {/* Alert Trend Stats */}
      {stats && (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
          <div className="contrast-card p-5">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded border border-zinc-700 bg-zinc-900 text-white font-bold">
                <BarChart3 className="h-5 w-5" />
              </div>
              <div>
                <p className="text-2xl font-extrabold font-mono text-white">
                  {stats.last_24h}
                </p>
                <p className="text-[11px] font-mono text-zinc-500 uppercase">Alerts (24h)</p>
              </div>
            </div>
          </div>
          <div className="contrast-card p-5">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded border border-zinc-700 bg-zinc-900 text-amber-400 font-bold">
                <TrendingUp className="h-5 w-5" />
              </div>
              <div>
                <p className="text-2xl font-extrabold font-mono text-white">
                  {stats.last_7d}
                </p>
                <p className="text-[11px] font-mono text-zinc-500 uppercase">Alerts (7d)</p>
              </div>
            </div>
          </div>
          <div className="contrast-card p-5">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded border border-zinc-700 bg-zinc-900 text-emerald-400 font-bold">
                <Users className="h-5 w-5" />
              </div>
              <div>
                <p className="text-2xl font-extrabold font-mono text-white">
                  {competitors.length}
                </p>
                <p className="text-[11px] font-mono text-zinc-500 uppercase">Competitors Tracked</p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Alert Type Distribution */}
      {stats && Object.keys(stats.by_type).length > 0 && (
        <div className="contrast-card p-6">
          <h2 className="mb-4 text-xs font-bold uppercase font-mono tracking-wider text-zinc-300">
            Alert Type Breakdown
          </h2>
          <div className="space-y-3">
            {Object.entries(stats.by_type)
              .sort(([, a], [, b]) => b - a)
              .map(([type, count]) => {
                const maxCount = Math.max(
                  ...Object.values(stats.by_type)
                );
                const percentage = (count / maxCount) * 100;

                return (
                  <div key={type} className="space-y-1">
                    <div className="flex items-center justify-between text-xs font-mono">
                      <span className="text-zinc-300">
                        {type.replace(/_/g, " ").toUpperCase()}
                      </span>
                      <span className="font-bold text-white">{count}</span>
                    </div>
                    <div className="h-2 w-full overflow-hidden rounded bg-zinc-900 border border-zinc-800">
                      <div
                        className="h-full bg-zinc-100 transition-all duration-500"
                        style={{ width: `${percentage}%` }}
                      />
                    </div>
                  </div>
                );
              })}
          </div>
        </div>
      )}

      {/* Competitor Matrix Table */}
      <div className="contrast-card overflow-hidden">
        <div className="border-b border-zinc-800 px-6 py-4">
          <h2 className="text-xs font-bold uppercase font-mono tracking-wider text-zinc-300">
            Competitor Intelligence Matrix
          </h2>
        </div>
        {competitors.length === 0 ? (
          <div className="px-6 py-16 text-center">
            <p className="text-xs text-zinc-500 font-mono">
              NO COMPETITOR DATA TO DISPLAY
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-zinc-800 bg-black text-[11px] font-mono text-zinc-500 uppercase">
                  <th className="px-6 py-3 text-left font-semibold">Competitor</th>
                  <th className="px-6 py-3 text-center font-semibold">Status</th>
                  <th className="px-6 py-3 text-center font-semibold">Total Alerts</th>
                  <th className="px-6 py-3 text-center font-semibold">Alerts (7d)</th>
                  <th className="px-6 py-3 text-center font-semibold">Snapshots</th>
                  <th className="px-6 py-3 text-center font-semibold">Last Scan</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-zinc-800/80 font-mono text-xs">
                {competitors.map((comp) => (
                  <tr
                    key={comp.id}
                    className="transition-colors hover:bg-zinc-900/50"
                  >
                    <td className="px-6 py-4">
                      <div className="flex items-center gap-3">
                        <div className="flex h-8 w-8 items-center justify-center rounded border border-zinc-700 bg-zinc-900 font-bold text-white">
                          {comp.name.charAt(0)}
                        </div>
                        <div>
                          <a
                            href={`/competitors/${comp.id}`}
                            className="font-bold text-white hover:underline"
                          >
                            {comp.name}
                          </a>
                          <p className="text-[10px] text-zinc-500">
                            {comp.industry || "General"}
                          </p>
                        </div>
                      </div>
                    </td>
                    <td className="px-6 py-4 text-center">
                      <span
                        className={cn(
                          "inline-flex items-center rounded border px-2 py-0.5 text-[10px] uppercase font-bold",
                          comp.status === "active"
                            ? "bg-emerald-950/80 text-emerald-400 border-emerald-700/80"
                            : "bg-zinc-900 text-zinc-400 border-zinc-700"
                        )}
                      >
                        {comp.status}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-center font-bold text-white">
                      {comp.total_alerts}
                    </td>
                    <td className="px-6 py-4 text-center font-bold text-amber-400">
                      {comp.alerts_last_7d}
                    </td>
                    <td className="px-6 py-4 text-center font-bold text-white">
                      {comp.total_snapshots}
                    </td>
                    <td className="px-6 py-4 text-center text-zinc-400">
                      {comp.last_scanned_at
                        ? formatRelativeTime(comp.last_scanned_at)
                        : "Never"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
