<script setup lang="ts">
import { FlaskConical } from "lucide-vue-next";
import { useScenarioStore } from "~/stores/scenarioStore";

const props = withDefaults(
  defineProps<{
    variant?: "header" | "sidebar";
  }>(),
  {
    variant: "header"
  }
);

const scenarioStore = useScenarioStore();
</script>

<template>
  <button
    type="button"
    class="inline-flex items-center gap-2 rounded-lg font-mono text-xs font-semibold transition-all shadow-sm focus:outline-none focus:ring-2 focus:ring-cyan-500/50"
    :class="[
      variant === 'sidebar'
        ? 'w-full px-3 py-2 justify-start'
        : 'px-3 py-1.5',
      scenarioStore.isSimulationActive
        ? 'bg-amber-950/60 border border-amber-500/50 text-amber-300 hover:bg-amber-900/60 shadow-amber-500/20'
        : 'bg-space-surfaceLight hover:bg-cyan-950/30 border border-cyan-500/30 text-cyan-300 hover:border-cyan-400'
    ]"
    title="Open Simulation Scenario Lab"
    @click="scenarioStore.openModal()"
  >
    <span
      v-if="scenarioStore.isSimulationActive"
      class="relative flex h-2 w-2 shrink-0"
    >
      <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-amber-400 opacity-75" />
      <span class="relative inline-flex rounded-full h-2 w-2 bg-amber-500 animate-pulse" />
    </span>
    <FlaskConical
      v-else
      class="w-3.5 h-3.5 text-cyan-400 shrink-0"
    />

    <span>
      {{ scenarioStore.isSimulationActive ? 'SIM ACTIVE' : 'Simulations' }}
    </span>

    <span
      v-if="scenarioStore.isSimulationActive && scenarioStore.activeScenarioId"
      class="hidden lg:inline text-[10px] text-amber-400/80 uppercase truncate max-w-[120px]"
    >
      ({{ scenarioStore.activeScenarioId }})
    </span>
  </button>
</template>
