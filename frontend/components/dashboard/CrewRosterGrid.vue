<script setup lang="ts">
import { Users } from "lucide-vue-next";
import type { AstronautTelemetrySummary } from "~/types/dashboard";
import AstronautStatusCard from "./AstronautStatusCard.vue";

const props = defineProps<{
  summaries: AstronautTelemetrySummary[];
}>();

const groupedByCrew = computed(() => {
  const groups: Record<string, AstronautTelemetrySummary[]> = {};
  for (const s of props.summaries) {
    const crewName = s.crew_name || "Assigned Crew";
    if (!groups[crewName]) groups[crewName] = [];
    groups[crewName].push(s);
  }
  return groups;
});
</script>

<template>
  <div class="space-y-6">
    <div
      v-for="(members, crewName) in groupedByCrew"
      :key="crewName"
      class="space-y-3"
    >
      <div class="flex items-center gap-2 pb-2 border-b border-space-border/60">
        <Users class="w-4 h-4 text-cyan-400" />
        <h3 class="text-sm font-bold text-white font-mono tracking-wide uppercase">
          Crew: {{ crewName }}
        </h3>
        <span class="text-xs text-gray-500 font-mono">
          ({{ members.length }} Astronauts)
        </span>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <AstronautStatusCard
          v-for="summary in members"
          :key="summary.crew_member_id"
          :summary="summary"
        />
      </div>
    </div>
  </div>
</template>
