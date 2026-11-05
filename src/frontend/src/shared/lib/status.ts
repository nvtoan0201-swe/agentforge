/**
 * One tone per status, defined once (frontend-architecture.md §7).
 * Covers every state in state-machines.md. Change colours here, never per screen.
 */
export type StatusTone = "neutral" | "info" | "progress" | "warning" | "success" | "danger";

export const STATUS_TONE = {
  DRAFT: "neutral",
  CANCELLED: "neutral",
  WITHDRAWN: "neutral",
  PAUSED: "neutral",
  REFUNDED: "neutral",
  PUBLISHED: "info",
  SUBMITTED: "info",
  PROCESSING: "info",
  IN_PROGRESS: "progress",
  ASSIGNED: "progress",
  HELD: "progress",
  PENDING: "warning",
  REVISION_REQUESTED: "warning",
  CHANGES_REQUESTED: "warning",
  APPROVED: "success",
  ACCEPTED: "success",
  RELEASED: "success",
  READY: "success",
  ACTIVE: "success",
  DISPUTED: "danger",
  REJECTED: "danger",
  FAILED: "danger",
  BLOCKED: "danger",
} as const satisfies Record<string, StatusTone>;

export type Status = keyof typeof STATUS_TONE;

/** "REVISION_REQUESTED" -> "Revision requested" */
export function statusLabel(status: string): string {
  const text = status.toLowerCase().replace(/_/g, " ");
  return text.charAt(0).toUpperCase() + text.slice(1);
}
