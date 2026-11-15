import { describe, it, expect, vi, beforeEach } from "vitest";
import { setActivePinia, createPinia } from "pinia";

describe("useAssessments", () => {
  beforeEach(() => {
    setActivePinia(createPinia());
    vi.restoreAllMocks();
  });

  it("submits EVA assessment and updates latestResult", async () => {
    const mockResult = {
      id: "eval-001",
      crew_member_id: "cm-001",
      mission_id: "m-001",
      assessment_type: "EVA" as const,
      score: 95,
      status: "READY" as const,
      limiting_factors: [],
      hrp_risk_tags: ["EVA_READINESS", "BAROTRAUMA_CLEARED"],
      submitted_at: new Date().toISOString()
    };

    (globalThis as any).useApiClient = () => ({
      fetchApi: vi.fn().mockResolvedValue(mockResult),
      baseURL: "http://localhost:8000"
    });

    const { useAssessments } = await import("~/composables/useAssessments");
    const { submitEVA, latestResult } = useAssessments();

    const res = await submitEVA({
      crew_member_id: "cm-001",
      mission_id: "m-001",
      systolic_bp: 120,
      diastolic_bp: 80,
      heart_rate: 65,
      sleep_last_24h: 8,
      sleep_last_48h: 16,
      recent_radiation_msv: 0.1,
      joint_musculoskeletal_pain: false,
      ear_fullness_sinus_block: false
    });

    expect(res.status).toBe("READY");
    expect(latestResult.value?.status).toBe("READY");
  });

  it("submits Fatigue assessment using submitFatigue", async () => {
    const mockResult = {
      id: "eval-002",
      crew_member_id: "cm-001",
      mission_id: "m-001",
      assessment_type: "FATIGUE" as const,
      score: 82,
      status: "NOMINAL" as const,
      limiting_factors: [],
      hrp_risk_tags: ["CIRCADIAN_ALIGNED"],
      submitted_at: new Date().toISOString()
    };

    (globalThis as any).useApiClient = () => ({
      fetchApi: vi.fn().mockResolvedValue(mockResult),
      baseURL: "http://localhost:8000"
    });

    const { useAssessments } = await import("~/composables/useAssessments");
    const { submitFatigue, latestResult } = useAssessments();

    const res = await submitFatigue({
      crew_member_id: "cm-001",
      mission_id: "m-001",
      sleep_hours_logged: 7.5,
      sleep_quality_rating: 8,
      subjective_fatigue: 3,
      reaction_time_ms: 230
    });

    expect(res.score).toBe(82);
    expect(latestResult.value?.assessment_type).toBe("FATIGUE");
  });

  it("fetches telemetry preset from API endpoint", async () => {
    const mockPresetResponse = {
      crew_member_id: "cm-001",
      crew_member_name: "Commander Shepard",
      preset_vitals: {
        heart_rate: 62,
        systolic_bp: 118,
        diastolic_bp: 76,
        body_temperature: 36.6,
        blood_glucose: 90,
        sleep_hours: 8.5,
        mood_score: 9
      },
      source: "ACTIVE_TELEMETRY"
    };

    (globalThis as any).useApiClient = () => ({
      fetchApi: vi.fn().mockResolvedValue(mockPresetResponse),
      baseURL: "http://localhost:8000"
    });

    const { useAssessments } = await import("~/composables/useAssessments");
    const { fetchTelemetryPreset } = useAssessments();

    const preset = await fetchTelemetryPreset("cm-001");
    expect(preset).toEqual(mockPresetResponse.preset_vitals);
  });

  it("gracefully falls back to local roster baselines when API call fails", async () => {
    (globalThis as any).useApiClient = () => ({
      fetchApi: vi.fn().mockRejectedValue(new Error("Network Error")),
      baseURL: "http://localhost:8000"
    });

    const { useRosterStore } = await import("~/stores/rosterStore");
    const rosterStore = useRosterStore();
    rosterStore.members = [
      {
        id: "cm-002",
        name: "Dr. Ryan Stone",
        callsign: "Stone",
        role: "Mission Specialist",
        crew_id: "c-001",
        baselines: {
          resting_heart_rate: 58,
          blood_pressure_systolic: 110,
          blood_pressure_diastolic: 72,
          target_sleep_hours: 7.5
        }
      } as any
    ];

    const { useAssessments } = await import("~/composables/useAssessments");
    const { fetchTelemetryPreset } = useAssessments();

    const preset = await fetchTelemetryPreset("cm-002");
    expect(preset).not.toBeNull();
    expect(preset?.heart_rate).toBe(58);
    expect(preset?.systolic_bp).toBe(110);
    expect(preset?.diastolic_bp).toBe(72);
    expect(preset?.sleep_hours).toBe(7.5);
  });

  it("returns null if crewMemberId is empty", async () => {
    const { useAssessments } = await import("~/composables/useAssessments");
    const { fetchTelemetryPreset } = useAssessments();

    const preset = await fetchTelemetryPreset("");
    expect(preset).toBeNull();
  });
});
