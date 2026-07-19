"use client";

import { Settings as SettingsIcon, Key, Bell, Cpu } from "lucide-react";

export default function SettingsPage() {
  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="border-b border-zinc-800 pb-5">
        <h1 className="text-2xl font-bold tracking-tight text-white">
          System Configuration
        </h1>
        <p className="mt-1 text-xs text-zinc-400">
          Environment parameters & provider mappings
        </p>
      </div>

      {/* AI Provider */}
      <div className="contrast-card p-6">
        <div className="flex items-center gap-2.5 mb-4">
          <Cpu className="h-4 w-4 text-white" />
          <h2 className="text-xs font-bold uppercase font-mono tracking-wider text-white">
            AI Engine Configuration
          </h2>
        </div>
        <p className="text-xs text-zinc-400 mb-4 leading-relaxed">
          AI model execution is driven by your server's <code className="rounded border border-zinc-700 bg-zinc-900 px-1.5 py-0.5 font-mono text-[11px] text-zinc-200">.env</code> configuration file.
          Modify <code className="rounded border border-zinc-700 bg-zinc-900 px-1.5 py-0.5 font-mono text-[11px] text-amber-400">AI_MODEL</code> to switch provider targets.
        </p>
        <div className="overflow-hidden rounded-md border border-zinc-800 bg-black">
          <table className="w-full text-xs font-mono">
            <thead>
              <tr className="border-b border-zinc-800 bg-zinc-950 text-[10px] text-zinc-500 uppercase">
                <th className="px-4 py-2.5 text-left font-semibold">Provider</th>
                <th className="px-4 py-2.5 text-left font-semibold">Model Parameter</th>
                <th className="px-4 py-2.5 text-left font-semibold">Required Environment Key</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-zinc-800/80 text-zinc-300">
              {[
                { provider: "OpenAI", model: "gpt-5.5", key: "OPENAI_API_KEY" },
                { provider: "Anthropic", model: "claude-sonnet-5", key: "ANTHROPIC_API_KEY" },
                { provider: "Google Gemini", model: "gemini/gemini-3.5-flash", key: "GEMINI_API_KEY" },
                { provider: "Ollama (Local)", model: "ollama/llama3", key: "OLLAMA_BASE_URL" },
              ].map((row) => (
                <tr key={row.provider} className="hover:bg-zinc-900/40">
                  <td className="px-4 py-2.5 font-bold text-white">{row.provider}</td>
                  <td className="px-4 py-2.5">
                    <span className="rounded bg-zinc-900 border border-zinc-800 px-1.5 py-0.5 text-emerald-400">{row.model}</span>
                  </td>
                  <td className="px-4 py-2.5">
                    <span className="rounded bg-zinc-900 border border-zinc-800 px-1.5 py-0.5 text-amber-400">{row.key}</span>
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
            { name: "Email (SMTP)", keys: "SMTP_HOST, SMTP_USER, SMTP_PASSWORD", status: "Active" },
            { name: "Slack Webhook", keys: "SLACK_WEBHOOK_URL", status: "Active" },
            { name: "Discord Webhook", keys: "DISCORD_WEBHOOK_URL", status: "Active" },
          ].map((channel) => (
            <div key={channel.name} className="flex items-center justify-between rounded-md border border-zinc-800 bg-black p-3.5">
              <div>
                <p className="text-xs font-bold text-white">{channel.name}</p>
                <p className="text-[11px] font-mono text-zinc-500">Params: {channel.keys}</p>
              </div>
              <div className="flex items-center gap-1.5 font-mono text-[11px] text-zinc-400">
                <Key className="h-3 w-3" />
                Configured in .env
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
          <p><span className="text-zinc-500">Core Engine:</span> RivalWatch v0.1.0</p>
          <p><span className="text-zinc-500">License:</span> MIT (Open Source)</p>
          <p><span className="text-zinc-500">Database Engine:</span> SQLite (aiosqlite)</p>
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
