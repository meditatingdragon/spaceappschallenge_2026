import type { TelemetryStatus, EVAClearance, SyncStatus } from "./telemetry";

export interface AstronautTelemetrySummary {
  crew_member_id: string;
  name: string;
  callsign: string;
  role: string;
  crew_name: string;
  health_status: TelemetryStatus;
  eva_status: EVAClearance;
  fatigue_score: number;
  latest_hr: number;
  latest_systolic_bp: number;
  latest_diastolic_bp: number;
  daily_assessment_completed: boolean;
  sync_status?: SyncStatus;
  latest_sleep_hours?: number | null;
}

export interface VitalDataPoint {
  date: string;
  mission_day: number;
  heart_rate: number;
  systolic_bp: number;
  diastolic_bp: number;
  sleep_hours: number;
  fatigue_score: number;
}

export interface HealthAlertItem {
  id: string;
  mission_id: string;
  crew_member_id: string;
  crew_member_name?: string;
  severity: "ADVISORY" | "ELEVATED" | "CRITICAL";
  category: string;
  message: string;
  recommended_action: string;
  acknowledged: boolean;
  created_at: string;
}

export interface NotificationItem {
  id: string;
  title: string;
  body: string;
  channel: "UI" | "VOICE";
  is_read: boolean;
  created_at: string;
}
