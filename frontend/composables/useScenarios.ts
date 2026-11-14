import { computed } from "vue";
import { useScenarioStore } from "~/stores/scenarioStore";
import type { ScenarioApplyOptions } from "~/types/scenario";

export const useScenarios = () => {
  const store = useScenarioStore();

  const scenarios = computed(() => store.scenarios);
  const activeScenario = computed(() => store.activeScenario);
  const isSimulationActive = computed(() => store.isSimulationActive);
  const isLoading = computed(() => store.isLoading);
  const error = computed(() => store.error);
  const isModalOpen = computed(() => store.isModalOpen);

  const fetchScenarios = () => store.fetchScenarios();
  const applyScenario = (id: string, opts?: ScenarioApplyOptions) =>
    store.applyScenario(id, opts);
  const resetSimulation = () => store.resetSimulation();
  const resetScenarios = () => store.resetScenarios();
  const openModal = () => store.openModal();
  const closeModal = () => store.closeModal();

  return {
    scenarios,
    activeScenario,
    isSimulationActive,
    isLoading,
    error,
    isModalOpen,
    fetchScenarios,
    applyScenario,
    resetSimulation,
    resetScenarios,
    openModal,
    closeModal
  };
};
