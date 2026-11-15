export type EstimatedState = "AWAKE" | "RESTING" | "NREM_SLEEP" | "REM_SLEEP";
export type SyncStatus = "ONLINE" | "CACHED_SYNC" | "CACHED_OFFLINE";

export interface ActigraphyPacket {
  id?: string;
  crew_member_id?: string;
  mission_id?: string;
  timestamp_met: number;
  recorded_at: string;
  sampling_interval_min: number;
  activity_count: number;
  estimated_state: EstimatedState;
  heart_rate_bpm?: number | null;
  heart_rate_variability_ms?: number | null;
  skin_temperature_celsius?: number | null;
  micro_arousal_detected: boolean;
  sync_status: SyncStatus;
}

export interface SleepEpochSummary {
  id: string;
  crew_member_id: string;
  mission_id: string;
  sleep_window_start_met: number;
  sleep_window_end_met: number;
  total_sleep_hours: number;
  nrem_hours: number;
  rem_hours: number;
  efficiency_percentage: number;
  latency_to_sleep_min: number;
  total_micro_arousals: number;
  circadian_phase_shift_hours: number;
  created_at: string;
}

export interface ActigraphyBatchIngestRequest {
  crew_member_id: string;
  mission_id: string;
  packets: ActigraphyPacket[];
}

export interface IngestResultResponse {
  ingested_count: number;
  sleep_epochs_generated: number;
  alerts_triggered: number;
  notifications_created: number;
}

export interface SimulateTelemetryRequest {
  crew_member_id: string;
  mission_id: string;
  duration_hours: number;
  scenario_profile: "NOMINAL_CIRCADIAN" | "ACUTE_SLEEP_DEBT" | "PRE_EVA_RESTLESS" | "CO2_INDUCED_AROUSAL";
}

export interface SimulationResultResponse {
  crew_member_id: string;
  mission_id: string;
  scenario_profile: string;
  packets_generated: number;
  sleep_epochs_generated: number;
  alerts_triggered: number;
}
