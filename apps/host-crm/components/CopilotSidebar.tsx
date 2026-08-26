"use client";

import { useCallback, useRef, useState } from "react";
import { StampBadge } from "./StampBadge";
import { ApprovalCard } from "./ApprovalCard";
import { BriefingOutput } from "./BriefingOutput";
import type { AguiEvent, LimesStampEvent } from "@/lib/agui-events";

const RUNTIME_URL = process.env.NEXT_PUBLIC_RUNTIME_URL || "http://localhost:8000";

interface Message {
  role: "user" | "assistant";
  content: string;
  briefingData?: Record<string, unknown>;
}

export function CopilotSidebar() {
  const [message, setMessage] = useState("");
  const [stamps, setStamps] = useState<LimesStampEvent[]>([]);
  const [messages, setMessages] = useState<Message[]>([]);
  const [connected, setConnected] = useState(false);
  const [loading, setLoading] = useState(false);
  const [approval, setApproval] = useState<{
    action: string;
    identifierCount: number;
    policyRule: string;
  } | null>(null);
  const scrollRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = useCallback(() => {
    setTimeout(() => {
      scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
    }, 50);
  }, []);

  const sendMessage = useCallback(
    async (text: string) => {
      setMessages((prev) => [...prev, { role: "user", content: text }]);
      setStamps([]);
      setLoading(true);
      setConnected(true);
      scrollToBottom();

      try {
        const clientId =
          typeof window !== "undefined"
            ? window.location.pathname.split("/clients/")[1]
            : undefined;

        const res = await fetch(`${RUNTIME_URL}/api/copilot`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "x-limes-user": "rm.helvetia",
            "x-limes-pack": "private_bank",
          },
          body: JSON.stringify({
            message: text,
            client_id: clientId,
          }),
        });

        if (!res.ok || !res.body) {
          setMessages((prev) => [
            ...prev,
            { role: "assistant", content: "Connection error." },
          ]);
          setConnected(false);
          setLoading(false);
          return;
        }

        const reader = res.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";
        let assistantContent = "";
        let briefingData: Record<string, unknown> | undefined;

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split("\n");
          buffer = lines.pop() || "";

          for (const line of lines) {
            if (!line.startsWith("data: ")) continue;
            const raw = line.slice(6).trim();
            if (!raw || raw === "[DONE]") continue;

            try {
              const event: AguiEvent = JSON.parse(raw);

              if (event.type === "CUSTOM" && event.name === "limes.stamp") {
                const stamp = event.value as LimesStampEvent;
                setStamps((prev) => [...prev, stamp]);
                scrollToBottom();
              }

              if (event.type === "TEXT_MESSAGE_CONTENT" && event.content) {
                assistantContent += event.content;
              }

              if (event.type === "STATE_SNAPSHOT" && event.snapshot) {
                const snap = event.snapshot;
                if (snap.stamps) setStamps(snap.stamps);

                const policy = snap.policy;
                if (policy?.duties?.includes("approval_required")) {
                  setApproval({
                    action: "Frontier API escalation",
                    identifierCount: stamps.filter(
                      (s) => s.stage === "leak_guard" && s.status === "redacted"
                    ).length || 1,
                    policyRule: "De-identified data + frontier → requires approval",
                  });
                }
              }

              if (event.type === "TOOL_CALL_END" && event.toolCallName === "portfolio_summary") {
                try {
                  const parsed = JSON.parse(assistantContent);
                  if (parsed.total_value) {
                    briefingData = parsed;
                    assistantContent = "";
                  }
                } catch {
                  // not JSON, keep as text
                }
              }

              if (event.type === "RUN_FINISHED") {
                if (briefingData) {
                  setMessages((prev) => [
                    ...prev,
                    { role: "assistant", content: "", briefingData },
                  ]);
                } else if (assistantContent) {
                  setMessages((prev) => [
                    ...prev,
                    { role: "assistant", content: assistantContent },
                  ]);
                }
                scrollToBottom();
              }
            } catch {
              // skip malformed events
            }
          }
        }
      } catch {
        setMessages((prev) => [
          ...prev,
          { role: "assistant", content: "Failed to connect to Limes runtime." },
        ]);
      } finally {
        setLoading(false);
        setConnected(false);
      }
    },
    [scrollToBottom, stamps]
  );

  return (
    <div className="w-96 border-l border-gray-200 bg-white flex flex-col h-full">
      {/* Header */}
      <div className="border-b border-gray-200 px-4 py-3 flex items-center justify-between">
        <h2 className="font-heading text-sm font-semibold text-limes-teal">
          Limes Copilot
        </h2>
        <span
          className={`text-xs px-2 py-0.5 rounded-full ${
            connected
              ? "bg-green-100 text-green-800"
              : "bg-gray-100 text-gray-500"
          }`}
        >
          {connected ? "Connected" : "Disconnected"}
        </span>
      </div>

      {/* Content */}
      <div ref={scrollRef} className="flex-1 overflow-y-auto p-4 space-y-3">
        {/* Stamp Timeline */}
        {stamps.length > 0 && (
          <div className="space-y-1.5 pb-3 border-b border-gray-100">
            <p className="text-[10px] text-gray-400 uppercase font-semibold tracking-wider">
              Passport Stamps
            </p>
            {stamps.map((stamp, i) => (
              <StampBadge
                key={i}
                stage={stamp.stage}
                status={stamp.status}
                detail={stamp.detail}
              />
            ))}
          </div>
        )}

        {/* Approval Card */}
        {approval && (
          <ApprovalCard
            action={approval.action}
            identifierCount={approval.identifierCount}
            policyRule={approval.policyRule}
            onApprove={() => setApproval(null)}
            onDeny={() => setApproval(null)}
          />
        )}

        {/* Messages */}
        {messages.map((msg, i) => (
          <div key={i} className={msg.role === "user" ? "text-right" : ""}>
            {msg.role === "user" ? (
              <div className="inline-block rounded-lg bg-limes-teal/10 px-3 py-2 text-sm text-left max-w-[90%]">
                {msg.content}
              </div>
            ) : msg.briefingData ? (
              <BriefingOutput data={msg.briefingData as any} />
            ) : (
              <div className="rounded-lg bg-gray-50 px-3 py-2 text-sm whitespace-pre-wrap">
                {msg.content}
              </div>
            )}
          </div>
        ))}

        {/* Loading */}
        {loading && (
          <div className="flex items-center gap-2 text-xs text-gray-400">
            <span className="animate-pulse">●</span> Processing...
          </div>
        )}

        {messages.length === 0 && stamps.length === 0 && (
          <p className="text-sm text-gray-400">
            Send a message to see passport stamps appear here.
          </p>
        )}
      </div>

      {/* Input */}
      <div className="border-t border-gray-200 p-4">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            const text = message.trim();
            if (!text || loading) return;
            setMessage("");
            sendMessage(text);
          }}
          className="flex gap-2"
        >
          <input
            type="text"
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            placeholder="Ask about this client..."
            disabled={loading}
            className="flex-1 rounded-lg border border-gray-200 px-3 py-2 text-sm focus:border-limes-teal focus:outline-none disabled:opacity-50"
          />
          <button
            type="submit"
            disabled={loading}
            className="rounded-lg bg-limes-teal px-4 py-2 text-sm text-white hover:bg-limes-teal/90 disabled:opacity-50"
          >
            Send
          </button>
        </form>
      </div>
    </div>
  );
}
