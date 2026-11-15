export type CrewMemberRole =
  | "COMMANDER"
  | "PILOT"
  | "FLIGHT_ENGINEER"
  | "MISSION_SPECIALIST"
  | "PAYLOAD_SPECIALIST";

export type MissionPhase =
  | "LEO_STATION"
  | "LUNAR_ORBIT"
  | "LUNAR_SURFACE"
  | "MARS_TRANSIT"
  | "MARS_SURFACE";

export type MissionStatus = "PLANNED" | "ACTIVE" | "COMPLETED";

export interface Baselines {
  resting_heart_rate: number;
  blood_pressure_systolic: number;
  blood_pressure_diastolic: number;
  target_sleep_hours: number;
}

export interface CrewMember {
  id: string;
  crew_id: string | null;
  name: string;
  callsign: string;
  role: CrewMemberRole;
  baselines: Baselines;
  created_at: string;
}

export interface CrewMemberCreate {
  crew_id?: string | null;
  name: string;
  callsign: string;
  role: CrewMemberRole;
  baselines: Baselines;
}

export interface Crew {
  id: string;
  mission_id: string | null;
  name: string;
  callsign: string;
  mission_type: string;
  created_at: string;
  members?: CrewMember[];
}

export interface CrewCreate {
  mission_id?: string | null;
  name: string;
  callsign: string;
  mission_type: string;
}

export interface Mission {
  id: string;
  name: string;
  phase: MissionPhase;
  duration_days: number;
  duration_hours?: number;
  comm_delay_sec: number;
  status: MissionStatus;
  launch_time?: string | null;
  end_time?: string | null;
  simulated_met_seconds?: number | null;
  computed_met_seconds?: number;
  created_at: string;
  crews?: Crew[];
}

export interface MissionCreate {
  name: string;
  phase: MissionPhase;
  duration_days: number;
  duration_hours?: number;
  comm_delay_sec: number;
  status?: MissionStatus;
  launch_time?: string | null;
  end_time?: string | null;
  simulated_met_seconds?: number | null;
}

export interface MissionPatch {
  name?: string;
  phase?: MissionPhase;
  duration_days?: number;
  duration_hours?: number;
  comm_delay_sec?: number;
  status?: MissionStatus;
  launch_time?: string | null;
  end_time?: string | null;
  simulated_met_seconds?: number | null;
}
