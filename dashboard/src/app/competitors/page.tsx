"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  Plus,
  Search,
  Globe,
  Play,
  Pause,
  Trash2,
  Scan,
  ExternalLink,
} from "lucide-react";
import {
  getCompetitors,
  createCompetitor,
  deleteCompetitor,
  triggerScan,
  updateCompetitor,
} from "@/lib/api";
import type { Competitor, CompetitorCreate } from "@/types";
import { formatRelativeTime, getStatusBadge, cn } from "@/lib/utils";

export default function CompetitorsPage() {
  const [competitors, setCompetitors] = useState<Competitor[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [showAddForm, setShowAddForm] = useState(false);
  const [scanningId, setScanningId] = useState<number | null>(null);

  const [formData, setFormData] = useState<CompetitorCreate>({
    name: "",
    website: "",
    description: "",
    industry: "",
    monitoring_urls: [],
    monitoring_frequency: "60",
  });
  const [urlInput, setUrlInput] = useState("");

  useEffect(() => {
    fetchCompetitors();
  }, []);

  async function fetchCompetitors() {
    try {
      const data = await getCompetitors(1, 100, search || undefined);
      setCompetitors(data.items);
    } catch (error) {
      console.error("Failed to fetch competitors:", error);
    } finally {
      setLoading(false);
    }
  }

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    try {
      await createCompetitor(formData);
      setShowAddForm(false);
      setFormData({
        name: "",
        website: "",
        description: "",
        industry: "",
        monitoring_urls: [],
        monitoring_frequency: "60",
      });
      fetchCompetitors();
    } catch (error) {
      console.error("Failed to create competitor:", error);
    }
  }

  async function handleDelete(id: number) {
    if (!confirm("Are you sure you want to delete this competitor?")) return;
    try {
      await deleteCompetitor(id);
      fetchCompetitors();
    } catch (error) {
      console.error("Failed to delete competitor:", error);
    }
  }

  async function handleScan(id: number) {
    setScanningId(id);
    try {
      await triggerScan(id);
      fetchCompetitors();
    } catch (error) {
      console.error("Failed to trigger scan:", error);
    } finally {
      setScanningId(null);
    }
  }

  async function handleToggleStatus(comp: Competitor) {
    const newStatus = comp.status === "active" ? "paused" : "active";
    try {
      await updateCompetitor(comp.id, { status: newStatus });
      fetchCompetitors();
    } catch (error) {
      console.error("Failed to update status:", error);
    }
  }

  function addUrl() {
    if (urlInput.trim()) {
      setFormData({
        ...formData,
        monitoring_urls: [...(formData.monitoring_urls || []), urlInput.trim()],
      });
      setUrlInput("");
    }
  }

  if (loading) {
    return (
      <div className="flex h-[60vh] items-center justify-center">
        <div className="h-7 w-7 animate-spin rounded-full border-2 border-zinc-400 border-t-white" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-zinc-800 pb-5">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white">
            Monitored Competitors
          </h1>
          <p className="mt-1 text-xs font-mono text-zinc-400">
            {competitors.length} TARGETS CONFIGURED
          </p>
        </div>
        <button
          onClick={() => setShowAddForm(!showAddForm)}
          className="flex items-center gap-2 rounded-md border border-zinc-700 bg-zinc-100 px-4 py-2 text-xs font-bold text-black transition-colors hover:bg-white"
        >
          <Plus className="h-4 w-4" />
          Add Target Competitor
        </button>
      </div>

      {/* Search Bar */}
      <div className="relative">
        <Search className="absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-zinc-500" />
        <input
          type="text"
          placeholder="Search by competitor name..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && fetchCompetitors()}
          className="w-full rounded-lg border border-zinc-800 bg-zinc-950 py-2.5 pl-10 pr-4 text-xs font-mono text-white placeholder-zinc-500 outline-none focus:border-zinc-600"
        />
      </div>

      {/* Add Form Modal/Section */}
      {showAddForm && (
        <form
          onSubmit={handleCreate}
          className="contrast-card p-6 space-y-4 border-zinc-700"
        >
          <h3 className="text-sm font-bold tracking-tight text-white uppercase font-mono">
            Register New Competitor
          </h3>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <input
              type="text"
              placeholder="Company Name *"
              required
              value={formData.name}
              onChange={(e) =>
                setFormData({ ...formData, name: e.target.value })
              }
              className="rounded-md border border-zinc-800 bg-black px-3.5 py-2 text-xs text-white placeholder-zinc-500 outline-none focus:border-zinc-600"
            />
            <input
              type="url"
              placeholder="Website URL *"
              required
              value={formData.website}
              onChange={(e) =>
                setFormData({ ...formData, website: e.target.value })
              }
              className="rounded-md border border-zinc-800 bg-black px-3.5 py-2 text-xs text-white placeholder-zinc-500 outline-none focus:border-zinc-600"
            />
            <input
              type="text"
              placeholder="Industry (e.g. SaaS, FinTech)"
              value={formData.industry || ""}
              onChange={(e) =>
                setFormData({ ...formData, industry: e.target.value })
              }
              className="rounded-md border border-zinc-800 bg-black px-3.5 py-2 text-xs text-white placeholder-zinc-500 outline-none focus:border-zinc-600"
            />
            <select
              value={formData.monitoring_frequency}
              onChange={(e) =>
                setFormData({
                  ...formData,
                  monitoring_frequency: e.target.value,
                })
              }
              className="rounded-md border border-zinc-800 bg-black px-3.5 py-2 text-xs font-mono text-white outline-none focus:border-zinc-600"
            >
              <option value="15">Every 15 minutes</option>
              <option value="60">Every 1 hour</option>
              <option value="360">Every 6 hours</option>
              <option value="1440">Daily</option>
            </select>
          </div>

          <textarea
            placeholder="Description (optional)"
            value={formData.description || ""}
            onChange={(e) =>
              setFormData({ ...formData, description: e.target.value })
            }
            rows={2}
            className="w-full rounded-md border border-zinc-800 bg-black px-3.5 py-2 text-xs text-white placeholder-zinc-500 outline-none focus:border-zinc-600"
          />

          <div>
            <label className="text-[11px] font-mono uppercase tracking-wider text-zinc-400">
              Specific Page URLs (Pricing, Blog, Features)
            </label>
            <div className="mt-1.5 flex gap-2">
              <input
                type="url"
                placeholder="https://competitor.com/pricing"
                value={urlInput}
                onChange={(e) => setUrlInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") {
                    e.preventDefault();
                    addUrl();
                  }
                }}
                className="flex-1 rounded-md border border-zinc-800 bg-black px-3.5 py-2 text-xs text-white placeholder-zinc-500 outline-none focus:border-zinc-600"
              />
              <button
                type="button"
                onClick={addUrl}
                className="rounded-md border border-zinc-700 bg-zinc-900 px-3 py-2 text-xs font-bold text-white hover:bg-zinc-800"
              >
                Add URL
              </button>
            </div>
            {(formData.monitoring_urls || []).length > 0 && (
              <div className="mt-2.5 flex flex-wrap gap-2">
                {(formData.monitoring_urls || []).map((url, i) => (
                  <span
                    key={i}
                    className="flex items-center gap-1.5 rounded border border-zinc-800 bg-black px-2.5 py-1 text-[11px] font-mono text-zinc-300"
                  >
                    {new URL(url).pathname || url}
                    <button
                      type="button"
                      onClick={() =>
                        setFormData({
                          ...formData,
                          monitoring_urls: formData.monitoring_urls?.filter(
                            (_, idx) => idx !== i
                          ),
                        })
                      }
                      className="text-zinc-500 hover:text-red-400"
                    >
                      ×
                    </button>
                  </span>
                ))}
              </div>
            )}
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setShowAddForm(false)}
              className="rounded-md border border-zinc-800 px-4 py-2 text-xs text-zinc-400 hover:bg-zinc-900"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="rounded-md border border-zinc-700 bg-zinc-100 px-4 py-2 text-xs font-bold text-black hover:bg-white"
            >
              Save Competitor
            </button>
          </div>
        </form>
      )}

      {/* Grid */}
      {competitors.length === 0 ? (
        <div className="contrast-card flex flex-col items-center justify-center rounded-xl py-20 text-center">
          <Globe className="mb-3 h-10 w-10 text-zinc-700" />
          <h3 className="text-sm font-bold text-white">No competitors found</h3>
          <p className="mt-1 text-xs text-zinc-500">
            Register your first target competitor above
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
          {competitors.map((comp) => (
            <div
              key={comp.id}
              className="contrast-card p-5 flex flex-col justify-between"
            >
              <div>
                <div className="flex items-start justify-between">
                  <div className="flex items-center gap-3">
                    <div className="flex h-9 w-9 items-center justify-center rounded-md border border-zinc-700 bg-zinc-900 font-mono text-sm font-bold text-white">
                      {comp.name.charAt(0)}
                    </div>
                    <div>
                      <Link
                        href={`/competitors/${comp.id}`}
                        className="text-sm font-bold text-white hover:underline"
                      >
                        {comp.name}
                      </Link>
                      <p className="text-[11px] font-mono text-zinc-500">{comp.industry || "General"}</p>
                    </div>
                  </div>
                  <span
                    className={cn(
                      "inline-flex items-center rounded border px-2 py-0.5 text-[10px] font-mono uppercase tracking-wider",
                      getStatusBadge(comp.status)
                    )}
                  >
                    {comp.status}
                  </span>
                </div>

                <a
                  href={comp.website}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="mt-3 inline-flex items-center gap-1 text-xs font-mono text-zinc-400 hover:text-white"
                >
                  <ExternalLink className="h-3 w-3" />
                  {new URL(comp.website).hostname}
                </a>

                {/* Metrics */}
                <div className="mt-4 grid grid-cols-3 gap-2 border-t border-zinc-800/80 pt-4 text-center">
                  <div>
                    <p className="text-base font-bold font-mono text-white">
                      {comp.total_alerts}
                    </p>
                    <p className="text-[10px] font-mono text-zinc-500 uppercase">Alerts</p>
                  </div>
                  <div>
                    <p className="text-base font-bold font-mono text-amber-400">
                      {comp.unread_alerts}
                    </p>
                    <p className="text-[10px] font-mono text-zinc-500 uppercase">Unread</p>
                  </div>
                  <div>
                    <p className="text-base font-bold font-mono text-white">
                      {comp.total_snapshots}
                    </p>
                    <p className="text-[10px] font-mono text-zinc-500 uppercase">Scans</p>
                  </div>
                </div>
              </div>

              {/* Card Footer Actions */}
              <div className="mt-4 flex items-center justify-between border-t border-zinc-800/80 pt-3">
                <p className="text-[10px] font-mono text-zinc-500">
                  {comp.last_scanned_at
                    ? `Scanned ${formatRelativeTime(comp.last_scanned_at)}`
                    : "Never scanned"}
                </p>
                <div className="flex gap-1">
                  <button
                    onClick={() => handleScan(comp.id)}
                    disabled={scanningId === comp.id}
                    title="Scan target"
                    className="rounded border border-zinc-800 bg-zinc-950 p-1.5 text-zinc-300 hover:border-zinc-700 hover:text-white disabled:opacity-50"
                  >
                    <Scan
                      className={cn(
                        "h-3.5 w-3.5",
                        scanningId === comp.id && "animate-spin text-emerald-400"
                      )}
                    />
                  </button>
                  <button
                    onClick={() => handleToggleStatus(comp)}
                    title={comp.status === "active" ? "Pause scanner" : "Resume scanner"}
                    className="rounded border border-zinc-800 bg-zinc-950 p-1.5 text-zinc-300 hover:border-zinc-700 hover:text-amber-400"
                  >
                    {comp.status === "active" ? (
                      <Pause className="h-3.5 w-3.5" />
                    ) : (
                      <Play className="h-3.5 w-3.5" />
                    )}
                  </button>
                  <button
                    onClick={() => handleDelete(comp.id)}
                    title="Delete competitor"
                    className="rounded border border-zinc-800 bg-zinc-950 p-1.5 text-zinc-300 hover:border-zinc-700 hover:text-red-400"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
