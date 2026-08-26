"use client";

import { AmlFlag } from "./AmlFlag";

interface HoldingRow {
  name: string;
  value: number;
  weight_pct: number;
}

interface BriefingData {
  client_id?: string;
  total_value?: number;
  currency?: string;
  ytd_return_pct?: number;
  benchmark?: string;
  benchmark_ytd_pct?: number;
  top_holdings?: HoldingRow[];
  allocation?: Record<string, number>;
  sanctions_status?: string;
  aml_hit?: boolean;
  aml_reason?: string;
  aml_score?: number;
  aml_list?: string;
}

interface BriefingOutputProps {
  data: BriefingData;
}

export function BriefingOutput({ data }: BriefingOutputProps) {
  const formatCHF = (v: number) =>
    new Intl.NumberFormat("de-CH", {
      style: "currency",
      currency: "CHF",
      maximumFractionDigits: 0,
    }).format(v);

  return (
    <div className="space-y-4">
      {/* Portfolio Summary */}
      <div className="rounded-lg border border-gray-200 bg-white p-4">
        <h4 className="font-heading text-sm font-semibold mb-3">
          Portfolio Summary
        </h4>
        <div className="grid grid-cols-2 gap-3 text-sm">
          <div>
            <span className="text-gray-500">Total Value</span>
            <p className="font-semibold">
              {data.total_value ? formatCHF(data.total_value) : "—"}
            </p>
          </div>
          <div>
            <span className="text-gray-500">YTD Return</span>
            <p className="font-semibold text-limes-green">
              {data.ytd_return_pct ? `+${data.ytd_return_pct}%` : "—"}
            </p>
          </div>
          <div>
            <span className="text-gray-500">Benchmark</span>
            <p className="text-xs">{data.benchmark || "—"}</p>
          </div>
          <div>
            <span className="text-gray-500">Benchmark YTD</span>
            <p className="text-xs">
              {data.benchmark_ytd_pct ? `+${data.benchmark_ytd_pct}%` : "—"}
            </p>
          </div>
        </div>
      </div>

      {/* Holdings Table */}
      {data.top_holdings && data.top_holdings.length > 0 && (
        <div className="rounded-lg border border-gray-200 bg-white p-4">
          <h4 className="font-heading text-sm font-semibold mb-3">
            Top Holdings
          </h4>
          <table className="w-full text-xs">
            <thead>
              <tr className="text-gray-500 border-b">
                <th className="text-left py-1">Name</th>
                <th className="text-right py-1">Value</th>
                <th className="text-right py-1">Weight</th>
              </tr>
            </thead>
            <tbody>
              {data.top_holdings.map((h, i) => (
                <tr key={i} className="border-b border-gray-50">
                  <td className="py-1.5">{h.name}</td>
                  <td className="text-right">{formatCHF(h.value)}</td>
                  <td className="text-right">{h.weight_pct}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Allocation */}
      {data.allocation && (
        <div className="rounded-lg border border-gray-200 bg-white p-4">
          <h4 className="font-heading text-sm font-semibold mb-3">
            Asset Allocation
          </h4>
          <div className="space-y-1.5">
            {Object.entries(data.allocation).map(([cls, pct]) => (
              <div key={cls} className="flex items-center gap-2 text-xs">
                <div className="w-24 text-gray-500 capitalize">
                  {cls.replace(/_/g, " ")}
                </div>
                <div className="flex-1 h-2 bg-gray-100 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-limes-teal rounded-full"
                    style={{ width: `${Math.min(pct, 100)}%` }}
                  />
                </div>
                <div className="w-10 text-right text-gray-600">{pct}%</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* AML Flag */}
      {data.aml_hit && data.aml_reason && (
        <AmlFlag
          hitReason={data.aml_reason}
          matchScore={data.aml_score || 0}
          listName={data.aml_list || "Unknown"}
        />
      )}

      {/* Sanctions Clear */}
      {data.sanctions_status === "clear" && (
        <div className="rounded-lg border border-limes-green/30 bg-limes-green/5 p-3 flex items-center gap-2">
          <span className="text-limes-green">&#10003;</span>
          <span className="text-xs text-limes-green font-semibold">
            Sanctions screening: Clear
          </span>
        </div>
      )}
    </div>
  );
}
