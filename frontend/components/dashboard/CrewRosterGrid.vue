<script setup lang="ts">
import { Users } from "lucide-vue-next";
import type { AstronautTelemetrySummary } from "~/types/dashboard";
import type { SyncStatus } from "~/types/telemetryStream";
import AstronautStatusCard from "./AstronautStatusCard.vue";

const props = withDefaults(
  defineProps<{
    summaries: AstronautTelemetrySummary[];
    selectedMemberId?: string | null;
    syncStatusMap?: Record<string, SyncStatus>;
    sleepHoursMap?: Record<string, number>;
  }>(),
  {
    selectedMemberId: null,
    syncStatusMap: () => ({}),
    sleepHoursMap: () => ({})
  }
);

const emit = defineEmits<{
  (e: "select", memberId: string): void;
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
          :is-selected="selectedMemberId === summary.crew_member_id"
          :sync-status="syncStatusMap[summary.crew_member_id]"
          :sleep-hours="sleepHoursMap[summary.crew_member_id]"
          @select="(id) => emit('select', id)"
        />
      </div>
    </div>
  </div>
</template>
