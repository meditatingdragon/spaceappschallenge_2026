<script setup lang="ts">
import {
  Users,
  ShieldCheck,
  AlertTriangle,
  HeartPulse,
  Moon
} from "lucide-vue-next";
import type { AstronautTelemetrySummary } from "~/types/dashboard";

const props = defineProps<{
  summaries: AstronautTelemetrySummary[];
}>();

const nominalCount = computed(() => {
  return props.summaries.filter((s) => s.health_status === "NOMINAL").length;
});

const alertCount = computed(() => {
  return props.summaries.filter(
    (s) => s.health_status === "ADVISORY" || s.health_status === "CRITICAL" || s.health_status === "ELEVATED"
  ).length;
});

const evaReadyCount = computed(() => {
  return props.summaries.filter((s) => s.eva_status === "READY").length;
});

const avgFatigue = computed(() => {
  if (props.summaries.length === 0) return 85;
  const sum = props.summaries.reduce((acc, s) => acc + s.fatigue_score, 0);
  return Math.round(sum / props.summaries.length);
});
</script>

<template>
  <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
    <!-- Tile 1: Monitored Astronauts -->
    <div class="p-4 rounded-xl bg-space-surface border border-space-border shadow-md space-y-1">
      <div class="flex items-center justify-between text-gray-400">
        <span class="text-xs font-mono uppercase">Monitored Crew</span>
        <Users class="w-4 h-4 text-cyan-400" />
      </div>
      <div class="text-2xl font-bold font-mono text-white">
        {{ summaries.length }}
      </div>
      <div class="text-[11px] font-mono text-emerald-400 flex items-center gap-1">
        <span>{{ nominalCount }} Nominal Status</span>
      </div>
    </div>

    <!-- Tile 2: EVA Clearance -->
    <div class="p-4 rounded-xl bg-space-surface border border-space-border shadow-md space-y-1">
      <div class="flex items-center justify-between text-gray-400">
        <span class="text-xs font-mono uppercase">EVA Clearance</span>
        <ShieldCheck class="w-4 h-4 text-emerald-400" />
      </div>
      <div class="text-2xl font-bold font-mono text-emerald-300">
        {{ evaReadyCount }}/{{ summaries.length }}
      </div>
      <div class="text-[11px] font-mono text-gray-400">
        Spacewalk Ready Personnel
      </div>
    </div>

    <!-- Tile 3: Active Health Advisories -->
    <div class="p-4 rounded-xl bg-space-surface border border-space-border shadow-md space-y-1">
      <div class="flex items-center justify-between text-gray-400">
        <span class="text-xs font-mono uppercase">Abnormal Risks</span>
        <AlertTriangle class="w-4 h-4 text-amber-400" />
      </div>
      <div
        class="text-2xl font-bold font-mono"
        :class="alertCount > 0 ? 'text-amber-400' : 'text-emerald-400'"
      >
        {{ alertCount }}
      </div>
      <div class="text-[11px] font-mono text-gray-400">
        Active Health Warnings
      </div>
    </div>

    <!-- Tile 4: Mean Fatigue Readiness -->
    <div class="p-4 rounded-xl bg-space-surface border border-space-border shadow-md space-y-1">
      <div class="flex items-center justify-between text-gray-400">
        <span class="text-xs font-mono uppercase">Mean Fatigue</span>
        <Moon class="w-4 h-4 text-purple-400" />
      </div>
      <div class="text-2xl font-bold font-mono text-purple-300">
        {{ avgFatigue }} <span class="text-xs text-gray-500">/ 100</span>
      </div>
      <div class="text-[11px] font-mono text-emerald-400">
        Restorative Range
      </div>
    </div>
  </div>
</template>
