export interface DialogueTurn {
  id: string;
  role: "USER" | "ASSISTANT";
  text: string;
  timestamp: string;
}

export interface AssistantAction {
  action: "NAVIGATE" | "LOG_METRIC" | "TRIGGER_CHECK" | "COACHING_MODE" | "RECORD_VITAL";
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
