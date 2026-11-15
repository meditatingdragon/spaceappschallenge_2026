<script setup lang="ts">
import { Moon, AlertCircle, CheckCircle2, Clock, Zap, Activity } from "lucide-vue-next";
import type { SleepEpochSummary } from "~/types/telemetryStream";

const props = withDefaults(
  defineProps<{
    summary: SleepEpochSummary;
    targetSleepHours?: number;
    callsign?: string;
    astronautName?: string;
  }>(),
  {
    targetSleepHours: 8.0,
    callsign: undefined,
    astronautName: undefined
  }
);

// Ratios
const totalSleep = computed(() => Math.max(0, props.summary.total_sleep_hours || 0));
const nremHours = computed(() => Math.max(0, props.summary.nrem_hours || 0));
const remHours = computed(() => Math.max(0, props.summary.rem_hours || 0));

const nremPercentage = computed(() => {
  if (totalSleep.value <= 0) return 0;
  return Math.min(100, Math.round((nremHours.value / totalSleep.value) * 1000) / 10);
});

const remPercentage = computed(() => {
  if (totalSleep.value <= 0) return 0;
  return Math.min(100, Math.round((remHours.value / totalSleep.value) * 1000) / 10);
});

const otherPercentage = computed(() => {
  return Math.max(0, Math.round((100 - nremPercentage.value - remPercentage.value) * 10) / 10);
});

// Sleep Debt
const sleepDebt = computed(() => {
  const diff = props.targetSleepHours - totalSleep.value;
  return Math.round(diff * 10) / 10;
});

// Efficiency classification
const efficiency = computed(() => props.summary.efficiency_percentage || 0);

const efficiencyClass = computed(() => {
  if (efficiency.value >= 85) return "text-emerald-400 border-emerald-500/30 bg-emerald-500/10";
  if (efficiency.value >= 70) return "text-amber-400 border-amber-500/30 bg-amber-500/10";
  return "text-red-400 border-red-500/30 bg-red-500/10";
});

const efficiencyLabel = computed(() => {
  if (efficiency.value >= 85) return "Nominal Sleep Architecture (≥85%)";
  if (efficiency.value >= 70) return "Suboptimal Rest (70-84%)";
  return "Critical Sleep Fragmentation (<70%)";
});

// Micro-Arousals Classification
const microArousals = computed(() => props.summary.total_micro_arousals || 0);

const microArousalClass = computed(() => {
  if (microArousals.value <= 5) return "bg-emerald-500/10 text-emerald-400 border-emerald-500/30";
  if (microArousals.value <= 8) return "bg-amber-500/10 text-amber-400 border-amber-500/30";
  return "bg-red-500/10 text-red-400 border-red-500/30";
});

const microArousalText = computed(() => {
  if (microArousals.value <= 5) return "Nominal sleep stability";
  if (microArousals.value <= 8) return "Moderate restlessness";
  return "High fragmentation / EVA risk";
});
</script>

<template>
  <div class="bg-space-surface border border-space-border/80 rounded-2xl p-5 shadow-xl space-y-5">
    <!-- Header -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-space-border/60">
      <div class="flex items-center gap-2.5">
        <div class="p-2 rounded-xl bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
          <Moon class="w-5 h-5" />
        </div>
        <div>
          <h3 class="text-sm font-bold text-white flex items-center gap-2">
            ARCHeR Actigraphy Sleep Epoch Architecture
            <span v-if="callsign" class="text-xs font-mono text-cyan-400 px-2 py-0.5 rounded bg-cyan-950/60 border border-cyan-500/30">
              {{ callsign }}
            </span>
          </h3>
          <p class="text-xs font-mono text-gray-400">
            MET Window: +{{ summary.sleep_window_start_met.toFixed(1) }}h → +{{ summary.sleep_window_end_met.toFixed(1) }}h
            <span v-if="astronautName" class="text-gray-500">• {{ astronautName }}</span>
          </p>
        </div>
      </div>

      <!-- Micro-Arousal Escalation Chip -->
      <div
        data-testid="micro-arousal-chip"
        class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl border text-xs font-mono font-semibold"
        :class="microArousalClass"
      >
        <Zap class="w-3.5 h-3.5" />
        <span>{{ microArousals }} Arousals ({{ microArousalText }})</span>
      </div>
    </div>

    <!-- Sleep Duration vs Target Benchmark -->
    <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
      <!-- Total Actigraphy Sleep -->
      <div class="p-3 rounded-xl bg-space-bg/80 border border-space-border/50">
        <div class="text-[11px] font-mono text-gray-400 mb-1 flex items-center gap-1.5">
          <Clock class="w-3.5 h-3.5 text-indigo-400" />
          <span>Actigraphy Sleep Duration</span>
        </div>
        <div class="flex items-baseline gap-2">
          <span class="text-xl font-bold font-mono text-white">{{ totalSleep.toFixed(1) }}h</span>
          <span class="text-xs font-mono text-gray-500">/ {{ targetSleepHours.toFixed(1) }}h Target</span>
        </div>
        <div
          data-testid="sleep-debt-text"
          class="text-xs font-mono mt-1"
          :class="sleepDebt <= 0 ? 'text-emerald-400' : sleepDebt <= 2 ? 'text-amber-400' : 'text-red-400'"
        >
          {{ sleepDebt <= 0 ? `Met Baseline (+${Math.abs(sleepDebt).toFixed(1)}h)` : `-${sleepDebt.toFixed(1)}h Debt` }}
        </div>
      </div>

      <!-- Sleep Efficiency -->
      <div class="p-3 rounded-xl bg-space-bg/80 border border-space-border/50">
        <div class="text-[11px] font-mono text-gray-400 mb-1 flex items-center gap-1.5">
          <Activity class="w-3.5 h-3.5 text-cyan-400" />
          <span>Sleep Efficiency Score</span>
        </div>
        <div class="flex items-baseline gap-2">
          <span class="text-xl font-bold font-mono text-white">{{ efficiency.toFixed(1) }}%</span>
          <span class="text-xs font-mono text-gray-500">Benchmark: ≥85%</span>
        </div>
        <div
          data-testid="efficiency-label"
          class="text-xs font-mono mt-1"
          :class="efficiency >= 85 ? 'text-emerald-400' : efficiency >= 70 ? 'text-amber-400' : 'text-red-400'"
        >
          {{ efficiencyLabel }}
        </div>
      </div>

      <!-- Latency & Circadian Phase -->
      <div class="p-3 rounded-xl bg-space-bg/80 border border-space-border/50">
        <div class="text-[11px] font-mono text-gray-400 mb-1 flex items-center gap-1.5">
          <Clock class="w-3.5 h-3.5 text-purple-400" />
          <span>Latency & Circadian Phase</span>
        </div>
        <div class="flex items-baseline gap-2">
          <span class="text-xl font-bold font-mono text-white">{{ summary.latency_to_sleep_min }}m</span>
          <span class="text-xs font-mono text-gray-500">Onset Latency</span>
        </div>
        <div class="text-xs font-mono text-purple-300 mt-1">
          Shift: {{ summary.circadian_phase_shift_hours >= 0 ? `+${summary.circadian_phase_shift_hours.toFixed(1)}` : summary.circadian_phase_shift_hours.toFixed(1) }}h Phase Drift
        </div>
      </div>
    </div>

    <!-- Stacked Horizontal Sleep Architecture Bar -->
    <div class="space-y-2">
      <div class="flex items-center justify-between text-xs font-mono text-gray-400">
        <span class="font-semibold text-gray-300">Epoch Distribution Breakdown:</span>
        <div class="flex items-center gap-3">
          <span class="flex items-center gap-1 text-indigo-400">
            <span class="w-2.5 h-2.5 rounded-sm bg-indigo-600 inline-block" /> NREM Deep ({{ nremPercentage }}%)
          </span>
          <span class="flex items-center gap-1 text-purple-400">
            <span class="w-2.5 h-2.5 rounded-sm bg-purple-600 inline-block" /> REM Dream ({{ remPercentage }}%)
          </span>
          <span v-if="otherPercentage > 0" class="flex items-center gap-1 text-gray-400">
            <span class="w-2.5 h-2.5 rounded-sm bg-gray-600 inline-block" /> Wake/Light ({{ otherPercentage }}%)
          </span>
        </div>
      </div>

      <!-- Segmented Bar Container -->
      <div
        data-testid="sleep-ratio-bar"
        class="h-6 w-full rounded-xl bg-space-bg overflow-hidden flex border border-space-border/60 p-0.5 gap-0.5"
      >
        <!-- NREM Segment -->
        <div
          data-testid="nrem-segment"
          class="h-full rounded-lg bg-gradient-to-r from-indigo-700 to-indigo-600 transition-all duration-500 flex items-center justify-center text-[10px] font-mono font-bold text-indigo-100"
          :style="{ width: `${nremPercentage}%` }"
          :title="`NREM: ${nremHours.toFixed(1)}h (${nremPercentage}%)`"
        >
          <span v-if="nremPercentage >= 15">{{ nremHours.toFixed(1) }}h</span>
        </div>

        <!-- REM Segment -->
        <div
          data-testid="rem-segment"
          class="h-full rounded-lg bg-gradient-to-r from-purple-700 to-purple-600 transition-all duration-500 flex items-center justify-center text-[10px] font-mono font-bold text-purple-100"
          :style="{ width: `${remPercentage}%` }"
          :title="`REM: ${remHours.toFixed(1)}h (${remPercentage}%)`"
        >
          <span v-if="remPercentage >= 15">{{ remHours.toFixed(1) }}h</span>
        </div>

        <!-- Other / Light Sleep Segment -->
        <div
          v-if="otherPercentage > 0"
          data-testid="other-segment"
          class="h-full rounded-lg bg-gray-700/60 transition-all duration-500 flex items-center justify-center text-[10px] font-mono font-medium text-gray-300"
          :style="{ width: `${otherPercentage}%` }"
          :title="`Wake/Rest: ${otherPercentage}%`"
        >
          <span v-if="otherPercentage >= 15">{{ otherPercentage }}%</span>
        </div>
      </div>
    </div>
  </div>
</template>
