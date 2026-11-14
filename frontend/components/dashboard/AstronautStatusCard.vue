<script setup lang="ts">
import {
  Heart,
  Activity,
  ShieldCheck,
  CheckCircle2,
  Clock,
  AlertTriangle
} from "lucide-vue-next";
import type { AstronautTelemetrySummary } from "~/types/dashboard";
import TelemetryBadge from "~/components/layout/TelemetryBadge.vue";

defineProps<{
  summary: AstronautTelemetrySummary;
}>();
</script>

<template>
  <div class="bg-space-surface border border-space-border hover:border-cyan-500/40 rounded-xl p-5 shadow-lg transition-all space-y-4">
    <!-- Top: Identity & Badges -->
    <div class="flex items-start justify-between gap-2">
      <div class="flex items-center gap-3">
        <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-cyan-600 to-blue-500 flex items-center justify-center font-bold text-white text-sm shadow-md">
          {{ summary.callsign.substring(0, 2).toUpperCase() }}
        </div>
        <div>
          <h3 class="text-sm font-bold text-white">
            {{ summary.name }}
          </h3>
          <div class="text-[11px] font-mono text-cyan-400">
            {{ summary.callsign }} • {{ summary.role.replace('_', ' ') }}
          </div>
          <div class="text-[10px] font-mono text-gray-500">
            Crew: {{ summary.crew_name }}
          </div>
        </div>
      </div>

      <div class="flex flex-col items-end gap-1.5">
        <TelemetryBadge :status="summary.health_status" size="sm" />
        <span
          class="text-[10px] font-mono font-semibold px-2 py-0.5 rounded border uppercase"
          :class="
            summary.eva_status === 'READY'
              ? 'bg-emerald-500/10 text-emerald-300 border-emerald-500/30'
              : summary.eva_status === 'CAUTION'
              ? 'bg-amber-500/10 text-amber-300 border-amber-500/30'
              : 'bg-red-500/10 text-red-300 border-red-500/30'
          "
        >
          EVA: {{ summary.eva_status }}
        </span>
      </div>
    </div>

    <!-- Middle: Live Telemetry Gauges -->
    <div class="grid grid-cols-3 gap-2 text-center pt-2 border-t border-space-border/60">
      <!-- Heart Rate -->
      <div class="p-2 rounded-lg bg-space-bg/80 border border-space-border/40">
        <div class="flex items-center justify-center gap-1 text-[10px] font-mono text-gray-400 mb-0.5">
          <Heart class="w-3 h-3 text-red-400" />
          <span>Vitals</span>
        </div>
        <div class="text-xs font-mono font-bold text-white">
          {{ summary.latest_hr }} <span class="text-[9px] text-gray-500">bpm</span>
        </div>
      </div>

      <!-- Blood Pressure -->
      <div class="p-2 rounded-lg bg-space-bg/80 border border-space-border/40">
        <div class="flex items-center justify-center gap-1 text-[10px] font-mono text-gray-400 mb-0.5">
          <Activity class="w-3 h-3 text-cyan-400" />
          <span>BP</span>
        </div>
        <div class="text-xs font-mono font-bold text-white">
          {{ summary.latest_systolic_bp }}/{{ summary.latest_diastolic_bp }}
        </div>
      </div>

      <!-- Fatigue Readiness -->
      <div class="p-2 rounded-lg bg-space-bg/80 border border-space-border/40">
        <div class="text-[10px] font-mono text-gray-400 mb-0.5">
          Fatigue
        </div>
        <div
          class="text-xs font-mono font-bold"
          :class="
            summary.fatigue_score >= 80
              ? 'text-emerald-400'
              : summary.fatigue_score >= 60
              ? 'text-amber-400'
              : 'text-red-400'
          "
        >
          {{ summary.fatigue_score }}/100
        </div>
      </div>
    </div>

    <!-- Daily Status Indicator -->
    <div class="p-2 rounded-lg bg-space-bg/50 border border-space-border/50 flex items-center justify-between text-xs font-mono">
      <span class="text-gray-400">Daily Assessment:</span>
      <span
        v-if="summary.daily_assessment_completed"
        class="text-emerald-400 font-semibold flex items-center gap-1"
      >
        <CheckCircle2 class="w-3.5 h-3.5" /> Completed
      </span>
      <span
        v-else
        class="text-amber-400 font-semibold flex items-center gap-1"
      >
        <Clock class="w-3.5 h-3.5" /> Pending
      </span>
    </div>

    <!-- Shortcuts -->
    <div class="pt-2 border-t border-space-border/50 flex items-center justify-between text-xs">
      <NuxtLink
        :to="`/assessments/daily?crew_member_id=${summary.crew_member_id}`"
        class="text-cyan-400 hover:text-cyan-300 font-semibold transition-colors"
      >
        Daily Check
      </NuxtLink>
      <NuxtLink
        :to="`/assessments/eva?crew_member_id=${summary.crew_member_id}`"
        class="text-emerald-400 hover:text-emerald-300 font-semibold transition-colors"
      >
        EVA Audit
      </NuxtLink>
    </div>
  </div>
</template>
