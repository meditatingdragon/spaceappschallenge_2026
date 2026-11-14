export type TelemetryStatus = "NOMINAL" | "ADVISORY" | "ELEVATED" | "CRITICAL";

export type EVAClearance = "READY" | "CAUTION" | "NOT_READY";

export interface TelemetryBadgeProps {
  status: TelemetryStatus | EVAClearance;
  label?: string;
  pulse?: boolean;
}
