"use client";

import { useState } from "react";

interface StampEntry {
  stage: string;
  label: string;
  timestamp: string;
}

export function CopilotSidebar() {
  const [message, setMessage] = useState("");
  const [stamps] = useState<StampEntry[]>([]);
  const [connected] = useState(false);

  return (
    <div className="w-80 border-l border-gray-200 bg-white flex flex-col h-full">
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

      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        {stamps.length === 0 && (
          <p className="text-sm text-gray-400">
            Send a message to see passport stamps appear here.
          </p>
        )}
        {stamps.map((stamp, i) => (
          <div
            key={i}
            className="flex items-center gap-2 text-xs"
          >
            <span className="px-2 py-0.5 rounded-full bg-limes-teal/10 text-limes-teal font-mono">
              {stamp.label}
            </span>
            <span className="text-gray-400">{stamp.stage}</span>
          </div>
        ))}
      </div>

      <div className="border-t border-gray-200 p-4">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (!message.trim()) return;
            setMessage("");
          }}
          className="flex gap-2"
        >
          <input
            type="text"
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            placeholder="Ask about this client..."
            className="flex-1 rounded-lg border border-gray-200 px-3 py-2 text-sm focus:border-limes-teal focus:outline-none"
          />
          <button
            type="submit"
            className="rounded-lg bg-limes-teal px-4 py-2 text-sm text-white hover:bg-limes-teal/90"
          >
            Send
          </button>
        </form>
      </div>
    </div>
  );
}
