"use client";

interface ApprovalCardProps {
  action: string;
  identifierCount: number;
  policyRule: string;
  onApprove: () => void;
  onDeny: () => void;
}

export function ApprovalCard({
  action,
  identifierCount,
  policyRule,
  onApprove,
  onDeny,
}: ApprovalCardProps) {
  return (
    <div className="rounded-lg border-2 border-amber-300 bg-amber-50 p-4 space-y-3">
      <div className="flex items-center gap-2">
        <span className="text-amber-600 text-lg">⚠</span>
        <h4 className="font-heading text-sm font-semibold text-amber-900">
          Approval Required
        </h4>
      </div>
      <div className="space-y-1 text-xs text-amber-800">
        <p>
          <span className="font-semibold">Action:</span> {action}
        </p>
        <p>
          <span className="font-semibold">Identifiers redacted:</span>{" "}
          {identifierCount}
        </p>
        <p>
          <span className="font-semibold">Policy rule:</span> {policyRule}
        </p>
      </div>
      <div className="flex gap-2">
        <button
          onClick={onApprove}
          className="flex-1 rounded-lg bg-limes-green px-3 py-1.5 text-xs font-semibold text-white hover:bg-limes-green/90"
        >
          Approve
        </button>
        <button
          onClick={onDeny}
          className="flex-1 rounded-lg bg-limes-maroon px-3 py-1.5 text-xs font-semibold text-white hover:bg-limes-maroon/90"
        >
          Deny
        </button>
      </div>
    </div>
  );
}
