<script setup lang="ts">
import { Users, User, ArrowRight, Shield } from "lucide-vue-next";
import type { Crew } from "~/types/roster";
import { useRosterStore } from "~/stores/rosterStore";

const props = defineProps<{
  crew: Crew;
}>();

const rosterStore = useRosterStore();

const assignedMission = computed(() => {
  if (!props.crew.mission_id) return null;
  return rosterStore.missions.find((m) => m.id === props.crew.mission_id);
});
</script>

<template>
  <div class="bg-space-surface border border-space-border hover:border-cyan-500/50 rounded-xl p-5 shadow-lg transition-all group flex flex-col justify-between">
    <div class="space-y-3">
      <div class="flex items-start justify-between gap-2">
        <div class="flex items-center gap-2.5">
          <div class="p-2 rounded-lg bg-blue-500/10 text-blue-400 border border-blue-500/20 group-hover:scale-110 transition-transform">
            <Users class="w-5 h-5" />
          </div>
          <div>
            <h3 class="text-base font-semibold text-white group-hover:text-cyan-300 transition-colors">
              {{ crew.name }}
            </h3>
            <span class="text-xs font-mono text-cyan-400">
              Callsign: {{ crew.callsign }}
            </span>
          </div>
        </div>

        <span class="px-2 py-0.5 rounded text-[10px] font-mono font-semibold bg-space-surfaceLight text-gray-300 border border-space-border">
          {{ crew.mission_type }}
        </span>
      </div>

      <!-- Parent Mission Badge -->
      <div class="p-2.5 rounded-lg bg-space-bg/80 border border-space-border/60 flex items-center justify-between text-xs font-mono">
        <span class="text-gray-400">Assigned Mission:</span>
        <span v-if="assignedMission" class="text-cyan-300 font-semibold flex items-center gap-1">
          <Shield class="w-3.5 h-3.5 text-cyan-400" />
          {{ assignedMission.name }}
        </span>
        <span v-else class="text-amber-400 font-semibold italic">
          Unassigned
        </span>
      </div>

      <!-- Member Roster Preview -->
      <div class="space-y-1.5 pt-2 border-t border-space-border/50">
        <div class="flex items-center justify-between text-xs font-mono text-gray-400">
          <span>Crew Members:</span>
          <span>{{ crew.members?.length || 0 }} Personnel</span>
        </div>

        <div v-if="crew.members && crew.members.length > 0" class="flex flex-wrap gap-1.5">
          <span
            v-for="m in crew.members"
            :key="m.id"
            class="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[11px] font-mono bg-space-surfaceLight text-gray-300 border border-space-border"
          >
            <User class="w-3 h-3 text-cyan-400" />
            {{ m.callsign }} ({{ m.role }})
          </span>
        </div>
        <div v-else class="text-xs text-gray-500 italic">
          No crew members assigned yet.
        </div>
      </div>
    </div>

    <div class="mt-4 pt-3 border-t border-space-border flex items-center justify-between">
      <span class="text-[11px] font-mono text-gray-500">
        Created: {{ new Date(crew.created_at).toLocaleDateString() }}
      </span>

      <NuxtLink
        to="/crew-members"
        class="inline-flex items-center gap-1 text-xs font-semibold text-cyan-400 hover:text-cyan-300 transition-colors"
      >
        <span>Manage Personnel</span>
        <ArrowRight class="w-3.5 h-3.5 group-hover:translate-x-0.5 transition-transform" />
      </NuxtLink>
    </div>
  </div>
</template>
