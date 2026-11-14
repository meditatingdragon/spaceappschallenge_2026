export type MissionTaskPriority = "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";

export type ScheduleEventType =
  | "EVA"
  | "DOCKING"
  | "ORBITAL_MANEUVER"
  | "HABITATION_MAINTENANCE"
  | "RESEARCH_EXPERIMENT"
  | "CREW_REST_CYCLE";

export type ScheduleEventRiskLevel = "ROUTINE" | "ELEVATED" | "HAZARDOUS";

export interface SpaceEnvironmentForm {
  surface_location_lat?: number | null;
  surface_location_lon?: number | null;
  surface_location_name: string;
  surface_temperature_kelvin: number;
  temperature_gradient_k_per_hr: number;
  micrometeoroid_flux: number;
  dust_particulate_index: number;
  cosmic_radiation_gcr_msv_day: number;
  gravity_profile_g: number;
}

export interface SpaceEnvironmentResponse extends SpaceEnvironmentForm {
  id: string;
  profile_id: string;
  created_at: string;
}

export interface MissionTaskForm {
  task_id: string;
  title: string;
  description?: string;
  priority: MissionTaskPriority;
  estimated_duration_hours: number;
  assigned_roles: string[];
  phase: string;
  order_index: number;
}

export interface MissionTaskResponse extends MissionTaskForm {
  id: string;
  mission_id: string;
  is_completed?: boolean;
  created_at?: string;
}

export interface ScheduleEventForm {
  event_id: string;
  title: string;
  description?: string;
  event_type: ScheduleEventType;
  severity_risk_level: ScheduleEventRiskLevel;
  scheduled_met_hours: number;
  estimated_duration_hours: number;
  requires_pre_objective_screening: boolean;
  pre_screening_lead_time_hours: number;
}

export interface ScheduleEventResponse extends ScheduleEventForm {
  id: string;
  mission_id: string;
  created_at?: string;
}

export interface ECLSSProfileForm {
  eclss_description: string;
  mission_locations: string[];
  cabin_nominal_pressure_kpa: number;
  o2_percentage: number;
  co2_partial_pressure_mmhg: number;
  cabin_temperature_celsius: number;
  relative_humidity_percentage: number;
}

export interface MissionCreationPayload {
  name: string;
  phase: string;
  duration_hours: number;
  comm_delay_sec: number;
  space_environment?: SpaceEnvironmentForm;
  tasks: MissionTaskForm[];
  schedule_events: ScheduleEventForm[];
  eclss?: ECLSSProfileForm;
}

export interface MissionProfileResponse {
  id: string;
  mission_id: string;
  eclss_description: string;
  mission_locations: string[];
  cabin_nominal_pressure_kpa: number;
  o2_percentage: number;
  co2_partial_pressure_mmhg: number;
  cabin_temperature_celsius: number;
  relative_humidity_percentage: number;
  duration_hours: number;
  duration_days: number;
  space_environment?: SpaceEnvironmentResponse | null;
  tasks_count?: number;
  schedule_events_count?: number;
  created_at: string;
  updated_at: string;
}

export interface MissionDetail {
  id: string;
  name: string;
  phase: string;
  duration_days: number;
  duration_hours?: number;
  comm_delay_sec: number;
  status: string;
  created_at?: string;
  crews?: any[];
}
