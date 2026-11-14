export interface ScenarioSummary {
  scenario_id: string;
  scenario_name: string;
  description: string;
  mission_phase: string;
  target_hazard: string;
  clinical_category: string;
  severity: "NOMINAL" | "ADVISORY" | "ELEVATED" | "CRITICAL";
  primary_astronaut: string;
  expected_score: number;
  expected_status: "READY" | "CAUTION" | "NOT_READY";
}

export interface ScenarioApplyOptions {
  reset_existing?: boolean;
  activate_mission?: boolean;
}

export interface ScenarioApplyResult {
  success: boolean;
  scenario_id: string;
  mission_id: string;
  crew_id: string;
  crew_member_ids: string[];
  assessment_ids: string[];
  alert_ids: string[];
  notification_ids: string[];
  assistant_turn_id?: string | null;
  message: string;
  transcript?: string;
  tool_actions?: Record<string, any>;
}

export interface ScenarioResetResult {
  success: boolean;
  cleared_scenarios_count: number;
  message: string;
}
