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

/** Format a date string to relative time (e.g., "2 hours ago") */
export function formatRelativeTime(dateStr: string): string {
  const date = new Date(dateStr);
  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const diffSeconds = Math.floor(diffMs / 1000);
  const diffMinutes = Math.floor(diffSeconds / 60);
  const diffHours = Math.floor(diffMinutes / 60);
  const diffDays = Math.floor(diffHours / 24);

  if (diffSeconds < 60) return "just now";
  if (diffMinutes < 60) return `${diffMinutes}m ago`;
  if (diffHours < 24) return `${diffHours}h ago`;
  if (diffDays < 7) return `${diffDays}d ago`;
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
