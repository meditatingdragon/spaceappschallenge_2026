import { describe, it, expect, vi, beforeEach } from "vitest";
import { setActivePinia, createPinia } from "pinia";
import { useRosterStore } from "~/stores/rosterStore";

describe("rosterStore", () => {
  beforeEach(() => {
    setActivePinia(createPinia());
    vi.restoreAllMocks();
  });

  it("creates a mission and prepends it to missions list", async () => {
    const mockMission = {
      id: "m-001",
      name: "Artemis VII",
      phase: "LUNAR_SURFACE" as const,
      duration_days: 180,
      comm_delay_sec: 2,
      status: "ACTIVE" as const,
      created_at: new Date().toISOString()
    };

    (globalThis as any).useApiClient = () => ({
      fetchApi: vi.fn().mockResolvedValue(mockMission),
      baseURL: "http://localhost:8000"
    });

    const store = useRosterStore();
    const created = await store.createMission({
      name: "Artemis VII",
      phase: "LUNAR_SURFACE",
      duration_days: 180,
      comm_delay_sec: 2
    });

    expect(created.id).toBe("m-001");
    expect(store.missions).toHaveLength(1);
    expect(store.activeMission?.name).toBe("Artemis VII");
  });

  it("creates a crew associated with a mission_id", async () => {
    const mockCrew = {
      id: "c-001",
      mission_id: "m-001",
      name: "Vanguard Alpha",
      callsign: "VANGUARD-1",
      mission_type: "Surface Operations",
      created_at: new Date().toISOString()
    };

    (globalThis as any).useApiClient = () => ({
      fetchApi: vi.fn().mockResolvedValue(mockCrew),
      baseURL: "http://localhost:8000"
    });

    const store = useRosterStore();
    const created = await store.createCrew({
      name: "Vanguard Alpha",
      callsign: "VANGUARD-1",
      mission_type: "Surface Operations",
      mission_id: "m-001"
    });

    expect(created.mission_id).toBe("m-001");
    expect(store.crews[0].name).toBe("Vanguard Alpha");
  });

  it("creates a crew member with baselines assigned to a crew", async () => {
    const mockMember = {
      id: "cm-001",
      crew_id: "c-001",
      name: "Commander Sarah Vance",
      callsign: "VALKYRIE",
      role: "COMMANDER" as const,
      baselines: {
        resting_heart_rate: 62,
        blood_pressure_systolic: 118,
        blood_pressure_diastolic: 78,
        target_sleep_hours: 8
      },
      created_at: new Date().toISOString()
    };

    (globalThis as any).useApiClient = () => ({
      fetchApi: vi.fn().mockResolvedValue(mockMember),
      baseURL: "http://localhost:8000"
    });

    const store = useRosterStore();
    const created = await store.createCrewMember({
      name: "Commander Sarah Vance",
      callsign: "VALKYRIE",
      role: "COMMANDER",
      crew_id: "c-001",
      baselines: {
        resting_heart_rate: 62,
        blood_pressure_systolic: 118,
        blood_pressure_diastolic: 78,
        target_sleep_hours: 8
      }
    });

    expect(created.crew_id).toBe("c-001");
    expect(created.baselines.resting_heart_rate).toBe(62);
    expect(store.members[0].callsign).toBe("VALKYRIE");
  });
});
