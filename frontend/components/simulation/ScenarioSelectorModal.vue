<script setup lang="ts">
import { ref, onMounted, onUnmounted } from "vue";
import {
  X,
  FlaskConical,
  RotateCcw,
  AlertCircle,
  Loader2
} from "lucide-vue-next";
import { useScenarioStore } from "~/stores/scenarioStore";
import ScenarioCard from "./ScenarioCard.vue";

const scenarioStore = useScenarioStore();
const router = useRouter();

const loadingScenarioId = ref<string | null>(null);
const isResetting = ref(false);

onMounted(async () => {
  if (scenarioStore.scenarios.length === 0) {
    try {
      await scenarioStore.fetchScenarios();
    } catch {
      // Handled via scenarioStore.error
    }
  }

  window.addEventListener("keydown", handleKeydown);
});

onUnmounted(() => {
  if (typeof window !== "undefined") {
    window.removeEventListener("keydown", handleKeydown);
  }
});

const handleKeydown = (event: KeyboardEvent) => {
  if (event.key === "Escape" && scenarioStore.isModalOpen) {
    scenarioStore.closeModal();
  }
};

const handleSelectScenario = async (scenarioId: string) => {
  loadingScenarioId.value = scenarioId;
  try {
    await scenarioStore.applyScenario(scenarioId);
    // Safe route navigation to dashboard upon scenario injection
    try {
      router.push("/dashboard");
    } catch {
      // ignore
    }
  } catch (err) {
    console.error("Failed to inject scenario:", err);
  } finally {
    loadingScenarioId.value = null;
  }
};

const handleResetBaseline = async () => {
  isResetting.value = true;
  try {
    await scenarioStore.resetSimulation();
  } catch (err) {
    console.error("Failed to reset simulation:", err);
  } finally {
    isResetting.value = false;
  }
};
</script>

<template>
  <div
    v-if="scenarioStore.isModalOpen"
    class="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6 bg-black/80 backdrop-blur-md overflow-y-auto"
    role="dialog"
    aria-modal="true"
    aria-labelledby="simulation-modal-title"
    @click.self="scenarioStore.closeModal()"
  >
    <div
      class="w-full max-w-5xl rounded-2xl bg-space-surface border border-space-border shadow-2xl flex flex-col max-h-[90vh] overflow-hidden my-auto"
      @click.stop
    >
      <!-- Modal Header -->
      <div class="px-6 py-5 border-b border-space-border flex items-start justify-between gap-4 bg-space-surfaceLight/40">
        <div class="flex items-start gap-3">
          <div class="w-10 h-10 rounded-xl bg-cyan-950/80 border border-cyan-500/40 flex items-center justify-center text-cyan-400 shrink-0 shadow-lg shadow-cyan-950">
            <FlaskConical class="w-5 h-5" />
          </div>
          <div>
            <div class="flex items-center gap-2">
              <h2 id="simulation-modal-title" class="text-lg font-bold text-white tracking-tight">
                Spaceflight Simulation Lab
              </h2>
              <span class="text-[10px] font-mono uppercase px-2 py-0.5 rounded bg-cyan-950/60 text-cyan-300 border border-cyan-800">
                NASA Operational Scenarios
              </span>
            </div>
            <p class="text-xs text-gray-400 mt-0.5">
              Select an operational scenario blueprint to inject clinical telemetry, trigger voice AI alerts, and stress-test medical readiness.
            </p>
          </div>
        </div>

        <div class="flex items-center gap-2">
          <!-- Reset to Nominal Baseline Button -->
          <button
            type="button"
            class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-space-surface border border-space-border hover:bg-space-surfaceLight text-xs font-mono font-medium text-gray-300 hover:text-white transition-all disabled:opacity-50"
            :disabled="isResetting || scenarioStore.isLoading"
            title="Clear active simulation data and restore baseline telemetry"
            @click="handleResetBaseline"
          >
            <RotateCcw class="w-3.5 h-3.5" :class="{ 'animate-spin': isResetting }" />
            <span>{{ isResetting ? 'Resetting...' : 'Reset to Baseline' }}</span>
          </button>

          <!-- Close Button -->
          <button
            type="button"
            class="p-1.5 rounded-lg text-gray-400 hover:text-white hover:bg-space-surfaceLight transition-colors"
            aria-label="Close dialog"
            @click="scenarioStore.closeModal()"
          >
            <X class="w-5 h-5" />
          </button>
        </div>
      </div>

      <!-- Modal Body -->
      <div class="p-6 overflow-y-auto space-y-6">
        <!-- Error Alert if any -->
        <div
          v-if="scenarioStore.error"
          class="p-4 rounded-xl bg-red-950/40 border border-red-500/40 text-red-300 text-xs flex items-center justify-between gap-3"
        >
          <div class="flex items-center gap-2">
            <AlertCircle class="w-4 h-4 shrink-0 text-red-400" />
            <span>{{ scenarioStore.error }}</span>
          </div>
          <button
            type="button"
            class="underline hover:text-white shrink-0"
            @click="scenarioStore.fetchScenarios()"
          >
            Retry
          </button>
        </div>

        <!-- Loading State Skeleton -->
        <div
          v-if="scenarioStore.isLoading && scenarioStore.scenarios.length === 0"
          class="grid grid-cols-1 md:grid-cols-2 gap-4 py-8"
        >
          <div
            v-for="i in 4"
            :key="i"
            class="h-64 rounded-xl bg-space-surfaceLight/30 border border-space-border/50 animate-pulse p-5 space-y-4"
          >
            <div class="flex justify-between">
              <div class="h-4 w-28 bg-space-surfaceLight rounded" />
              <div class="h-4 w-16 bg-space-surfaceLight rounded" />
            </div>
            <div class="h-6 w-3/4 bg-space-surfaceLight rounded" />
            <div class="h-16 w-full bg-space-surfaceLight/60 rounded" />
            <div class="h-8 w-full bg-space-surfaceLight rounded mt-4" />
          </div>
        </div>

        <!-- Scenario Grid -->
        <div
          v-else-if="scenarioStore.scenarios.length > 0"
          class="grid grid-cols-1 md:grid-cols-2 gap-4"
        >
          <ScenarioCard
            v-for="scenario in scenarioStore.scenarios"
            :key="scenario.scenario_id"
            :scenario="scenario"
            :is-active="scenario.scenario_id === scenarioStore.activeScenarioId"
            :is-loading="loadingScenarioId === scenario.scenario_id"
            @select="handleSelectScenario"
          />
        </div>

        <!-- Empty state fallback -->
        <div
          v-else
          class="text-center py-12 bg-space-surfaceLight/20 rounded-xl border border-dashed border-space-border"
        >
          <FlaskConical class="w-10 h-10 text-gray-500 mx-auto mb-2" />
          <p class="text-sm font-semibold text-gray-300">No Simulation Scenarios Found</p>
          <p class="text-xs text-gray-500 mt-1 mb-4">The backend scenario catalog returned no blueprints.</p>
          <button
            type="button"
            class="px-3 py-1.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-mono font-medium shadow"
            @click="scenarioStore.fetchScenarios()"
          >
            Reload Catalog
          </button>
        </div>
      </div>

      <!-- Modal Footer -->
      <div class="px-6 py-3 border-t border-space-border bg-space-surfaceLight/30 flex items-center justify-between text-xs text-gray-400 font-mono">
        <div class="flex items-center gap-2">
          <span>Active Simulation:</span>
          <span
            v-if="scenarioStore.isSimulationActive"
            class="text-amber-400 font-semibold"
          >
            {{ scenarioStore.activeScenarioId }}
          </span>
          <span v-else class="text-emerald-400 font-semibold">
            Nominal Baseline
          </span>
        </div>

        <button
          type="button"
          class="text-gray-400 hover:text-white"
          @click="scenarioStore.closeModal()"
        >
          Close [Esc]
        </button>
      </div>
    </div>
  </div>
</template>
