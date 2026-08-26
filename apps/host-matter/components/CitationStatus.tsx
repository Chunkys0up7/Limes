"use client";

interface Citation {
  reference: string;
  valid: boolean;
  confidence: number;
  topic?: string;
}

interface CitationStatusProps {
  citations: Citation[];
}

export function CitationStatus({ citations }: CitationStatusProps) {
  return (
    <div className="space-y-2">
      {citations.map((cit, i) => (
        <div
          key={i}
          className={`rounded-lg border p-3 flex items-start gap-3 ${
            cit.valid
              ? "border-limes-green/30 bg-limes-green/5"
              : "border-limes-maroon/30 bg-limes-maroon/5"
          }`}
        >
          <span className={`text-sm mt-0.5 ${cit.valid ? "text-limes-green" : "text-limes-maroon"}`}>
            {cit.valid ? "✓" : "✗"}
          </span>
          <div className="flex-1 min-w-0">
            <p className={`text-xs font-semibold ${cit.valid ? "text-limes-green" : "text-limes-maroon"}`}>
              {cit.reference}
            </p>
            {cit.topic && (
              <p className="text-[10px] text-gray-500 mt-0.5 truncate">
                {cit.topic}
              </p>
            )}
            <p className="text-[10px] text-gray-400 mt-0.5">
              Confidence: {(cit.confidence * 100).toFixed(0)}%
            </p>
          </div>
          <span
            className={`px-2 py-0.5 rounded-full text-[10px] font-mono whitespace-nowrap ${
              cit.valid
                ? "bg-limes-green/10 text-limes-green"
                : "bg-limes-maroon/10 text-limes-maroon"
            }`}
          >
            {cit.valid ? "VERIFIED" : "FABRICATED"}
          </span>
        </div>
      ))}
    </div>
  );
}
