import type { EVAClearance, TelemetryStatus } from "./telemetry";

export interface SecondaryOcularVitals {
  iop_right_eye_mmhg: number;
  iop_left_eye_mmhg: number;
  near_acuity_logmar?: number;
  amsler_grid_scotoma?: boolean;
}

export interface SecondaryRespiratoryVitals {
  spo2_percentage: number;
  respiratory_rate_bpm: number;
  perfusion_index?: number;
}

export interface SecondaryOrthostaticVitals {
  supine_systolic_bp: number;
  supine_diastolic_bp: number;
  supine_heart_rate: number;
  standing_systolic_bp: number;
  standing_diastolic_bp: number;
  standing_heart_rate: number;
  delta_heart_rate?: number;
  delta_systolic_bp?: number;
}

export interface SecondaryJointVitals {
  joint_location: string;
  range_of_motion_percent: number;
  circumference_delta_cm?: number;
  pocus_effusion_detected?: boolean;
}

export interface MeasurementGuidanceStep {
  step_number: number;
  title: string;
  instruction: string;
  equipment_needed: string[];
  anatomical_focus: string;
  caution_note?: string;
  timed_seconds?: number;
  microgravity_technique: string;
}

export interface PresetVitals {
  heart_rate: number;
  systolic_bp: number;
  diastolic_bp: number;
  body_temperature: number;
  blood_glucose: number;
  sleep_hours: number;
  mood_score: number;
}

export interface TelemetryPresetResponse {
  crew_member_id: string;
  crew_member_name: string;
  preset_vitals: PresetVitals;
  source: string;
}

export interface VitalGuidanceResponse {
  vital_type: string;
  display_title: string;
  description: string;
  target_hazard: string;
  nominal_range_label: string;
  equipment_list: string[];
  total_estimated_minutes: number;
  steps: MeasurementGuidanceStep[];
}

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
  anatomical_regions_flagged?: string[];
  ocular_vitals?: SecondaryOcularVitals;
  respiratory_vitals?: SecondaryRespiratoryVitals;
  orthostatic_vitals?: SecondaryOrthostaticVitals;
  joint_vitals?: SecondaryJointVitals;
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
  joint_vitals?: SecondaryJointVitals;
  respiratory_vitals?: SecondaryRespiratoryVitals;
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
  recommendations?: string[];
  metrics?: Record<string, any>;
}
