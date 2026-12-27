"use client";

import { useEffect, useRef, useState } from "react";
import { Send, Bot, User, Terminal } from "lucide-react";
import { getCompetitors, sendChatMessage } from "@/lib/api";
import type { ChatMessage, Competitor } from "@/types";
import { cn } from "@/lib/utils";

export default function ChatPage() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [competitors, setCompetitors] = useState<Competitor[]>([]);
  const [selectedCompetitorId, setSelectedCompetitorId] = useState<string>("");
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    getCompetitors(1, 100)
      .then((res) => setCompetitors(res.items))
      .catch(() => {
        // Non-blocking: chat can still run in general scope
      });
  }, []);

  useEffect(() => {
    scrollRef.current?.scrollTo({
      top: scrollRef.current.scrollHeight,
      behavior: "smooth",
    });
  }, [messages]);

  async function handleSend(e: React.FormEvent) {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const userMessage: ChatMessage = {
      role: "user",
      content: input.trim(),
      timestamp: new Date(),
    };

    const historyPayload = messages.slice(-8).map((m) => ({
      role: m.role,
      content: m.content,
    }));

    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setLoading(true);

    try {
      const compId = selectedCompetitorId
        ? Number(selectedCompetitorId)
        : undefined;
      const response = await sendChatMessage(
        userMessage.content,
        compId,
        historyPayload
      );

      const assistantMessage: ChatMessage = {
        role: "assistant",
        content: response.response,
        sources: response.sources,
        model_used: response.model_used,
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err) {
      const message =
        err instanceof Error
          ? err.message
          : "Verify the backend server is running and your AI provider key is set in .env.";
      const errorMessage: ChatMessage = {
        role: "assistant",
        content: `AI Query Error: ${message}`,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  }

  const suggestedQuestions = [
    "What competitors am I tracking?",
    "Show me recent pricing changes",
    "Which competitor is most active?",
    "Summarize all alerts from the past week",
  ];

  return (
    <div className="flex h-[calc(100vh-8rem)] flex-col">
      {/* Header */}
      <div className="mb-4 flex flex-wrap items-end justify-between gap-3 border-b border-zinc-800 pb-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white">
            AI Intelligence Terminal
          </h1>
          <p className="mt-1 text-xs font-mono text-zinc-400">
            Query competitor data & market shifts in natural language
          </p>
        </div>
        <select
          value={selectedCompetitorId}
          onChange={(e) => setSelectedCompetitorId(e.target.value)}
          className="rounded-md border border-zinc-800 bg-zinc-950 px-3 py-1.5 text-xs font-mono text-zinc-200 outline-none focus:border-zinc-600"
        >
          <option value="">All competitors</option>
          {competitors.map((c) => (
            <option key={c.id} value={c.id}>
              Scope: {c.name}
            </option>
          ))}
        </select>
      </div>

      {/* Chat Container */}
      <div
        ref={scrollRef}
        className="flex-1 overflow-y-auto rounded-xl border border-zinc-800 bg-black p-4 space-y-4"
      >
        {messages.length === 0 ? (
          <div className="flex h-full flex-col items-center justify-center text-center">
            <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-xl border border-zinc-700 bg-zinc-900">
              <Terminal className="h-7 w-7 text-white" />
            </div>
            <h2 className="text-base font-bold text-white tracking-tight">
              RivalWatch Intelligence Prompt
            </h2>
            <p className="mt-1 max-w-sm text-xs font-mono text-zinc-500">
              Ask direct queries about competitors, pricing modifications,
              feature launches, or market movements.
            </p>
            <div className="mt-6 grid grid-cols-1 gap-2 sm:grid-cols-2">
              {suggestedQuestions.map((q) => (
                <button
                  key={q}
                  onClick={() => setInput(q)}
                  className="rounded border border-zinc-800 bg-zinc-950 px-3.5 py-2 text-left text-xs font-mono text-zinc-300 transition-colors hover:border-zinc-700 hover:text-white"
                >
                  &gt; {q}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="space-y-4">
            {messages.map((msg, i) => (
              <div
                key={i}
                className={cn(
                  "flex gap-3",
                  msg.role === "user" ? "justify-end" : "justify-start"
                )}
              >
                {msg.role === "assistant" && (
                  <div className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded border border-zinc-700 bg-zinc-900">
                    <Bot className="h-4 w-4 text-white" />
                  </div>
                )}
                <div
                  className={cn(
                    "max-w-[75%] rounded-lg px-4 py-3 text-xs leading-relaxed",
                    msg.role === "user"
                      ? "border border-zinc-700 bg-zinc-900 text-white font-medium"
                      : "border border-zinc-800 bg-zinc-950 text-zinc-200"
                  )}
                >
                  <p className="whitespace-pre-wrap">{msg.content}</p>
                  {msg.model_used && (
                    <p className="mt-2 text-[10px] font-mono text-zinc-500 border-t border-zinc-800/80 pt-1.5">
                      Model: {msg.model_used}
                    </p>
                  )}
                </div>
                {msg.role === "user" && (
                  <div className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded border border-zinc-700 bg-zinc-900">
                    <User className="h-4 w-4 text-white" />
                  </div>
                )}
              </div>
            ))}
            {loading && (
              <div className="flex gap-3">
                <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded border border-zinc-700 bg-zinc-900">
                  <Bot className="h-4 w-4 text-white" />
                </div>
                <div className="rounded-lg border border-zinc-800 bg-zinc-950 px-4 py-3 text-xs text-zinc-400 font-mono">
                  ANALYZING COMPETITOR INTEL...
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Input */}
      <form onSubmit={handleSend} className="mt-3 flex gap-2">
        <input
          type="text"
          placeholder="Type your query..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={loading}
          className="flex-1 rounded-lg border border-zinc-800 bg-zinc-950 px-4 py-2.5 text-xs font-mono text-white placeholder-zinc-500 outline-none focus:border-zinc-600 disabled:opacity-50"
        />
        <button
          type="submit"
          disabled={!input.trim() || loading}
          className="flex items-center justify-center rounded-lg border border-zinc-700 bg-zinc-100 px-4 py-2.5 text-xs font-bold text-black hover:bg-white disabled:opacity-50 transition-colors"
        >
          <Send className="h-3.5 w-3.5" />
        </button>
      </form>
    </div>
  );
}
