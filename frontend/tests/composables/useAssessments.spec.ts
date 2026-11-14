import { describe, it, expect, vi, beforeEach } from "vitest";

describe("useAssessments", () => {
  beforeEach(() => {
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
});
