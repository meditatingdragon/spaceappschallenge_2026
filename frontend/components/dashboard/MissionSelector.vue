<script setup lang="ts">
import { Rocket, ChevronDown } from "lucide-vue-next";
import { useRosterStore } from "~/stores/rosterStore";
import { useDashboardStore } from "~/stores/dashboardStore";

const rosterStore = useRosterStore();
const dashboardStore = useDashboardStore();

const onChange = async (event: Event) => {
  const target = event.target as HTMLSelectElement;
  const id = target.value;
  if (id) {
    const found = rosterStore.missions.find((m) => m.id === id);
    if (found) {
      rosterStore.activeMission = found;
      await dashboardStore.loadDashboardData(id);
    }
  }
};
</script>

<template>
  <div class="flex items-center gap-3 bg-space-surface border border-space-border px-3.5 py-2 rounded-xl">
    <div class="p-1.5 rounded-lg bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
      <Rocket class="w-4 h-4" />
    </div>
    <div class="flex-1">
      <div class="text-[10px] font-mono uppercase text-gray-400">Target Mission:</div>
      <select
        :value="rosterStore.activeMission?.id"
        class="bg-transparent text-sm font-semibold text-white focus:outline-none cursor-pointer"
        @change="onChange"
      >
        <option
          v-for="m in rosterStore.missions"
          :key="m.id"
          :value="m.id"
          class="bg-space-surface text-white"
        >
          {{ m.name }} ({{ m.phase }})
        </option>
      </select>
    </div>
  </div>
</template>
