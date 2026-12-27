"use client";

import { useEffect, useState } from "react";
import {
  Settings as SettingsIcon,
  Bell,
  Cpu,
  CheckCircle2,
  XCircle,
  Send,
} from "lucide-react";
import { getSystemStatus, testNotification } from "@/lib/api";
import type { SystemStatus } from "@/types";

export default function SettingsPage() {
  const [status, setStatus] = useState<SystemStatus | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [testMessage, setTestMessage] = useState<string | null>(null);
  const [testingChannel, setTestingChannel] = useState<string | null>(null);

  useEffect(() => {
    getSystemStatus()
      .then((data) => {
        setStatus(data);
        setError(null);
      })
      .catch((err) => {
        setError(
          err instanceof Error
            ? err.message
            : "Could not load system status from backend."
        );
      });
  }, []);

  async function handleTest(channel: "email" | "slack" | "discord") {
    setTestingChannel(channel);
    setTestMessage(null);
    setError(null);
    try {
      const res = await testNotification(channel);
      setTestMessage(
        res.ok
          ? `Test notification sent via ${channel}.`
          : `Notification attempt via ${channel} failed. Check backend logs.`
      );
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : `Failed to test ${channel} notification.`
      );
    } finally {
      setTestingChannel(null);
    }
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="border-b border-zinc-800 pb-5">
        <h1 className="text-2xl font-bold tracking-tight text-white">
          System Configuration
        </h1>
        <p className="mt-1 text-xs text-zinc-400">
          Live backend diagnostics, AI provider status &amp; notification tests
        </p>
      </div>

      {error && (
        <div className="rounded-lg border border-red-800/60 bg-red-950/30 px-4 py-3 text-xs text-red-300">
          {error}
        </div>
      )}

      {testMessage && (
        <div className="rounded-lg border border-emerald-800/60 bg-emerald-950/30 px-4 py-3 text-xs text-emerald-300">
          {testMessage}
        </div>
      )}

      {/* AI Provider */}
      <div className="contrast-card p-6 space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <Cpu className="h-4 w-4 text-white" />
            <h2 className="text-xs font-bold uppercase font-mono tracking-wider text-white">
              AI Engine Configuration
            </h2>
          </div>
          {status && (
            <span
              className={`inline-flex items-center gap-1.5 rounded border px-2 py-0.5 text-[10px] font-mono uppercase ${
                status.ai.configured
                  ? "border-emerald-700/80 bg-emerald-950/60 text-emerald-300"
                  : "border-amber-700/80 bg-amber-950/60 text-amber-300"
              }`}
            >
              {status.ai.configured ? (
                <CheckCircle2 className="h-3 w-3" />
              ) : (
                <XCircle className="h-3 w-3" />
              )}
              {status.ai.configured
                ? `Active (${status.ai.provider})`
                : "Diff Fallback Mode"}
            </span>
          )}
        </div>

        <p className="text-xs text-zinc-400 leading-relaxed">
          AI model execution is driven by your local{" "}
          <code className="rounded border border-zinc-700 bg-zinc-900 px-1.5 py-0.5 font-mono text-[11px] text-zinc-200">
            .env
          </code>{" "}
          file. Without an API key, RivalWatch still tracks competitors using
          diff-based alerts.
        </p>

        {status && (
          <div className="rounded-md border border-zinc-800 bg-black p-3 text-xs font-mono text-zinc-300">
            Active Model:{" "}
            <span className="text-emerald-400">{status.ai.model}</span> · Mode:{" "}
            <span className="text-amber-400">{status.ai.mode}</span>
          </div>
        )}

        <div className="overflow-hidden rounded-md border border-zinc-800 bg-black">
          <table className="w-full text-xs font-mono">
            <thead>
              <tr className="border-b border-zinc-800 bg-zinc-950 text-[10px] text-zinc-500 uppercase">
                <th className="px-4 py-2.5 text-left font-semibold">
                  Provider
                </th>
                <th className="px-4 py-2.5 text-left font-semibold">
                  Model Parameter
                </th>
                <th className="px-4 py-2.5 text-left font-semibold">
                  Required Environment Key
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-zinc-800/80 text-zinc-300">
              {[
                {
                  provider: "OpenAI",
                  model: "gpt-4o-mini",
                  key: "OPENAI_API_KEY",
                },
                {
                  provider: "Anthropic",
                  model: "claude-3-5-haiku-20241022",
                  key: "ANTHROPIC_API_KEY",
                },
                {
                  provider: "Google Gemini",
                  model: "gemini/gemini-2.5-flash",
                  key: "GEMINI_API_KEY",
                },
                {
                  provider: "Ollama (Local)",
                  model: "ollama/llama3",
                  key: "OLLAMA_BASE_URL",
                },
              ].map((row) => (
                <tr key={row.provider} className="hover:bg-zinc-900/40">
                  <td className="px-4 py-2.5 font-bold text-white">
                    {row.provider}
                  </td>
                  <td className="px-4 py-2.5">
                    <span className="rounded bg-zinc-900 border border-zinc-800 px-1.5 py-0.5 text-emerald-400">
                      {row.model}
                    </span>
                  </td>
                  <td className="px-4 py-2.5">
                    <span className="rounded bg-zinc-900 border border-zinc-800 px-1.5 py-0.5 text-amber-400">
                      {row.key}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Notifications */}
      <div className="contrast-card p-6">
        <div className="flex items-center gap-2.5 mb-4">
          <Bell className="h-4 w-4 text-amber-400" />
          <h2 className="text-xs font-bold uppercase font-mono tracking-wider text-white">
            Alert Dispatch Channels
          </h2>
        </div>
        <div className="space-y-2.5">
          {[
            {
              id: "email" as const,
              name: "Email (SMTP)",
              keys: "SMTP_HOST, SMTP_USER, SMTP_PASSWORD, SMTP_FROM, ALERT_EMAIL_TO",
              configured: status?.notifications.email ?? false,
            },
            {
              id: "slack" as const,
              name: "Slack Webhook",
              keys: "SLACK_WEBHOOK_URL",
              configured: status?.notifications.slack ?? false,
            },
            {
              id: "discord" as const,
              name: "Discord Webhook",
              keys: "DISCORD_WEBHOOK_URL",
              configured: status?.notifications.discord ?? false,
            },
          ].map((channel) => (
            <div
              key={channel.id}
              className="flex flex-wrap items-center justify-between gap-3 rounded-md border border-zinc-800 bg-black p-3.5"
            >
              <div>
                <p className="text-xs font-bold text-white">{channel.name}</p>
                <p className="text-[11px] font-mono text-zinc-500">
                  Params: {channel.keys}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <span
                  className={`inline-flex items-center gap-1 rounded border px-2 py-0.5 text-[10px] font-mono uppercase ${
                    channel.configured
                      ? "border-emerald-700/80 bg-emerald-950/60 text-emerald-300"
                      : "border-zinc-700 bg-zinc-900 text-zinc-400"
                  }`}
                >
                  {channel.configured ? (
                    <CheckCircle2 className="h-3 w-3" />
                  ) : (
                    <XCircle className="h-3 w-3" />
                  )}
                  {channel.configured ? "Configured" : "Not Set"}
                </span>
                {channel.configured && (
                  <button
                    onClick={() => handleTest(channel.id)}
                    disabled={testingChannel === channel.id}
                    className="inline-flex items-center gap-1 rounded border border-zinc-700 bg-zinc-900 px-2.5 py-1 text-[10px] font-mono font-bold text-white hover:bg-zinc-800 disabled:opacity-50"
                  >
                    <Send className="h-3 w-3" />
                    {testingChannel === channel.id ? "Sending..." : "Test"}
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* System info */}
      <div className="contrast-card p-6">
        <div className="flex items-center gap-2.5 mb-3">
          <SettingsIcon className="h-4 w-4 text-emerald-400" />
          <h2 className="text-xs font-bold uppercase font-mono tracking-wider text-white">
            System Metadata
          </h2>
        </div>
        <div className="space-y-1.5 font-mono text-xs text-zinc-400">
          <p>
            <span className="text-zinc-500">Core Engine:</span> RivalWatch v
            {status?.version ?? "0.1.0"}
          </p>
          <p>
            <span className="text-zinc-500">Scheduler:</span>{" "}
            {status?.scheduler.running
              ? `Running (${status.scheduler.active_jobs} active ${
                  status.scheduler.active_jobs === 1 ? "job" : "jobs"
                })`
              : "Stopped"}
          </p>
          <p>
            <span className="text-zinc-500">Database:</span>{" "}
            {status?.database.engine ?? "sqlite"} (
            {status?.database.competitors ?? 0}{" "}
            {status?.database.competitors === 1 ? "competitor" : "competitors"},{" "}
            {status?.database.snapshots ?? 0}{" "}
            {status?.database.snapshots === 1 ? "snapshot" : "snapshots"},{" "}
            {status?.database.alerts ?? 0}{" "}
            {status?.database.alerts === 1 ? "alert" : "alerts"})
          </p>
          <a
            href="https://github.com/ImaduddeenKhan/RivalWatch"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-block mt-2 text-zinc-300 hover:text-white underline font-mono text-xs"
          >
            View on GitHub (ImaduddeenKhan/RivalWatch) →
          </a>
        </div>
      </div>
    </div>
  );
}
