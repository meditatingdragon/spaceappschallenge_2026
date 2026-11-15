import { describe, it, expect, vi, beforeEach } from "vitest";
import { setActivePinia, createPinia } from "pinia";
import { useTelemetryStore } from "~/stores/telemetryStore";
import type {
  ActigraphyPacket,
  SleepEpochSummary,
  SimulateTelemetryRequest,
  SimulationResultResponse,
  ActigraphyBatchIngestRequest,
  IngestResultResponse
} from "~/types/telemetryStream";

describe("telemetryStore", () => {
  const mockPackets: ActigraphyPacket[] = [
    {
      id: "pkt-001",
      crew_member_id: "cm-001",
      mission_id: "m-001",
      timestamp_met: 10.0,
      recorded_at: "2026-11-14T20:00:00Z",
      sampling_interval_min: 1,
      activity_count: 15,
      estimated_state: "NREM_SLEEP",
      heart_rate_bpm: 55,
      heart_rate_variability_ms: 70,
      skin_temperature_celsius: 35.8,
      micro_arousal_detected: false,
      sync_status: "ONLINE"
    },
    {
      id: "pkt-002",
      crew_member_id: "cm-001",
      mission_id: "m-001",
      timestamp_met: 10.1,
      recorded_at: "2026-11-14T20:01:00Z",
      sampling_interval_min: 1,
      activity_count: 320,
      estimated_state: "AWAKE",
      heart_rate_bpm: 82,
      heart_rate_variability_ms: 45,
      skin_temperature_celsius: 36.4,
      micro_arousal_detected: true,
      sync_status: "ONLINE"
    }
  ];

  const mockSleepSummary: SleepEpochSummary = {
    id: "epoch-001",
    crew_member_id: "cm-001",
    mission_id: "m-001",
    sleep_window_start_met: 2.0,
    sleep_window_end_met: 10.0,
    total_sleep_hours: 7.5,
    nrem_hours: 5.2,
    rem_hours: 1.8,
    efficiency_percentage: 88.5,
    latency_to_sleep_min: 14,
    total_micro_arousals: 4,
    circadian_phase_shift_hours: 0.2,
    created_at: "2026-11-14T20:05:00Z"
  };

  beforeEach(() => {
    setActivePinia(createPinia());
    vi.restoreAllMocks();
  });

  it("fetches actigraphy packets and updates sync status from latest packet", async () => {
    const fetchApiMock = vi.fn().mockResolvedValue(mockPackets);
    (globalThis as any).useApiClient = () => ({
      fetchApi: fetchApiMock,
      baseURL: "http://localhost:8000"
    });

    const store = useTelemetryStore();
    expect(store.getMemberTelemetry("cm-001")).toEqual([]);

    const res = await store.fetchActigraphy("cm-001", 0, 24, 50);

    expect(fetchApiMock).toHaveBeenCalledWith("/api/telemetry/actigraphy/cm-001?start_met=0&end_met=24&limit=50");
    expect(res).toHaveLength(2);
    expect(store.telemetryByMember["cm-001"]).toHaveLength(2);
    expect(store.syncStatusByMember["cm-001"]).toBe("ONLINE");
    expect(store.getMemberSyncStatus("cm-001")).toBe("ONLINE");
  });

  it("fetches sleep summary and caches under crew member id", async () => {
    const fetchApiMock = vi.fn().mockResolvedValue([mockSleepSummary]);
    (globalThis as any).useApiClient = () => ({
      fetchApi: fetchApiMock,
      baseURL: "http://localhost:8000"
    });

    const store = useTelemetryStore();
    const res = await store.fetchSleepSummary("cm-001");

    expect(fetchApiMock).toHaveBeenCalledWith("/api/telemetry/sleep-summary/cm-001?limit=1");
    expect(res).toEqual(mockSleepSummary);
    expect(store.sleepSummaryByMember["cm-001"]).toEqual(mockSleepSummary);
    expect(store.getMemberSleepSummary("cm-001")).toEqual(mockSleepSummary);
  });

  it("simulates telemetry stream and refreshes actigraphy and sleep cache", async () => {
    const simResult: SimulationResultResponse = {
      crew_member_id: "cm-001",
      mission_id: "m-001",
      scenario_profile: "ACUTE_SLEEP_DEBT",
      packets_generated: 1440,
      sleep_epochs_generated: 1,
      alerts_triggered: 1
    };

    const fetchApiMock = vi.fn().mockImplementation((endpoint: string, options?: any) => {
      if (endpoint === "/api/telemetry/simulate-stream") {
        return Promise.resolve(simResult);
      }
      if (endpoint.includes("/api/telemetry/actigraphy/")) {
        return Promise.resolve(mockPackets);
      }
      if (endpoint.includes("/api/telemetry/sleep-summary/")) {
        return Promise.resolve([mockSleepSummary]);
      }
      return Promise.resolve([]);
    });

    (globalThis as any).useApiClient = () => ({
      fetchApi: fetchApiMock,
      baseURL: "http://localhost:8000"
    });

    const store = useTelemetryStore();
    const payload: SimulateTelemetryRequest = {
      crew_member_id: "cm-001",
      mission_id: "m-001",
      duration_hours: 24,
      scenario_profile: "ACUTE_SLEEP_DEBT"
    };

    const res = await store.simulateStream(payload);

    expect(fetchApiMock).toHaveBeenCalledWith("/api/telemetry/simulate-stream", {
      method: "POST",
      body: payload
    });
    expect(res).toEqual(simResult);
    expect(store.isSimulating).toBe(false);
    expect(store.telemetryByMember["cm-001"]).toHaveLength(2);
    expect(store.sleepSummaryByMember["cm-001"]).toEqual(mockSleepSummary);
  });

  it("ingests batch actigraphy packets and refreshes cache", async () => {
    const ingestRes: IngestResultResponse = {
      ingested_count: 2,
      sleep_epochs_generated: 1,
      alerts_triggered: 0,
      notifications_created: 0
    };

    const fetchApiMock = vi.fn().mockImplementation((endpoint: string, options?: any) => {
      if (endpoint === "/api/telemetry/actigraphy" && options?.method === "POST") {
        return Promise.resolve(ingestRes);
      }
      if (endpoint.includes("/api/telemetry/actigraphy/")) {
        return Promise.resolve(mockPackets);
      }
      if (endpoint.includes("/api/telemetry/sleep-summary/")) {
        return Promise.resolve([mockSleepSummary]);
      }
      return Promise.resolve([]);
    });

    (globalThis as any).useApiClient = () => ({
      fetchApi: fetchApiMock,
      baseURL: "http://localhost:8000"
    });

    const store = useTelemetryStore();
    const payload: ActigraphyBatchIngestRequest = {
      crew_member_id: "cm-001",
      mission_id: "m-001",
      packets: mockPackets
    };

    const res = await store.ingestPackets(payload);
    expect(res.ingested_count).toBe(2);
  });

  it("handles network failure gracefully", async () => {
    const fetchApiMock = vi.fn().mockRejectedValue(new Error("Telemetry Gateway Timeout"));
    (globalThis as any).useApiClient = () => ({
      fetchApi: fetchApiMock,
      baseURL: "http://localhost:8000"
    });

    const store = useTelemetryStore();
    const res = await store.fetchActigraphy("cm-001");

    expect(res).toEqual([]);
    expect(store.error).toBe("Telemetry Gateway Timeout");
  });
});
