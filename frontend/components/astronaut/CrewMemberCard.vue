<script setup lang="ts">
import { UserCheck, Heart, Moon, Activity, ShieldCheck } from "lucide-vue-next";
import type { CrewMember } from "~/types/roster";
import { useRosterStore } from "~/stores/rosterStore";

const props = defineProps<{
  member: CrewMember;
}>();

const rosterStore = useRosterStore();

const assignedCrew = computed(() => {
  if (!props.member.crew_id) return null;
  return rosterStore.crews.find((c) => c.id === props.member.crew_id);
});

const roleColor = computed(() => {
  switch (props.member.role) {
    case "COMMANDER":
      return "bg-amber-500/10 text-amber-300 border-amber-500/30";
    case "PILOT":
      return "bg-blue-500/10 text-blue-300 border-blue-500/30";
    case "FLIGHT_ENGINEER":
      return "bg-cyan-500/10 text-cyan-300 border-cyan-500/30";
    case "MISSION_SPECIALIST":
      return "bg-purple-500/10 text-purple-300 border-purple-500/30";
    case "PAYLOAD_SPECIALIST":
      return "bg-emerald-500/10 text-emerald-300 border-emerald-500/30";
    default:
      return "bg-gray-800 text-gray-400 border-gray-700";
  }
});
</script>

<template>
  <div class="bg-space-surface border border-space-border hover:border-cyan-500/50 rounded-xl p-5 shadow-lg transition-all group flex flex-col justify-between">
    <div class="space-y-3">
      <!-- Header -->
      <div class="flex items-start justify-between gap-2">
        <div class="flex items-center gap-2.5">
          <div class="w-10 h-10 rounded-full bg-gradient-to-tr from-cyan-600 to-blue-500 flex items-center justify-center font-bold text-white text-sm shadow-md">
            {{ member.callsign.substring(0, 2).toUpperCase() }}
          </div>
          <div>
            <h3 class="text-base font-semibold text-white group-hover:text-cyan-300 transition-colors">
              {{ member.name }}
            </h3>
            <span class="text-xs font-mono text-cyan-400">
              Callsign: {{ member.callsign }}
            </span>
          </div>
        </div>

        <span
          class="px-2 py-0.5 rounded text-[10px] font-mono font-semibold uppercase border"
          :class="roleColor"
        >
          {{ member.role.replace('_', ' ') }}
        </span>
      </div>

      <!-- Assigned Crew Affiliation -->
      <div class="p-2.5 rounded-lg bg-space-bg/80 border border-space-border/60 flex items-center justify-between text-xs font-mono">
        <span class="text-gray-400">Assigned Crew:</span>
        <span v-if="assignedCrew" class="text-cyan-300 font-semibold flex items-center gap-1">
          <ShieldCheck class="w-3.5 h-3.5 text-cyan-400" />
          {{ assignedCrew.name }} ({{ assignedCrew.callsign }})
        </span>
        <span v-else class="text-amber-400 font-semibold italic">
          Unassigned Crew
        </span>
      </div>

      <!-- Baselines Grid -->
      <div class="pt-2 border-t border-space-border/50">
        <div class="text-[10px] font-mono uppercase text-gray-500 mb-2">
          Physiological Baselines:
        </div>
        <div class="grid grid-cols-3 gap-2 text-center">
          <div class="p-2 rounded bg-space-surfaceLight border border-space-border/40">
            <Heart class="w-3.5 h-3.5 text-red-400 mx-auto mb-1" />
            <div class="text-[10px] font-mono text-gray-400">Heart Rate</div>
            <div class="text-xs font-mono font-bold text-white">{{ member.baselines?.resting_heart_rate ?? 65 }} <span class="text-[9px] text-gray-500">bpm</span></div>
          </div>
          <div class="p-2 rounded bg-space-surfaceLight border border-space-border/40">
            <Activity class="w-3.5 h-3.5 text-cyan-400 mx-auto mb-1" />
            <div class="text-[10px] font-mono text-gray-400">BP Target</div>
            <div class="text-xs font-mono font-bold text-white">{{ member.baselines?.blood_pressure_systolic ?? 120 }}/{{ member.baselines?.blood_pressure_diastolic ?? 80 }}</div>
          </div>
          <div class="p-2 rounded bg-space-surfaceLight border border-space-border/40">
            <Moon class="w-3.5 h-3.5 text-indigo-400 mx-auto mb-1" />
            <div class="text-[10px] font-mono text-gray-400">Sleep Goal</div>
            <div class="text-xs font-mono font-bold text-white">{{ member.baselines?.target_sleep_hours ?? 8 }} <span class="text-[9px] text-gray-500">hrs</span></div>
          </div>
        </div>
      </div>
    </div>

    <!-- Actions / Assessment shortcuts -->
    <div class="mt-4 pt-3 border-t border-space-border flex items-center justify-between text-xs">
      <NuxtLink
        :to="`/assessments/daily?crew_member_id=${member.id}`"
        class="text-cyan-400 hover:text-cyan-300 font-semibold transition-colors"
      >
        Record Vitals
      </NuxtLink>
      <NuxtLink
        :to="`/assessments/eva?crew_member_id=${member.id}`"
        class="text-emerald-400 hover:text-emerald-300 font-semibold transition-colors"
      >
        EVA Clearance
      </NuxtLink>
    </div>
  </div>
</template>
