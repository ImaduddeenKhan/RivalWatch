"use client";

import { useCallback, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import {
  ArrowLeft,
  ExternalLink,
  Scan,
  Clock,
  FileText,
  Download,
  GitCompare,
  DollarSign,
  Target,
  Sparkles,
} from "lucide-react";
import {
  getAnalyses,
  getCompetitor,
  getCompetitorReportUrl,
  getScanStatus,
  getSnapshotDiff,
  getSnapshots,
  getTimeline,
  runPricingAnalysis,
  runSwotAnalysis,
  triggerScan,
} from "@/lib/api";
import type {
  Analysis,
  Competitor,
  PricingPlan,
  Snapshot,
  SnapshotDiffResponse,
  TimelineEvent,
} from "@/types";
import {
  formatDate,
  formatRelativeTime,
  getPriorityBadge,
  formatAlertType,
  getStatusBadge,
  safeHostname,
  safePathname,
  cn,
} from "@/lib/utils";

type TabKey = "timeline" | "snapshots" | "pricing" | "swot";

export default function CompetitorDetailPage() {
  const params = useParams();
  const id = Number(params.id);

  const [competitor, setCompetitor] = useState<Competitor | null>(null);
  const [timeline, setTimeline] = useState<TimelineEvent[]>([]);
  const [snapshots, setSnapshots] = useState<Snapshot[]>([]);
  const [analyses, setAnalyses] = useState<Analysis[]>([]);
  const [diffResult, setDiffResult] = useState<SnapshotDiffResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [scanning, setScanning] = useState(false);
  const [analyzingPricing, setAnalyzingPricing] = useState(false);
  const [analyzingSwot, setAnalyzingSwot] = useState(false);
  const [activeTab, setActiveTab] = useState<TabKey>("timeline");

  const fetchData = useCallback(async () => {
    try {
      const [compData, timelineData, snapshotData, analysesData] = await Promise.all([
        getCompetitor(id),
        getTimeline(id, 90),
        getSnapshots(id, 30),
        getAnalyses(id),
      ]);
      setCompetitor(compData);
      setTimeline(timelineData.timeline);
      setSnapshots(snapshotData);
      setAnalyses(analysesData);
      setError(null);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to load competitor data."
      );
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    let active = true;
    Promise.all([
      getCompetitor(id),
      getTimeline(id, 90),
      getSnapshots(id, 30),
      getAnalyses(id),
    ])
      .then(([compData, timelineData, snapshotData, analysesData]) => {
        if (!active) return;
        setCompetitor(compData);
        setTimeline(timelineData.timeline);
        setSnapshots(snapshotData);
        setAnalyses(analysesData);
        setError(null);
      })
      .catch((err) => {
        if (!active) return;
        setError(
          err instanceof Error ? err.message : "Failed to load competitor data."
        );
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [id]);

  async function handleScan() {
    setScanning(true);
    setError(null);
    try {
      await triggerScan(id, false);
      for (let i = 0; i < 30; i++) {
        await new Promise((resolve) => setTimeout(resolve, 2000));
        const status = await getScanStatus(id);
        if (!status.running) break;
      }
      await fetchData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to trigger scan.");
    } finally {
      setScanning(false);
    }
  }

  async function handleCompare(newSnap: Snapshot) {
    const prevSnap = snapshots.find(
      (s) =>
        s.url === newSnap.url &&
        s.id !== newSnap.id &&
        s.created_at < newSnap.created_at
    );
    if (!prevSnap) {
      setError("No earlier snapshot found for this URL to compare against.");
      return;
    }
    try {
      setError(null);
      const diff = await getSnapshotDiff(newSnap.id, prevSnap.id);
      setDiffResult(diff);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to compute diff.");
    }
  }

  async function handleAnalyzePricing() {
    setAnalyzingPricing(true);
    setError(null);
    try {
      await runPricingAnalysis(id);
      await fetchData();
      setActiveTab("pricing");
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to extract pricing."
      );
    } finally {
      setAnalyzingPricing(false);
    }
  }

  async function handleAnalyzeSwot() {
    setAnalyzingSwot(true);
    setError(null);
    try {
      await runSwotAnalysis(id);
      await fetchData();
      setActiveTab("swot");
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to generate SWOT."
      );
    } finally {
      setAnalyzingSwot(false);
    }
  }

  const latestPricing = analyses.find((a) => a.analysis_type === "pricing_analysis");
  const latestSwot = analyses.find((a) => a.analysis_type === "swot_analysis");
  const pricingPlans = Array.isArray(latestPricing?.result?.plans)
    ? (latestPricing.result.plans as PricingPlan[])
    : [];

  const swotList = (key: string): string[] => {
    const val = latestSwot?.result?.[key];
    return Array.isArray(val) ? val.map(String) : [];
  };

  if (loading) {
    return (
      <div className="flex h-[60vh] items-center justify-center">
        <div className="h-7 w-7 animate-spin rounded-full border-2 border-zinc-400 border-t-white" />
      </div>
    );
  }

  if (!competitor) {
    return (
      <div className="text-center py-20 space-y-2">
        <p className="text-zinc-400 text-sm">
          {error || "Competitor not found"}
        </p>
        <Link
          href="/competitors"
          className="inline-flex items-center gap-1 text-xs text-zinc-300 hover:text-white underline"
        >
          Back to Competitors
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <Link
        href="/competitors"
        className="inline-flex items-center gap-1 text-xs text-zinc-400 hover:text-white"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to Competitors
      </Link>

      {error && (
        <div className="rounded-lg border border-red-800/60 bg-red-950/30 px-4 py-3 text-xs text-red-300">
          {error}
        </div>
      )}

      <div className="contrast-card p-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="flex items-center gap-4">
            <div className="flex h-14 w-14 items-center justify-center rounded-xl border border-zinc-700 bg-zinc-900 text-2xl font-bold text-white">
              {competitor.name.charAt(0)}
            </div>
            <div>
              <h1 className="text-2xl font-bold text-white">
                {competitor.name}
              </h1>
              <div className="mt-1 flex flex-wrap items-center gap-3">
                <a
                  href={competitor.website}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center gap-1 text-xs font-mono text-zinc-300 hover:text-white"
                >
                  <ExternalLink className="h-3.5 w-3.5" />
                  {safeHostname(competitor.website)}
                </a>
                {competitor.industry && (
                  <span className="text-xs text-zinc-500">
                    · {competitor.industry}
                  </span>
                )}
                <span
                  className={cn(
                    "inline-flex items-center rounded border px-2 py-0.5 text-[10px] font-mono uppercase",
                    getStatusBadge(competitor.status)
                  )}
                >
                  {competitor.status}
                </span>
              </div>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <a
              href={getCompetitorReportUrl(competitor.id)}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-2 rounded-md border border-zinc-700 bg-zinc-900 px-3.5 py-2 text-xs font-bold text-white hover:bg-zinc-800"
            >
              <Download className="h-4 w-4" />
              HTML Report
            </a>
            <button
              onClick={handleScan}
              disabled={scanning}
              className="flex items-center gap-2 rounded-md border border-zinc-700 bg-zinc-100 px-4 py-2 text-xs font-bold text-black transition-colors hover:bg-white disabled:opacity-50"
            >
              <Scan className={cn("h-4 w-4", scanning && "animate-spin")} />
              {scanning ? "Scanning..." : "Scan Now"}
            </button>
          </div>
        </div>

        {competitor.description && (
          <p className="mt-4 text-xs text-zinc-400">{competitor.description}</p>
        )}

        {/* Stats Row */}
        <div className="mt-6 grid grid-cols-2 sm:grid-cols-4 gap-4 border-t border-zinc-800 pt-6">
          <div className="text-center">
            <p className="text-2xl font-bold font-mono text-white">
              {competitor.total_alerts}
            </p>
            <p className="text-[11px] font-mono text-zinc-500 uppercase">
              Total Alerts
            </p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold font-mono text-amber-400">
              {competitor.unread_alerts}
            </p>
            <p className="text-[11px] font-mono text-zinc-500 uppercase">
              Unread
            </p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold font-mono text-white">
              {competitor.total_snapshots}
            </p>
            <p className="text-[11px] font-mono text-zinc-500 uppercase">
              Snapshots
            </p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold font-mono text-white">
              {competitor.monitoring_frequency}m
            </p>
            <p className="text-[11px] font-mono text-zinc-500 uppercase">
              Interval
            </p>
          </div>
        </div>

        {/* Monitored URLs */}
        {competitor.monitoring_urls.length > 0 && (
          <div className="mt-6 border-t border-zinc-800 pt-6">
            <h3 className="text-[11px] font-mono uppercase tracking-wider text-zinc-500">
              Monitored URLs
            </h3>
            <div className="mt-2 flex flex-wrap gap-2">
              {competitor.monitoring_urls.map((url, i) => (
                <a
                  key={i}
                  href={url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="rounded border border-zinc-800 bg-black px-3 py-1 text-xs font-mono text-zinc-300 hover:border-zinc-600 hover:text-white"
                >
                  {safePathname(url)}
                </a>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Tabs */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-1 rounded-lg border border-zinc-800 bg-black p-1">
        {(
          [
            { key: "timeline", label: `Timeline (${timeline.length})` },
            { key: "snapshots", label: `Snapshots (${snapshots.length})` },
            { key: "pricing", label: "Pricing" },
            { key: "swot", label: "SWOT" },
          ] as { key: TabKey; label: string }[]
        ).map((tab) => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key)}
            className={cn(
              "rounded-md px-4 py-2 text-xs font-bold font-mono uppercase transition-colors",
              activeTab === tab.key
                ? "bg-zinc-900 text-white border border-zinc-700"
                : "text-zinc-500 hover:text-zinc-200"
            )}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Timeline */}
      {activeTab === "timeline" && (
        <div className="space-y-3">
          {timeline.length === 0 ? (
            <div className="contrast-card flex flex-col items-center justify-center py-16 text-center">
              <Clock className="mb-3 h-9 w-9 text-zinc-700" />
              <p className="text-xs font-medium text-zinc-400">No events yet</p>
              <p className="mt-1 text-[11px] text-zinc-600">
                Trigger a scan to start tracking changes
              </p>
            </div>
          ) : (
            timeline.map((event) => (
              <div
                key={event.id}
                className="contrast-card flex items-start gap-4 p-4"
              >
                <div className="mt-0.5">
                  <span
                    className={cn(
                      "inline-flex items-center rounded border px-2 py-0.5 text-[10px] font-mono font-bold uppercase",
                      getPriorityBadge(event.priority)
                    )}
                  >
                    {event.priority}
                  </span>
                </div>
                <div className="flex-1">
                  <p className="text-xs font-bold text-white">{event.title}</p>
                  <p className="mt-1 text-xs text-zinc-400">{event.summary}</p>
                  <div className="mt-2 flex flex-wrap items-center gap-3 text-[11px] font-mono text-zinc-500">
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
                          className="text-zinc-300 hover:text-white hover:underline"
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
          {diffResult && (
            <div className="contrast-card p-4 border-zinc-700 space-y-2">
              <div className="flex items-center justify-between">
                <p className="text-xs font-mono font-bold text-white">
                  Diff: #{diffResult.snapshot_old.id} → #{diffResult.snapshot_new.id} (
                  {diffResult.diff_stats.word_diff >= 0 ? "+" : ""}
                  {diffResult.diff_stats.word_diff} words,{" "}
                  {diffResult.diff_stats.line_diff >= 0 ? "+" : ""}
                  {diffResult.diff_stats.line_diff} lines)
                </p>
                <button
                  onClick={() => setDiffResult(null)}
                  className="text-xs font-mono text-zinc-400 hover:text-white"
                >
                  Close
                </button>
              </div>
              <pre className="max-h-72 overflow-auto rounded border border-zinc-800 bg-black p-3 text-[11px] font-mono text-zinc-300 whitespace-pre-wrap">
                {diffResult.diff_stats.unified_diff || "No line-level differences."}
              </pre>
            </div>
          )}

          {snapshots.length === 0 ? (
            <div className="contrast-card flex flex-col items-center justify-center py-16 text-center">
              <FileText className="mb-3 h-9 w-9 text-zinc-700" />
              <p className="text-xs text-zinc-400">No snapshots yet</p>
            </div>
          ) : (
            snapshots.map((snap) => (
              <div key={snap.id} className="contrast-card p-4">
                <div className="flex items-center justify-between gap-3">
                  <div className="min-w-0">
                    <p className="text-xs font-bold text-white truncate">
                      {snap.page_title || snap.url}
                    </p>
                    <p className="text-[11px] font-mono text-zinc-500">
                      {safePathname(snap.url)} · {formatDate(snap.created_at)}
                    </p>
                  </div>
                  <div className="flex items-center gap-2 shrink-0">
                    {snap.has_changes && (
                      <span className="rounded bg-amber-950/60 border border-amber-700/60 px-2 py-0.5 text-[10px] font-mono font-bold text-amber-400">
                        CHANGED
                      </span>
                    )}
                    <button
                      onClick={() => handleCompare(snap)}
                      className="flex items-center gap-1 rounded border border-zinc-800 bg-zinc-950 px-2 py-1 text-[10px] font-mono text-zinc-300 hover:border-zinc-600 hover:text-white"
                    >
                      <GitCompare className="h-3 w-3" />
                      Diff
                    </button>
                  </div>
                </div>
                {snap.change_summary && (
                  <p className="mt-2 text-xs text-zinc-400">
                    {snap.change_summary}
                  </p>
                )}
              </div>
            ))
          )}
        </div>
      )}

      {/* Pricing */}
      {activeTab === "pricing" && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <p className="text-xs font-mono text-zinc-400">
              {latestPricing
                ? `Last extracted ${formatRelativeTime(latestPricing.created_at)} · Mode: ${latestPricing.model_used || "heuristic"}`
                : "Extract structured pricing tiers from the latest snapshot."}
            </p>
            <button
              onClick={handleAnalyzePricing}
              disabled={analyzingPricing || snapshots.length === 0}
              className="flex items-center gap-1.5 rounded-md border border-zinc-700 bg-zinc-100 px-3.5 py-2 text-xs font-bold text-black hover:bg-white disabled:opacity-50"
            >
              <DollarSign className="h-3.5 w-3.5" />
              {analyzingPricing ? "Extracting..." : "Extract Pricing"}
            </button>
          </div>

          {!latestPricing ? (
            <div className="contrast-card flex flex-col items-center justify-center py-14 text-center">
              <DollarSign className="mb-3 h-9 w-9 text-zinc-700" />
              <p className="text-xs text-zinc-400">
                No pricing extraction yet. Run a scan first, then click Extract Pricing.
              </p>
            </div>
          ) : (
            <div className="space-y-4">
              {latestPricing.summary && (
                <div className="contrast-card p-4 text-xs text-zinc-300">
                  {latestPricing.summary}
                </div>
              )}
              {pricingPlans.length > 0 && (
                <div
                  className={cn(
                    "grid grid-cols-1 gap-4",
                    pricingPlans.length === 4
                      ? "md:grid-cols-2 lg:grid-cols-4"
                      : pricingPlans.length === 2
                        ? "md:grid-cols-2"
                        : "md:grid-cols-3"
                  )}
                >
                  {pricingPlans.map((plan, idx) => (
                    <div key={idx} className="contrast-card p-5 space-y-2">
                      <p className="text-xs font-mono uppercase tracking-wider text-zinc-400">
                        {plan.name}
                      </p>
                      <p className="text-2xl font-extrabold font-mono text-white">
                        {plan.price}
                      </p>
                      {plan.billing_cycle && plan.billing_cycle !== "unknown" && (
                        <p className="text-[11px] font-mono text-emerald-400 uppercase">
                          {plan.billing_cycle}
                        </p>
                      )}
                      {Array.isArray(plan.features) && plan.features.length > 0 && (
                        <ul className="mt-2 space-y-1 border-t border-zinc-800 pt-2 text-[11px] text-zinc-400">
                          {plan.features.slice(0, 5).map((f, fi) => (
                            <li key={fi}>• {f}</li>
                          ))}
                        </ul>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* SWOT */}
      {activeTab === "swot" && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <p className="text-xs font-mono text-zinc-400">
              {latestSwot
                ? `Generated ${formatRelativeTime(latestSwot.created_at)} · Mode: ${latestSwot.model_used || "heuristic"}`
                : "Generate a competitive SWOT snapshot (works with or without an AI key)."}
            </p>
            <button
              onClick={handleAnalyzeSwot}
              disabled={analyzingSwot}
              className="flex items-center gap-1.5 rounded-md border border-zinc-700 bg-zinc-100 px-3.5 py-2 text-xs font-bold text-black hover:bg-white disabled:opacity-50"
            >
              <Sparkles className="h-3.5 w-3.5" />
              {analyzingSwot ? "Generating..." : "Generate SWOT"}
            </button>
          </div>

          {!latestSwot ? (
            <div className="contrast-card flex flex-col items-center justify-center py-14 text-center">
              <Target className="mb-3 h-9 w-9 text-zinc-700" />
              <p className="text-xs text-zinc-400">
                No SWOT analysis yet. Click Generate SWOT to create one.
              </p>
            </div>
          ) : (
            <div className="space-y-4">
              {latestSwot.summary && (
                <div className="contrast-card p-4 text-xs text-zinc-300">
                  {latestSwot.summary}
                </div>
              )}
              <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                {[
                  { key: "strengths", title: "Strengths", accent: "text-emerald-400 border-emerald-800/60" },
                  { key: "weaknesses", title: "Weaknesses", accent: "text-amber-400 border-amber-800/60" },
                  { key: "opportunities", title: "Opportunities", accent: "text-sky-400 border-sky-800/60" },
                  { key: "threats", title: "Threats", accent: "text-red-400 border-red-800/60" },
                ].map((section) => (
                  <div key={section.key} className={cn("contrast-card p-5 space-y-2 border-t-2", section.accent)}>
                    <h3 className={cn("text-xs font-mono font-bold uppercase tracking-wider", section.accent)}>
                      {section.title}
                    </h3>
                    <ul className="space-y-1.5 text-xs text-zinc-300">
                      {swotList(section.key).length > 0 ? (
                        swotList(section.key).map((item, idx) => (
                          <li key={idx}>• {item}</li>
                        ))
                      ) : (
                        <li className="text-zinc-500">No items recorded.</li>
                      )}
                    </ul>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
