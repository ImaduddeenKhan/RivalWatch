"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { BarChart3, TrendingUp, Users, Send } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { getComparison, getAlertStats, getDigest, sendDigest } from "@/lib/api";
import type { AlertStats, DigestResponse } from "@/types";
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
  const [digest, setDigest] = useState<DigestResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [digestNotice, setDigestNotice] = useState<string | null>(null);
  const [sendingDigest, setSendingDigest] = useState(false);

  useEffect(() => {
    let active = true;
    Promise.all([getComparison(), getAlertStats(), getDigest(7)])
      .then(([compData, statsData, digestData]) => {
        if (!active) return;
        setCompetitors((compData.competitors as unknown) as ComparisonItem[]);
        setStats(statsData);
        setDigest(digestData);
        setError(null);
      })
      .catch((err) => {
        if (!active) return;
        setError(err instanceof Error ? err.message : "Failed to fetch analytics.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  async function handleSendDigest() {
    setSendingDigest(true);
    setDigestNotice(null);
    setError(null);
    try {
      const res = await sendDigest(7);
      setDigestNotice(
        res.ok
          ? "7-day intelligence digest sent to configured channels."
          : "Digest dispatch failed. Check notification settings."
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to send digest.");
    } finally {
      setSendingDigest(false);
    }
  }

  const alertTypeChartData = stats
    ? Object.entries(stats.by_type)
        .sort(([, a], [, b]) => b - a)
        .map(([type, count]) => ({
          type: type.replace(/_/g, " ").toUpperCase(),
          count,
        }))
    : [];

  const activityChartData = competitors.map((c) => ({
    name: c.name.length > 14 ? `${c.name.slice(0, 12)}…` : c.name,
    alerts: c.total_alerts,
    snapshots: c.total_snapshots,
  }));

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
          Intelligence &amp; Analytics
        </h1>
        <p className="mt-1 text-xs text-zinc-400">
          Aggregated trend distribution, competitor charts &amp; weekly digests
        </p>
      </div>

      {error && (
        <div className="rounded-lg border border-red-800/60 bg-red-950/30 px-4 py-3 text-xs text-red-300">
          {error}
        </div>
      )}

      {digestNotice && (
        <div className="rounded-lg border border-emerald-800/60 bg-emerald-950/30 px-4 py-3 text-xs text-emerald-300">
          {digestNotice}
        </div>
      )}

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
                <p className="text-[11px] font-mono text-zinc-500 uppercase">
                  {competitors.length === 1 ? "Competitor Tracked" : "Competitors Tracked"}
                </p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Weekly Digest Card */}
      {digest && (
        <div className="contrast-card p-6 space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h2 className="text-xs font-bold uppercase font-mono tracking-wider text-zinc-300">
              7-Day Intelligence Digest
            </h2>
            <button
              onClick={handleSendDigest}
              disabled={sendingDigest}
              className="flex items-center gap-1.5 rounded-md border border-zinc-700 bg-zinc-900 px-3 py-1.5 text-[11px] font-mono font-bold text-white hover:bg-zinc-800 disabled:opacity-50"
            >
              <Send className="h-3 w-3" />
              {sendingDigest ? "Sending..." : "Send Digest"}
            </button>
          </div>
          <p className="text-xs text-zinc-300 leading-relaxed">
            {digest.summary_text}
          </p>
        </div>
      )}

      {/* Recharts Visualizations */}
      {(activityChartData.length > 0 || alertTypeChartData.length > 0) && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          {activityChartData.length > 0 && (
            <div className="contrast-card p-6">
              <h2 className="mb-4 text-xs font-bold uppercase font-mono tracking-wider text-zinc-300">
                Alerts vs. Snapshots by Competitor
              </h2>
              <div className="h-64 w-full min-w-0">
                <ResponsiveContainer width="100%" height="100%" minWidth={0}>
                  <BarChart data={activityChartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
                    <XAxis dataKey="name" stroke="#a1a1aa" tick={{ fontSize: 11 }} />
                    <YAxis stroke="#a1a1aa" tick={{ fontSize: 11 }} allowDecimals={false} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "#09090b",
                        border: "1px solid #27272a",
                        fontSize: "12px",
                      }}
                    />
                    <Bar dataKey="alerts" name="Alerts" fill="#f59e0b" radius={[4, 4, 0, 0]} isAnimationActive={false} />
                    <Bar dataKey="snapshots" name="Snapshots" fill="#e4e4e7" radius={[4, 4, 0, 0]} isAnimationActive={false} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          )}

          {alertTypeChartData.length > 0 && (
            <div className="contrast-card p-6">
              <h2 className="mb-4 text-xs font-bold uppercase font-mono tracking-wider text-zinc-300">
                Alert Type Breakdown
              </h2>
              <div className="h-64 w-full min-w-0">
                <ResponsiveContainer width="100%" height="100%" minWidth={0}>
                  <BarChart data={alertTypeChartData} layout="vertical">
                    <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
                    <XAxis type="number" stroke="#a1a1aa" tick={{ fontSize: 11 }} allowDecimals={false} />
                    <YAxis dataKey="type" type="category" width={120} stroke="#a1a1aa" tick={{ fontSize: 10 }} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "#09090b",
                        border: "1px solid #27272a",
                        fontSize: "12px",
                      }}
                    />
                    <Bar dataKey="count" name="Count" fill="#38bdf8" radius={[0, 4, 4, 0]} isAnimationActive={false} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          )}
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
                          <Link
                            href={`/competitors/${comp.id}`}
                            className="font-bold text-white hover:underline"
                          >
                            {comp.name}
                          </Link>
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
