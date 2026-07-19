"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import {
  ArrowLeft,
  ExternalLink,
  Scan,
  Clock,
  AlertTriangle,
  FileText,
} from "lucide-react";
import { getCompetitor, getTimeline, getSnapshots, triggerScan } from "@/lib/api";
import type { Competitor, TimelineEvent, Snapshot } from "@/types";
import {
  formatDate,
  formatRelativeTime,
  getPriorityBadge,
  formatAlertType,
  getStatusBadge,
  cn,
} from "@/lib/utils";

export default function CompetitorDetailPage() {
  const params = useParams();
  const id = Number(params.id);

  const [competitor, setCompetitor] = useState<Competitor | null>(null);
  const [timeline, setTimeline] = useState<TimelineEvent[]>([]);
  const [snapshots, setSnapshots] = useState<Snapshot[]>([]);
  const [loading, setLoading] = useState(true);
  const [scanning, setScanning] = useState(false);
  const [activeTab, setActiveTab] = useState<"timeline" | "snapshots">(
    "timeline"
  );

  useEffect(() => {
    async function fetchData() {
      try {
        const [compData, timelineData, snapshotData] = await Promise.all([
          getCompetitor(id),
          getTimeline(id, 90),
          getSnapshots(id, 20),
        ]);
        setCompetitor(compData);
        setTimeline(timelineData.timeline);
        setSnapshots(snapshotData);
      } catch (error) {
        console.error("Failed to fetch competitor data:", error);
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, [id]);

  async function handleScan() {
    setScanning(true);
    try {
      await triggerScan(id);
      // Refresh data
      const [compData, timelineData] = await Promise.all([
        getCompetitor(id),
        getTimeline(id, 90),
      ]);
      setCompetitor(compData);
      setTimeline(timelineData.timeline);
    } catch (error) {
      console.error("Failed to scan:", error);
    } finally {
      setScanning(false);
    }
  }

  if (loading) {
    return (
      <div className="flex h-[60vh] items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-2 border-blue-500 border-t-transparent" />
      </div>
    );
  }

  if (!competitor) {
    return (
      <div className="text-center py-20">
        <p className="text-slate-500">Competitor not found</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Back + Header */}
      <Link
        href="/competitors"
        className="inline-flex items-center gap-1 text-sm text-slate-500 hover:text-blue-400"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to Competitors
      </Link>

      <div className="glass rounded-xl p-6">
        <div className="flex items-start justify-between">
          <div className="flex items-center gap-4">
            <div className="flex h-14 w-14 items-center justify-center rounded-xl bg-gradient-to-br from-blue-500/20 to-violet-500/20 text-2xl font-bold text-blue-400">
              {competitor.name.charAt(0)}
            </div>
            <div>
              <h1 className="text-2xl font-bold text-white">
                {competitor.name}
              </h1>
              <div className="mt-1 flex items-center gap-3">
                <a
                  href={competitor.website}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center gap-1 text-sm text-blue-400 hover:text-blue-300"
                >
                  <ExternalLink className="h-3.5 w-3.5" />
                  {new URL(competitor.website).hostname}
                </a>
                {competitor.industry && (
                  <span className="text-sm text-slate-500">
                    · {competitor.industry}
                  </span>
                )}
                <span
                  className={cn(
                    "inline-flex items-center rounded-full border px-2 py-0.5 text-[10px] font-semibold uppercase",
                    getStatusBadge(competitor.status)
                  )}
                >
                  {competitor.status}
                </span>
              </div>
            </div>
          </div>
          <button
            onClick={handleScan}
            disabled={scanning}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-blue-500 disabled:opacity-50"
          >
            <Scan
              className={cn("h-4 w-4", scanning && "animate-spin")}
            />
            {scanning ? "Scanning..." : "Scan Now"}
          </button>
        </div>

        {competitor.description && (
          <p className="mt-4 text-sm text-slate-400">
            {competitor.description}
          </p>
        )}

        {/* Stats Row */}
        <div className="mt-6 grid grid-cols-4 gap-4 border-t border-white/5 pt-6">
          <div className="text-center">
            <p className="text-2xl font-bold text-white">
              {competitor.total_alerts}
            </p>
            <p className="text-xs text-slate-500">Total Alerts</p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-white">
              {competitor.unread_alerts}
            </p>
            <p className="text-xs text-slate-500">Unread</p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-white">
              {competitor.total_snapshots}
            </p>
            <p className="text-xs text-slate-500">Snapshots</p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-white">
              {competitor.monitoring_frequency}m
            </p>
            <p className="text-xs text-slate-500">Interval</p>
          </div>
        </div>

        {/* Monitored URLs */}
        {competitor.monitoring_urls.length > 0 && (
          <div className="mt-6 border-t border-white/5 pt-6">
            <h3 className="text-xs font-medium uppercase tracking-wider text-slate-500">
              Monitored URLs
            </h3>
            <div className="mt-2 flex flex-wrap gap-2">
              {competitor.monitoring_urls.map((url, i) => (
                <a
                  key={i}
                  href={url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="rounded-full border border-white/10 bg-white/5 px-3 py-1 text-xs text-slate-300 hover:border-blue-500/30 hover:text-blue-400"
                >
                  {new URL(url).pathname || url}
                </a>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Tabs */}
      <div className="flex gap-1 rounded-lg bg-white/5 p-1">
        <button
          onClick={() => setActiveTab("timeline")}
          className={cn(
            "flex-1 rounded-md px-4 py-2 text-sm font-medium transition-colors",
            activeTab === "timeline"
              ? "bg-blue-600 text-white"
              : "text-slate-400 hover:text-white"
          )}
        >
          Timeline ({timeline.length})
        </button>
        <button
          onClick={() => setActiveTab("snapshots")}
          className={cn(
            "flex-1 rounded-md px-4 py-2 text-sm font-medium transition-colors",
            activeTab === "snapshots"
              ? "bg-blue-600 text-white"
              : "text-slate-400 hover:text-white"
          )}
        >
          Snapshots ({snapshots.length})
        </button>
      </div>

      {/* Timeline */}
      {activeTab === "timeline" && (
        <div className="space-y-3">
          {timeline.length === 0 ? (
            <div className="glass flex flex-col items-center justify-center rounded-xl py-16 text-center">
              <Clock className="mb-3 h-10 w-10 text-slate-600" />
              <p className="text-sm text-slate-500">No events yet</p>
              <p className="mt-1 text-xs text-slate-600">
                Trigger a scan to start tracking changes
              </p>
            </div>
          ) : (
            timeline.map((event) => (
              <div
                key={event.id}
                className="glass flex items-start gap-4 rounded-xl p-4"
              >
                <div className="mt-1">
                  <span
                    className={cn(
                      "inline-flex items-center rounded-full border px-2 py-0.5 text-[10px] font-semibold uppercase",
                      getPriorityBadge(event.priority)
                    )}
                  >
                    {event.priority}
                  </span>
                </div>
                <div className="flex-1">
                  <p className="text-sm font-medium text-white">
                    {event.title}
                  </p>
                  <p className="mt-1 text-xs text-slate-400">
                    {event.summary}
                  </p>
                  <div className="mt-2 flex items-center gap-3 text-xs text-slate-500">
                    <span>{formatAlertType(event.alert_type)}</span>
                    <span>·</span>
                    <span>{formatRelativeTime(event.timestamp)}</span>
                    {event.source_url && (
                      <>
                        <span>·</span>
                        <a
                          href={event.source_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-blue-400 hover:text-blue-300"
                        >
                          Source →
                        </a>
                      </>
                    )}
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      )}

      {/* Snapshots */}
      {activeTab === "snapshots" && (
        <div className="space-y-3">
          {snapshots.length === 0 ? (
            <div className="glass flex flex-col items-center justify-center rounded-xl py-16 text-center">
              <FileText className="mb-3 h-10 w-10 text-slate-600" />
              <p className="text-sm text-slate-500">No snapshots yet</p>
            </div>
          ) : (
            snapshots.map((snap) => (
              <div key={snap.id} className="glass rounded-xl p-4">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-white">
                      {snap.page_title || snap.url}
                    </p>
                    <p className="text-xs text-slate-500">
                      {new URL(snap.url).pathname} ·{" "}
                      {formatDate(snap.created_at)}
                    </p>
                  </div>
                  {snap.has_changes && (
                    <span className="rounded-full bg-amber-500/10 border border-amber-500/20 px-2 py-0.5 text-[10px] font-semibold text-amber-400">
                      CHANGED
                    </span>
                  )}
                </div>
                {snap.change_summary && (
                  <p className="mt-2 text-xs text-slate-400">
                    {snap.change_summary}
                  </p>
                )}
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}
