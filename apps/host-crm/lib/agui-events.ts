export interface LimesStampEvent {
  type: "limes.stamp";
  stage: "classify" | "policy" | "leakguard" | "route" | "tool" | "output_scan" | "finish";
  label: string;
  detail: Record<string, unknown>;
}

export interface LimesEgressEvent {
  type: "limes.egress";
  allowed: boolean;
  endpoint: string;
  reason?: string;
}

export interface LimesBlockedEvent {
  type: "limes.blocked";
  reason_code: string;
  policy_rule: string;
  trace_id: string;
  suggestion?: string;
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
