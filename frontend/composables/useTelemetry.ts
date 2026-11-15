import { storeToRefs } from "pinia";
import { useTelemetryStore } from "~/stores/telemetryStore";
import type {
  ActigraphyPacket,
  SleepEpochSummary,
  SyncStatus,
  SimulateTelemetryRequest,
  SimulationResultResponse,
  ActigraphyBatchIngestRequest,
  IngestResultResponse
} from "~/types/telemetryStream";

export const useTelemetry = () => {
  const store = useTelemetryStore();
  const {
    telemetryByMember,
    sleepSummaryByMember,
    syncStatusByMember,
    isSimulating,
    isLoading,
    error
  } = storeToRefs(store);

  const fetchActigraphy = async (
    crewMemberId: string,
    startMet?: number,
    endMet?: number,
    limit?: number
  ): Promise<ActigraphyPacket[]> => {
    return store.fetchActigraphy(crewMemberId, startMet, endMet, limit);
  };

  const fetchSleepSummary = async (
    crewMemberId: string,
    limit?: number
  ): Promise<SleepEpochSummary | null> => {
    return store.fetchSleepSummary(crewMemberId, limit);
  };

  const simulateStream = async (
    payload: SimulateTelemetryRequest
  ): Promise<SimulationResultResponse> => {
    return store.simulateStream(payload);
  };

  const ingestPackets = async (
    payload: ActigraphyBatchIngestRequest
  ): Promise<IngestResultResponse> => {
    return store.ingestPackets(payload);
  };

  const getMemberTelemetry = (crewMemberId: string) => {
    return computed(() => store.getMemberTelemetry(crewMemberId));
  };

  const getMemberSleepSummary = (crewMemberId: string) => {
    return computed(() => store.getMemberSleepSummary(crewMemberId));
  };

  const getMemberSyncStatus = (crewMemberId: string) => {
    return computed(() => store.getMemberSyncStatus(crewMemberId));
  };

  return {
    store,
    telemetryByMember,
    sleepSummaryByMember,
    syncStatusByMember,
    isSimulating,
    isLoading,
    error,
    fetchActigraphy,
    fetchSleepSummary,
    simulateStream,
    ingestPackets,
    getMemberTelemetry,
    getMemberSleepSummary,
    getMemberSyncStatus
  };
};
