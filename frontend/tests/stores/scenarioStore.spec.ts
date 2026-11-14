import { describe, it, expect, vi, beforeEach } from "vitest";
import { setActivePinia, createPinia } from "pinia";
import { useScenarioStore } from "~/stores/scenarioStore";
import { useRosterStore } from "~/stores/rosterStore";
import { useDashboardStore } from "~/stores/dashboardStore";
import type { ScenarioSummary, ScenarioApplyResult, ScenarioResetResult } from "~/types/scenario";

describe("scenarioStore", () => {
  const mockScenarios: ScenarioSummary[] = [
    {
      scenario_id: "SIM-EVA-FATIGUE-001",
      scenario_name: "Pre-EVA Acute Fatigue & Psychomotor Degradation",
      description: "Severe psychomotor vigilance degradation following 28-hour sleepless emergency repair.",
      mission_phase: "LUNAR_SURFACE",
      target_hazard: "SLEEP_ALTERATION",
      clinical_category: "FATIGUE",
      severity: "CRITICAL",
      primary_astronaut: "Cmdr. Maya 'Nova' Lin",
      expected_score: 35.5,
      expected_status: "NOT_READY"
    },
    {
      scenario_id: "SIM-EVA-INJURY-002",
      scenario_name: "In-EVA Musculoskeletal Strain & Biomechanical Load Failure",
      description: "Acute wrist/shoulder musculoskeletal sprain during lunar sample coring.",
      mission_phase: "LUNAR_SURFACE",
      target_hazard: "ALTERED_GRAVITY",
      clinical_category: "MUSCULOSKELETAL",
      severity: "ELEVATED",
      primary_astronaut: "Dr. Aris Thorne",
      expected_score: 48.0,
      expected_status: "CAUTION"
    }
  ];

  beforeEach(() => {
    setActivePinia(createPinia());
    vi.restoreAllMocks();
  });

  it("fetches scenarios and populates store", async () => {
    const fetchApiMock = vi.fn().mockResolvedValue(mockScenarios);
    (globalThis as any).useApiClient = () => ({
      fetchApi: fetchApiMock,
      baseURL: "http://localhost:8000"
    });

    const store = useScenarioStore();
    expect(store.scenarios).toHaveLength(0);

    const result = await store.fetchScenarios();
    expect(fetchApiMock).toHaveBeenCalledWith("/api/scenarios");
    expect(store.scenarios).toHaveLength(2);
    expect(result).toHaveLength(2);
    expect(store.scenarios[0].scenario_id).toBe("SIM-EVA-FATIGUE-001");
  });

  it("applies scenario, activates state, synchronizes mission/dashboard and astronaut context", async () => {
    const applyResult: ScenarioApplyResult = {
      success: true,
      scenario_id: "SIM-EVA-FATIGUE-001",
      mission_id: "m-artemis-003",
      crew_id: "c-vanguard-001",
      crew_member_ids: ["cm-maya-001", "cm-aris-002"],
      assessment_ids: ["a-001"],
      alert_ids: ["alt-001"],
      notification_ids: ["notif-001"],
      assistant_turn_id: "turn-001",
      message: "Scenario SIM-EVA-FATIGUE-001 applied successfully",
      transcript: "Commander Nova, your fatigue assessment score is 35.5, classified as NOT_READY."
    };

    const fetchApiMock = vi.fn().mockImplementation((endpoint: string) => {
      if (endpoint === "/api/scenarios/SIM-EVA-FATIGUE-001/apply") {
        return Promise.resolve(applyResult);
      }
      if (endpoint === "/api/missions") {
        return Promise.resolve([
          { id: "m-artemis-003", name: "Artemis III Polar Exploration", phase: "LUNAR_SURFACE" }
        ]);
      }
      if (endpoint.includes("roster-telemetry")) {
        return Promise.resolve([]);
      }
      return Promise.resolve([]);
    });

    (globalThis as any).useApiClient = () => ({
      fetchApi: fetchApiMock,
      baseURL: "http://localhost:8000"
    });

    const store = useScenarioStore();
    const dashboardStore = useDashboardStore();
    store.scenarios = mockScenarios;
    store.isModalOpen = true;

    const res = await store.applyScenario("SIM-EVA-FATIGUE-001");

    expect(res.success).toBe(true);
    expect(store.activeScenarioId).toBe("SIM-EVA-FATIGUE-001");
    expect(store.isSimulationActive).toBe(true);
    expect(store.activeScenario?.scenario_name).toBe("Pre-EVA Acute Fatigue & Psychomotor Degradation");
    expect(store.isModalOpen).toBe(false);

    // Verify dashboard selected mission sync
    expect(dashboardStore.selectedMissionId).toBe("m-artemis-003");

    // Verify shared astronaut context state sync
    const activeCrewMemberId = (globalThis as any).useState("voiceAssistantCrewMemberId");
    expect(activeCrewMemberId.value).toBe("cm-maya-001");
  });

  it("resets simulation, clears active state and restores baseline", async () => {
    const resetResult: ScenarioResetResult = {
      success: true,
      cleared_scenarios_count: 5,
      message: "Simulation reset successfully"
    };

    const fetchApiMock = vi.fn().mockImplementation((endpoint: string) => {
      if (endpoint === "/api/scenarios/reset") {
        return Promise.resolve(resetResult);
      }
      if (endpoint === "/api/missions") {
        return Promise.resolve([
          { id: "m-nominal-001", name: "Nominal Lunar Baseline", phase: "TRANSIT" }
        ]);
      }
      return Promise.resolve([]);
    });

    (globalThis as any).useApiClient = () => ({
      fetchApi: fetchApiMock,
      baseURL: "http://localhost:8000"
    });

    const store = useScenarioStore();
    store.activeScenarioId = "SIM-EVA-FATIGUE-001";
    store.activeScenarioResult = {
      success: true,
      scenario_id: "SIM-EVA-FATIGUE-001",
      mission_id: "m-artemis-003",
      crew_id: "c-001",
      crew_member_ids: [],
      assessment_ids: [],
      alert_ids: [],
      notification_ids: [],
      message: "active"
    };

    const res = await store.resetSimulation();

    expect(fetchApiMock).toHaveBeenCalledWith("/api/scenarios/reset", { method: "POST" });
    expect(res.success).toBe(true);
    expect(store.activeScenarioId).toBeNull();
    expect(store.activeScenarioResult).toBeNull();
    expect(store.isSimulationActive).toBe(false);
  });

  it("handles modal open and close actions", () => {
    const store = useScenarioStore();
    expect(store.isModalOpen).toBe(false);

    store.openModal();
    expect(store.isModalOpen).toBe(true);

    store.closeModal();
    expect(store.isModalOpen).toBe(false);
  });
});
