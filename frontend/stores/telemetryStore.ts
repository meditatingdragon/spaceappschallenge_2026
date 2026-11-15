import { defineStore } from "pinia";
import type {
  ActigraphyPacket,
  SleepEpochSummary,
  SyncStatus,
  SimulateTelemetryRequest,
  SimulationResultResponse,
  ActigraphyBatchIngestRequest,
  IngestResultResponse
} from "~/types/telemetryStream";

export const useTelemetryStore = defineStore("telemetryStore", () => {
  const telemetryByMember = ref<Record<string, ActigraphyPacket[]>>({});
  const sleepSummaryByMember = ref<Record<string, SleepEpochSummary>>({});
  const syncStatusByMember = ref<Record<string, SyncStatus>>({});
  const isSimulating = ref(false);
  const isLoading = ref(false);
  const error = ref<string | null>(null);

  const getMemberTelemetry = (crewMemberId: string): ActigraphyPacket[] => {
    return telemetryByMember.value[crewMemberId] || [];
  };

  const getMemberSleepSummary = (crewMemberId: string): SleepEpochSummary | undefined => {
    return sleepSummaryByMember.value[crewMemberId];
  };

  const getMemberSyncStatus = (crewMemberId: string): SyncStatus => {
    return syncStatusByMember.value[crewMemberId] || "ONLINE";
  };

  async function fetchActigraphy(
    crewMemberId: string,
    startMet?: number,
    endMet?: number,
    limit = 50
  ): Promise<ActigraphyPacket[]> {
    isLoading.value = true;
    error.value = null;
    try {
      const query = new URLSearchParams();
      if (startMet !== undefined) query.set("start_met", String(startMet));
      if (endMet !== undefined) query.set("end_met", String(endMet));
      query.set("limit", String(limit));

      const { fetchApi } = useApiClient();
      const queryString = query.toString();
      const endpoint = `/api/telemetry/actigraphy/${crewMemberId}${queryString ? `?${queryString}` : ""}`;
      const res = await fetchApi<ActigraphyPacket[]>(endpoint);
      const packets = res || [];

      telemetryByMember.value[crewMemberId] = packets;
      if (packets.length > 0) {
        syncStatusByMember.value[crewMemberId] = packets[packets.length - 1].sync_status;
      }
      return packets;
    } catch (e: any) {
      error.value = e.message || "Failed to fetch actigraphy telemetry";
      return [];
    } finally {
      isLoading.value = false;
    }
  }

  async function fetchSleepSummary(
    crewMemberId: string,
    limit = 1
  ): Promise<SleepEpochSummary | null> {
    isLoading.value = true;
    error.value = null;
    try {
      const { fetchApi } = useApiClient();
      const endpoint = `/api/telemetry/sleep-summary/${crewMemberId}?limit=${limit}`;
      const res = await fetchApi<SleepEpochSummary[]>(endpoint);
      if (res && res.length > 0) {
        sleepSummaryByMember.value[crewMemberId] = res[0];
        return res[0];
      }
      return null;
    } catch (e: any) {
      error.value = e.message || "Failed to fetch sleep epoch summary";
      return null;
    } finally {
      isLoading.value = false;
    }
  }

  async function simulateStream(payload: SimulateTelemetryRequest): Promise<SimulationResultResponse> {
    isSimulating.value = true;
    error.value = null;
    try {
      const { fetchApi } = useApiClient();
      const res = await fetchApi<SimulationResultResponse>("/api/telemetry/simulate-stream", {
        method: "POST",
        body: payload
      });

      // Refresh cached actigraphy and sleep summary
      await Promise.allSettled([
        fetchActigraphy(payload.crew_member_id),
        fetchSleepSummary(payload.crew_member_id)
      ]);

      return res;
    } catch (e: any) {
      error.value = e.message || "Failed to simulate telemetry stream";
      throw e;
    } finally {
      isSimulating.value = false;
    }
  }

  async function ingestPackets(payload: ActigraphyBatchIngestRequest): Promise<IngestResultResponse> {
    isLoading.value = true;
    error.value = null;
    try {
      const { fetchApi } = useApiClient();
      const res = await fetchApi<IngestResultResponse>("/api/telemetry/actigraphy", {
        method: "POST",
        body: payload
      });
      await Promise.allSettled([
        fetchActigraphy(payload.crew_member_id),
        fetchSleepSummary(payload.crew_member_id)
      ]);
      return res;
    } catch (e: any) {
      error.value = e.message || "Failed to ingest actigraphy packets";
      throw e;
    } finally {
      isLoading.value = false;
    }
  }

  return {
    telemetryByMember,
    sleepSummaryByMember,
    syncStatusByMember,
    isSimulating,
    isLoading,
    error,
    getMemberTelemetry,
    getMemberSleepSummary,
    getMemberSyncStatus,
    fetchActigraphy,
    fetchSleepSummary,
    simulateStream,
    ingestPackets
  };
});
