<script setup lang="ts">
import { Rocket, Clock, Users, ArrowRight } from "lucide-vue-next";
import type { Mission } from "~/types/roster";

defineProps<{
  mission: Mission;
}>();
</script>

<template>
  <div class="bg-space-surface border border-space-border hover:border-cyan-500/50 rounded-xl p-5 shadow-lg transition-all group flex flex-col justify-between">
    <div class="space-y-3">
      <div class="flex items-start justify-between gap-2">
        <div class="flex items-center gap-2.5">
          <div class="p-2 rounded-lg bg-cyan-500/10 text-cyan-400 border border-cyan-500/20 group-hover:scale-110 transition-transform">
            <Rocket class="w-5 h-5" />
          </div>
          <div>
            <h3 class="text-base font-semibold text-white group-hover:text-cyan-300 transition-colors">
              {{ mission.name }}
            </h3>
            <span class="text-xs font-mono text-cyan-400">
              {{ mission.phase }}
            </span>
          </div>
        </div>

        <span
          class="px-2 py-0.5 rounded text-[10px] font-mono font-semibold uppercase"
          :class="
            mission.status === 'ACTIVE'
              ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/30'
              : 'bg-gray-800 text-gray-400 border border-gray-700'
          "
        >
          {{ mission.status }}
        </span>
      </div>

      <div class="grid grid-cols-2 gap-2 text-xs font-mono text-gray-300 pt-2 border-t border-space-border/60">
        <div class="flex items-center gap-1.5">
          <Clock class="w-3.5 h-3.5 text-gray-400" />
          <span>{{ mission.duration_days }} Days Duration</span>
        </div>
        <div class="flex items-center gap-1.5">
          <Users class="w-3.5 h-3.5 text-gray-400" />
          <span>{{ mission.crews?.length || 0 }} Assigned Crews</span>
        </div>
      </div>
    </div>

    <div class="mt-4 pt-3 border-t border-space-border flex items-center justify-between">
      <span class="text-[11px] font-mono text-gray-400">
        Delay: {{ mission.comm_delay_sec }}s
      </span>

      <NuxtLink
        :to="`/missions/${mission.id}`"
        class="inline-flex items-center gap-1 text-xs font-semibold text-cyan-400 hover:text-cyan-300 transition-colors"
      >
        <span>View Roster</span>
        <ArrowRight class="w-3.5 h-3.5 group-hover:translate-x-0.5 transition-transform" />
      </NuxtLink>
    </div>
  </div>
</template>
