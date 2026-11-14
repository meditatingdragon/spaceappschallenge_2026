<script setup lang="ts">
import { computed } from "vue";
import {
  User,
  AlertTriangle,
  Play,
  CheckCircle2,
  Loader2,
  Compass,
  Activity
} from "lucide-vue-next";
import type { ScenarioSummary } from "~/types/scenario";

const props = defineProps<{
  scenario: ScenarioSummary;
  isActive: boolean;
  isLoading: boolean;
}>();

const emit = defineEmits<{
  (e: "select", scenarioId: string): void;
}>();

const severityClasses = computed(() => {
  switch (props.scenario.severity) {
    case "CRITICAL":
      return {
        badge: "bg-red-950/80 text-red-300 border-red-500/50",
        cardBorder: "border-red-500/30 hover:border-red-500/60",
        accent: "text-red-400"
      };
    case "ELEVATED":
      return {
        badge: "bg-amber-950/80 text-amber-300 border-amber-500/50",
        cardBorder: "border-amber-500/30 hover:border-amber-500/60",
        accent: "text-amber-400"
      };
    case "ADVISORY":
      return {
        badge: "bg-cyan-950/80 text-cyan-300 border-cyan-500/50",
        cardBorder: "border-cyan-500/30 hover:border-cyan-500/60",
        accent: "text-cyan-400"
      };
    default:
      return {
        badge: "bg-emerald-950/80 text-emerald-300 border-emerald-500/50",
        cardBorder: "border-emerald-500/30 hover:border-emerald-500/60",
        accent: "text-emerald-400"
      };
  }
});

const statusClasses = computed(() => {
  switch (props.scenario.expected_status) {
    case "NOT_READY":
      return "bg-red-500/20 text-red-300 border-red-500/40";
    case "CAUTION":
      return "bg-amber-500/20 text-amber-300 border-amber-500/40";
    case "READY":
    default:
      return "bg-emerald-500/20 text-emerald-300 border-emerald-500/40";
  }
});
</script>

<template>
  <div
    class="flex flex-col justify-between rounded-xl bg-space-surface border p-5 transition-all shadow-md relative overflow-hidden"
    :class="[
      severityClasses.cardBorder,
      isActive ? 'ring-2 ring-amber-400/80 bg-amber-950/20' : ''
    ]"
  >
    <!-- Background glow for active simulation -->
    <div
      v-if="isActive"
      class="absolute top-0 right-0 -mr-16 -mt-16 w-32 h-32 bg-amber-500/10 rounded-full blur-2xl pointer-events-none"
    />

    <div class="space-y-3.5">
      <!-- Top Row: Scenario ID and Severity -->
      <div class="flex items-center justify-between gap-2 flex-wrap">
        <span class="font-mono text-xs text-cyan-400 bg-cyan-950/60 border border-cyan-800 rounded px-2 py-0.5">
          {{ scenario.scenario_id }}
        </span>

        <div class="flex items-center gap-2">
          <span
            v-if="isActive"
            class="inline-flex items-center gap-1 text-[11px] font-mono font-semibold px-2 py-0.5 rounded-full bg-amber-500/20 text-amber-300 border border-amber-500/40"
          >
            <span class="h-1.5 w-1.5 rounded-full bg-amber-400 animate-pulse" />
            ACTIVE
          </span>

          <span
            class="text-[11px] font-mono font-semibold uppercase px-2 py-0.5 rounded border"
            :class="severityClasses.badge"
          >
            {{ scenario.severity }}
          </span>
        </div>
      </div>

      <!-- Title & Description -->
      <div>
        <h4 class="text-base font-bold text-white tracking-tight group-hover:text-cyan-300 transition-colors">
          {{ scenario.scenario_name }}
        </h4>
        <p class="text-xs text-gray-300 mt-1 line-clamp-3 leading-relaxed">
          {{ scenario.description }}
        </p>
      </div>

      <!-- Metadata Badges: Hazard, Phase, Category -->
      <div class="flex flex-wrap gap-1.5 text-[11px] font-mono">
        <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-space-surfaceLight border border-space-border text-gray-300">
          <AlertTriangle class="w-3 h-3 text-amber-400" />
          {{ scenario.target_hazard }}
        </span>
        <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-space-surfaceLight border border-space-border text-gray-400">
          <Compass class="w-3 h-3 text-cyan-400" />
          {{ scenario.mission_phase }}
        </span>
        <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-space-surfaceLight border border-space-border text-gray-400">
          <Activity class="w-3 h-3 text-purple-400" />
          {{ scenario.clinical_category }}
        </span>
      </div>

      <!-- Primary Astronaut & Expected Clinical Score Preview -->
      <div class="flex items-center justify-between pt-2 border-t border-space-border text-xs">
        <div class="flex items-center gap-1.5 text-gray-300">
          <div class="w-5 h-5 rounded-full bg-space-surfaceLight border border-space-border flex items-center justify-center text-cyan-400">
            <User class="w-3 h-3" />
          </div>
          <span class="font-medium text-white">{{ scenario.primary_astronaut }}</span>
        </div>

        <div class="flex items-center gap-1.5 font-mono text-[11px]">
          <span class="text-gray-400">Expected:</span>
          <span class="text-white font-semibold">{{ scenario.expected_score }}</span>
          <span
            class="px-1.5 py-0.5 rounded border text-[10px] font-bold"
            :class="statusClasses"
          >
            {{ scenario.expected_status }}
          </span>
        </div>
      </div>
    </div>

    <!-- CTA Button -->
    <div class="pt-4 mt-2">
      <button
        type="button"
        class="w-full py-2 px-3 rounded-lg text-xs font-semibold font-mono flex items-center justify-center gap-2 transition-all shadow focus:outline-none focus:ring-2 focus:ring-cyan-500/50 disabled:opacity-50 disabled:cursor-not-allowed"
        :class="[
          isActive
            ? 'bg-amber-950/60 border border-amber-500/40 text-amber-300 hover:bg-amber-900/60'
            : 'bg-cyan-600 hover:bg-cyan-500 text-white shadow-cyan-600/20'
        ]"
        :disabled="isLoading"
        @click="emit('select', scenario.scenario_id)"
      >
        <Loader2 v-if="isLoading" class="w-3.5 h-3.5 animate-spin" />
        <CheckCircle2 v-else-if="isActive" class="w-3.5 h-3.5 text-amber-400" />
        <Play v-else class="w-3.5 h-3.5 fill-current" />

        <span>
          {{ isLoading ? 'Injecting Simulation...' : (isActive ? 'Active Simulation' : 'Inject Simulation') }}
        </span>
      </button>
    </div>
  </div>
</template>
