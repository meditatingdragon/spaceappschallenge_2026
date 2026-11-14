import type { EVAClearance, TelemetryStatus } from "./telemetry";

export interface DailyHealthForm {
  crew_member_id: string;
  mission_id: string;
  systolic_bp: number;
  diastolic_bp: number;
  heart_rate: number;
  blood_glucose: number;
  body_temperature: number;
  sleep_hours: number;
  mood_score: number;
  symptoms: string[];
}

export interface EVACheckForm {
  crew_member_id: string;
  mission_id: string;
  systolic_bp: number;
  diastolic_bp: number;
  heart_rate: number;
  sleep_last_24h: number;
  sleep_last_48h: number;
  recent_radiation_msv: number;
  joint_musculoskeletal_pain: boolean;
  ear_fullness_sinus_block: boolean;
}

export interface FatigueCheckForm {
  crew_member_id: string;
  mission_id: string;
  sleep_hours_logged: number;
  sleep_quality_rating: number;
  subjective_fatigue: number;
  reaction_time_ms: number | null;
}

export type AssessmentStatus = EVAClearance | TelemetryStatus;

export interface AssessmentResult {
  id: string;
  crew_member_id: string;
  mission_id: string;
  assessment_type: "DAILY" | "EVA" | "FATIGUE";
  score: number;
  status: AssessmentStatus;
  limiting_factors: string[];
  hrp_risk_tags: string[];
  submitted_at: string;
}
