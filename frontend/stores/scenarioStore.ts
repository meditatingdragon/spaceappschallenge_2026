import { defineStore } from "pinia";
import type {
  ScenarioSummary,
  ScenarioApplyOptions,
  ScenarioApplyResult,
  ScenarioResetResult
} from "~/types/scenario";
import { useRosterStore } from "~/stores/rosterStore";
import { useDashboardStore } from "~/stores/dashboardStore";
import { useVoiceAssistant } from "~/composables/useVoiceAssistant";

export const useScenarioStore = defineStore("scenarioStore", {
  state: () => ({
    scenarios: [] as ScenarioSummary[],
    activeScenarioId: null as string | null,
    activeScenarioResult: null as ScenarioApplyResult | null,
    isModalOpen: false,
    isLoading: false,
    error: null as string | null
  }),

  getters: {
    activeScenario(state): ScenarioSummary | undefined {
      return state.scenarios.find((s) => s.scenario_id === state.activeScenarioId);
    },
    isSimulationActive(state): boolean {
      return state.activeScenarioId !== null;
    }
  },

  actions: {
    async fetchScenarios() {
      this.isLoading = true;
      this.error = null;
      try {
        const { fetchApi } = useApiClient();
        const data = await fetchApi<ScenarioSummary[]>("/api/scenarios");
        this.scenarios = data || [];
        return this.scenarios;
      } catch (err: any) {
        this.error = err.message || "Failed to load simulation scenarios";
        throw err;
      } finally {
        this.isLoading = false;
      }
    },

    async applyScenario(scenarioId: string, options?: ScenarioApplyOptions) {
      this.isLoading = true;
      this.error = null;
      try {
        const { fetchApi } = useApiClient();
        const result = await fetchApi<ScenarioApplyResult>(`/api/scenarios/${scenarioId}/apply`, {
          method: "POST",
          body: options || {}
        });

        this.activeScenarioId = scenarioId;
        this.activeScenarioResult = result;

        // Synchronize mission and dashboard state
        const rosterStore = useRosterStore();
        const dashboardStore = useDashboardStore();

        await rosterStore.fetchMissions();
        if (result.mission_id) {
          const matchedMission = rosterStore.missions.find((m) => m.id === result.mission_id);
          if (matchedMission) {
            rosterStore.activeMission = matchedMission;
          }
          dashboardStore.setSelectedMission(result.mission_id);
          await dashboardStore.fetchTelemetrySummaries(result.mission_id);
        }

        // Synchronize active astronaut context for Voice AI Assistant
        if (result.crew_member_ids && result.crew_member_ids.length > 0) {
          const activeCrewMemberId = useState<string>("voiceAssistantCrewMemberId");
          activeCrewMemberId.value = result.crew_member_ids[0];
        }

        // Voice AI integration with spoken warnings and tool actions
        try {
          const voiceAssistant = useVoiceAssistant();
          if (result.transcript) {
            voiceAssistant.injectSimulatedTurn(result.transcript, result.tool_actions);
          } else {
            const scenario = this.scenarios.find((s) => s.scenario_id === scenarioId);
            if (scenario) {
              const warningText = `Simulation active: ${scenario.scenario_name}. Target hazard: ${scenario.target_hazard.replace(/_/g, " ")}. Severity status is ${scenario.severity}.`;
              voiceAssistant.injectSimulatedTurn(warningText, { navigate: "/dashboard" });
            }
          }
        } catch {
          // Voice Assistant injection is non-blocking
        }

        this.isModalOpen = false;
        return result;
      } catch (err: any) {
        this.error = err.message || `Failed to activate scenario ${scenarioId}`;
        throw err;
      } finally {
        this.isLoading = false;
      }
    },

    async resetSimulation() {
      this.isLoading = true;
      this.error = null;
      try {
        const { fetchApi } = useApiClient();
        const result = await fetchApi<ScenarioResetResult>("/api/scenarios/reset", {
          method: "POST"
        });
        this.activeScenarioId = null;
        this.activeScenarioResult = null;

        const rosterStore = useRosterStore();
        const dashboardStore = useDashboardStore();

        await rosterStore.fetchMissions();
        if (rosterStore.missions.length > 0) {
          const primaryMissionId = rosterStore.missions[0].id;
          rosterStore.activeMission = rosterStore.missions[0];
          dashboardStore.setSelectedMission(primaryMissionId);
          await dashboardStore.fetchTelemetrySummaries(primaryMissionId);
        } else if (dashboardStore.selectedMissionId) {
          await dashboardStore.fetchTelemetrySummaries();
        }

        return result;
      } catch (err: any) {
        this.error = err.message || "Failed to reset simulation";
        throw err;
      } finally {
        this.isLoading = false;
      }
    },

    async resetScenarios() {
      return this.resetSimulation();
    },

    openModal() {
      this.isModalOpen = true;
    },

    closeModal() {
      this.isModalOpen = false;
    }
  }
});
