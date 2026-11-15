export interface DialogueTurn {
  id: string;
  role: "USER" | "ASSISTANT";
  text: string;
  timestamp: string;
}

export type AssistantActionType =
  | "NAVIGATE"
  | "LOG_METRIC"
  | "TRIGGER_CHECK"
  | "COACHING_MODE"
  | "RECORD_VITAL"
  | "BATCH_RECORD_VITALS"
  | "SUBMIT_ASSESSMENT"
  | "BATCH_RECORD_EVA_VITALS"
  | "SUBMIT_EVA_ASSESSMENT"
  | "BATCH_RECORD_FATIGUE_VITALS"
  | "SUBMIT_FATIGUE_ASSESSMENT";

export interface BatchRecordVitalsData {
  heart_rate?: number | null;
  systolic_bp?: number | null;
  diastolic_bp?: number | null;
  body_temperature?: number | null;
  blood_glucose?: number | null;
  sleep_hours?: number | null;
  mood_score?: number | null;
  symptoms?: string[] | null;
  notes?: string | null;
}

export interface BatchRecordEVAVitalsPayload {
  heart_rate?: number;
  systolic_bp?: number;
  diastolic_bp?: number;
  sleep_last_24h?: number;
  sleep_last_48h?: number;
  recent_radiation_msv?: number;
  ear_fullness_sinus_block?: boolean;
  joint_musculoskeletal_pain?: boolean;
  joint_location?: string;
  range_of_motion_percent?: number;
  circumference_delta_cm?: number;
  pocus_effusion_detected?: boolean;
  spo2_percentage?: number;
  respiratory_rate_bpm?: number;
  perfusion_index?: number;
  auto_submit?: boolean;
  summary?: string;
  verbal_confirmation?: string;
}

export interface BatchRecordFatigueVitalsPayload {
  sleep_hours_logged?: number;
  sleep_quality_rating?: number;
  subjective_fatigue?: number;
  reaction_time_ms?: number;
  auto_submit?: boolean;
  summary?: string;
  verbal_confirmation?: string;
}

export interface AssistantAction {
  action: AssistantActionType;
  target?: string;
  vital_type?: string;
  step_number?: number;
  total_steps?: number;
  step_title?: string;
  timed_seconds?: number | null;
  data?: Record<string, any>;
  payload?: Record<string, any>;
}

export interface AssistantChatResponse {
  reply: string;
  status_summary?: string;
  tool_actions: AssistantAction[];
  created_at: string;
}

export interface ProactivePrompt {
  crew_member_id: string;
  mission_id: string;
  prompt_type: "OVERDUE_DAILY" | "UPCOMING_EVA" | "FATIGUE_CHECK" | "ALERT_FOLLOW_UP";
  message: string;
  target_route: string;
  priority: "NORMAL" | "HIGH" | "CRITICAL";
}
