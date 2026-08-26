export interface LimesStampEvent {
  type: "limes.stamp";
  stage: string;
  status: string;
  detail: Record<string, unknown>;
}

export interface LimesEgressEvent {
  type: "limes.egress";
  allowed: boolean;
  endpoint: string;
  duties?: string[];
  reasons?: string[];
}

export interface LimesBlockedEvent {
  type: "limes.blocked";
  reasons: string[];
}

export interface LimesApprovalEvent {
  type: "limes.approval";
  card_id: string;
  action: string;
  identifier_count: number;
  policy_rule: string;
}

export type LimesCustomEvent =
  | LimesStampEvent
  | LimesEgressEvent
  | LimesBlockedEvent
  | LimesApprovalEvent;

export interface AguiEvent {
  type: string;
  runId?: string;
  threadId?: string;
  messageId?: string;
  content?: string;
  name?: string;
  value?: LimesCustomEvent;
  snapshot?: {
    stamps?: LimesStampEvent[];
    policy?: { allow: boolean; duties: string[]; deny_reasons: string[] };
    audit_record_id?: string;
  };
  toolCallId?: string;
  toolCallName?: string;
  auditRecordId?: string;
}

export const STAMP_LABELS: Record<string, string> = {
  classify: "CLASSIFY",
  leak_guard: "LEAK GUARD",
  route: "ROUTE",
  plan: "PLAN",
  policy: "POLICY",
  tool: "TOOL",
  approval: "APPROVAL",
  output_scan: "OUTPUT SCAN",
  finish: "FINISH",
  blocked: "BLOCKED",
  read: "READ",
};

export const STAMP_COLORS: Record<string, { bg: string; text: string }> = {
  done: { bg: "bg-limes-teal/10", text: "text-limes-teal" },
  allow: { bg: "bg-limes-green/10", text: "text-limes-green" },
  deny: { bg: "bg-limes-maroon/10", text: "text-limes-maroon" },
  blocked: { bg: "bg-limes-maroon/10", text: "text-limes-maroon" },
  redacted: { bg: "bg-amber-100", text: "text-amber-800" },
  clean: { bg: "bg-limes-green/10", text: "text-limes-green" },
  approved: { bg: "bg-limes-green/10", text: "text-limes-green" },
  denied: { bg: "bg-limes-maroon/10", text: "text-limes-maroon" },
};
