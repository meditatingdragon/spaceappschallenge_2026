export type TelemetryStatus = "NOMINAL" | "ADVISORY" | "ELEVATED" | "CRITICAL";

export type EVAClearance = "READY" | "CAUTION" | "NOT_READY";

export type SyncStatus = "ONLINE" | "CACHED_SYNC" | "CACHED_OFFLINE";

export interface TelemetryBadgeProps {
  status: TelemetryStatus | EVAClearance | SyncStatus | string;
  label?: string;
  pulse?: boolean;
}

