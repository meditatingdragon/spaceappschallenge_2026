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
  | "SUBMIT_ASSESSMENT";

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
