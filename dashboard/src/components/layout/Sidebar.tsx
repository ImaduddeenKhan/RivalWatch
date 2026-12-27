"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Users,
  Bell,
  BarChart3,
  MessageSquare,
  Settings,
  Telescope,
} from "lucide-react";
import { getAlertStats } from "@/lib/api";
import { cn } from "@/lib/utils";

const navItems = [
  { href: "/", label: "Dashboard", icon: LayoutDashboard },
  { href: "/competitors", label: "Competitors", icon: Users },
  { href: "/alerts", label: "Alerts", icon: Bell },
  { href: "/analytics", label: "Analytics", icon: BarChart3 },
  { href: "/chat", label: "AI Chat", icon: MessageSquare },
  { href: "/settings", label: "Settings", icon: Settings },
];

export function Sidebar() {
  const pathname = usePathname();
  const [unreadAlerts, setUnreadAlerts] = useState(0);
  const [backendOnline, setBackendOnline] = useState(true);

  useEffect(() => {
    let active = true;
    async function pollStats() {
      try {
        const stats = await getAlertStats();
        if (active) {
          setUnreadAlerts(stats.unread);
          setBackendOnline(true);
        }
      } catch {
        if (active) {
          setBackendOnline(false);
        }
      }
    }
    pollStats();
    const timer = setInterval(pollStats, 30000);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, [pathname]);

  return (
    <aside className="fixed left-0 top-0 z-40 flex h-screen w-64 flex-col border-r border-zinc-800 bg-black text-zinc-100">
      {/* Logo */}
      <div className="flex h-16 items-center gap-3 border-b border-zinc-800 px-6">
        <div className="flex h-9 w-9 items-center justify-center rounded-lg border border-zinc-700 bg-zinc-900 shadow-inner">
          <Telescope className="h-5 w-5 text-white" />
        </div>
        <div>
          <h1 className="text-base font-bold tracking-tight text-white">RivalWatch</h1>
          <p className="text-[10px] font-semibold tracking-wider text-zinc-500 uppercase">
            Competitor Intel
          </p>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 space-y-1.5 px-3 py-4">
        {navItems.map((item) => {
          const isActive =
            item.href === "/"
              ? pathname === "/"
              : pathname.startsWith(item.href);

          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex items-center gap-3 rounded-md px-3 py-2.5 text-xs font-medium transition-all duration-150",
                isActive
                  ? "bg-zinc-900 text-white border border-zinc-700 font-semibold shadow-sm"
                  : "text-zinc-400 hover:bg-zinc-900/70 hover:text-zinc-100 hover:border hover:border-zinc-800/60"
              )}
            >
              <item.icon
                className={cn(
                  "h-4 w-4 transition-colors",
                  isActive ? "text-white" : "text-zinc-400"
                )}
              />
              <span>{item.label}</span>
              {item.label === "Alerts" && unreadAlerts > 0 && (
                <span className="ml-auto flex h-5 min-w-5 items-center justify-center rounded-full bg-amber-500/20 px-1.5 text-[10px] font-bold text-amber-400 border border-amber-500/30">
                  {unreadAlerts > 99 ? "99+" : unreadAlerts}
                </span>
              )}
            </Link>
          );
        })}
      </nav>

      {/* Footer */}
      <div className="border-t border-zinc-800 bg-black p-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2 text-xs font-medium text-zinc-400">
            <div
              className={cn(
                "h-2 w-2 rounded-full",
                backendOnline ? "bg-emerald-500 animate-pulse-dot" : "bg-red-500"
              )}
            />
            <span className="text-zinc-300">
              {backendOnline ? "Live Monitor" : "API Offline"}
            </span>
          </div>
          <span className="rounded border border-zinc-800 bg-zinc-900 px-1.5 py-0.5 text-[10px] font-mono text-zinc-400">
            v0.1.0
          </span>
        </div>
      </div>
    </aside>
  );
}
