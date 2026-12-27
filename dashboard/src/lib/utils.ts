/**
 * RivalWatch — High-Contrast Utility Functions
 */

import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

/** Merge Tailwind classes safely */
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

/** Format a date string to a readable format */
export function formatDate(dateStr: string | null): string {
  if (!dateStr) return "Never";
  const date = new Date(dateStr);
  return date.toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

/** Format a date string to relative time (e.g., "2h ago" or "in 45m") */
export function formatRelativeTime(dateStr: string): string {
  const date = new Date(dateStr);
  if (Number.isNaN(date.getTime())) return dateStr;
  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const isFuture = diffMs < 0;
  const absSeconds = Math.floor(Math.abs(diffMs) / 1000);
  const absMinutes = Math.floor(absSeconds / 60);
  const absHours = Math.floor(absMinutes / 60);
  const absDays = Math.floor(absHours / 24);

  if (isFuture) {
    if (absSeconds < 60) return "in <1m";
    if (absMinutes < 60) return `in ${absMinutes}m`;
    if (absHours < 24) return `in ${absHours}h`;
    if (absDays < 7) return `in ${absDays}d`;
    return formatDate(dateStr);
  }

  if (absSeconds < 60) return "just now";
  if (absMinutes < 60) return `${absMinutes}m ago`;
  if (absHours < 24) return `${absHours}h ago`;
  if (absDays < 7) return `${absDays}d ago`;
  return formatDate(dateStr);
}

/** Get high-contrast priority color */
export function getPriorityColor(priority: string): string {
  const colors: Record<string, string> = {
    critical: "text-red-400",
    high: "text-amber-400",
    medium: "text-sky-400",
    low: "text-emerald-400",
  };
  return colors[priority] || "text-zinc-400";
}

/** Get high-contrast priority badge styles */
export function getPriorityBadge(priority: string): string {
  const styles: Record<string, string> = {
    critical: "bg-red-950/60 text-red-400 border-red-700/60 font-semibold",
    high: "bg-amber-950/60 text-amber-400 border-amber-700/60 font-semibold",
    medium: "bg-sky-950/60 text-sky-400 border-sky-700/60 font-semibold",
    low: "bg-emerald-950/60 text-emerald-400 border-emerald-700/60 font-semibold",
  };
  return styles[priority] || "bg-zinc-900 text-zinc-400 border-zinc-700 font-medium";
}

/** Get high-contrast status badge styles */
export function getStatusBadge(status: string): string {
  const styles: Record<string, string> = {
    active: "bg-emerald-950/80 text-emerald-300 border-emerald-600/80 font-bold",
    paused: "bg-zinc-900 text-zinc-300 border-zinc-700 font-semibold",
    error: "bg-red-950/80 text-red-400 border-red-700/80 font-bold",
  };
  return styles[status] || "bg-zinc-900 text-zinc-400 border-zinc-800";
}

/** Format alert type for display */
export function formatAlertType(type: string): string {
  return type
    .replace(/_/g, " ")
    .replace(/\b\w/g, (c) => c.toUpperCase());
}

/** Safely extract hostname from a URL without throwing on malformed input */
export function safeHostname(url: string): string {
  try {
    const normalized = url.includes("://") ? url : `https://${url}`;
    return new URL(normalized).hostname;
  } catch {
    return url;
  }
}

/** Safely extract pathname from a URL without throwing on malformed input */
export function safePathname(url: string): string {
  try {
    const normalized = url.includes("://") ? url : `https://${url}`;
    const parsed = new URL(normalized);
    return parsed.pathname && parsed.pathname !== "/" ? parsed.pathname : parsed.hostname;
  } catch {
    return url;
  }
}
