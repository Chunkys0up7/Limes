"use client";

import { STAMP_LABELS, STAMP_COLORS } from "@/lib/agui-events";

interface StampBadgeProps {
  stage: string;
  status: string;
  detail?: Record<string, unknown>;
}

export function StampBadge({ stage, status, detail }: StampBadgeProps) {
  const label = STAMP_LABELS[stage] || stage.toUpperCase();
  const colors = STAMP_COLORS[status] || STAMP_COLORS.done;

  const detailText = detail
    ? Object.entries(detail)
        .filter(([, v]) => v !== undefined && v !== null)
        .map(([k, v]) => {
          if (Array.isArray(v)) return `${k}: ${v.length}`;
          return `${k}: ${v}`;
        })
        .join(" · ")
    : "";

  return (
    <div className="flex items-center gap-2 text-xs">
      <span
        className={`px-2 py-0.5 rounded-full font-mono whitespace-nowrap ${colors.bg} ${colors.text}`}
      >
        {label}
      </span>
      {detailText && (
        <span className="text-gray-400 truncate">{detailText}</span>
      )}
    </div>
  );
}
