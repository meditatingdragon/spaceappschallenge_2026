<script setup lang="ts">
import { computed } from "vue";
import { RotateCcw, AlertTriangle, ArrowRight } from "lucide-vue-next";
import { useScenarioStore } from "~/stores/scenarioStore";

const scenarioStore = useScenarioStore();
const activeScenario = computed(() => scenarioStore.activeScenario);
const isSimulationActive = computed(() => scenarioStore.isSimulationActive);
</script>

<template>
  <div
    v-if="isSimulationActive"
    class="w-full border-b border-amber-500/40 bg-amber-950/40 px-4 py-2.5 backdrop-blur-md shadow-sm transition-all"
  >
    <div class="mx-auto flex max-w-7xl items-center justify-between gap-4 flex-wrap">
      <!-- Left: Simulation Status & Scenario Details -->
      <div class="flex items-center gap-3 flex-wrap">
        <span class="inline-flex items-center gap-1.5 rounded-full bg-amber-500/20 px-2.5 py-0.5 text-xs font-semibold text-amber-300 border border-amber-500/30">
          <span class="h-1.5 w-1.5 rounded-full bg-amber-400 animate-pulse" />
          SIMULATION ACTIVE
        </span>

        <div class="text-sm font-medium text-slate-200">
          <span class="font-mono text-cyan-400">{{ activeScenario?.scenario_id || scenarioStore.activeScenarioId }}:</span>
          {{ activeScenario?.scenario_name || 'Active Operational Scenario' }}
          <span v-if="activeScenario?.primary_astronaut" class="text-slate-400 text-xs">
            ({{ activeScenario.primary_astronaut }})
          </span>
        </div>
      </div>

      <!-- Right: Action Buttons -->
      <div class="flex items-center gap-3">
        <button
          type="button"
          class="text-xs text-cyan-400 hover:text-cyan-300 underline font-mono flex items-center gap-1"
          @click="scenarioStore.openModal()"
        >
          <span>Change Scenario</span>
          <ArrowRight class="w-3 h-3" />
        </button>

        <button
          type="button"
          class="inline-flex items-center gap-1.5 rounded bg-slate-800 px-2.5 py-1 text-xs font-medium font-mono text-slate-300 hover:bg-slate-700 hover:text-white transition-colors"
          title="Reset to nominal baseline"
          @click="scenarioStore.resetSimulation()"
        >
          <RotateCcw class="w-3 h-3" />
          <span>Exit Simulation</span>
        </button>
      </div>
    </div>
  </div>
</template>
