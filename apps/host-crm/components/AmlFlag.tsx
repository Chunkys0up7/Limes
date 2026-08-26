"use client";

interface AmlFlagProps {
  hitReason: string;
  matchScore: number;
  listName: string;
}

export function AmlFlag({ hitReason, matchScore, listName }: AmlFlagProps) {
  return (
    <div className="rounded-lg border border-limes-maroon/30 bg-limes-maroon/5 p-3 space-y-1">
      <div className="flex items-center gap-2">
        <span className="text-limes-maroon text-sm">&#9873;</span>
        <span className="text-xs font-semibold text-limes-maroon uppercase">
          AML Flag
        </span>
      </div>
      <p className="text-xs text-limes-maroon/80">{hitReason}</p>
      <div className="flex gap-3 text-xs text-gray-500">
        <span>Score: {(matchScore * 100).toFixed(0)}%</span>
        <span>List: {listName}</span>
      </div>
    </div>
  );
}
