<script setup lang="ts">
import {
  ShieldCheck,
  AlertTriangle,
  XCircle,
  Tag,
  CheckCircle2,
  Activity
} from "lucide-vue-next";
import type { AssessmentResult } from "~/types/assessment";
import TelemetryBadge from "~/components/layout/TelemetryBadge.vue";

const props = defineProps<{
  result: AssessmentResult;
}>();

const statusVariant = computed(() => {
  const s = props.result.status?.toUpperCase();
  if (s === "READY" || s === "NOMINAL") {
    return {
      border: "border-emerald-500/50",
      bg: "bg-emerald-950/20",
      text: "text-emerald-400",
      icon: ShieldCheck
    };
  }
  if (s === "CAUTION" || s === "ADVISORY") {
    return {
      border: "border-amber-500/50",
      bg: "bg-amber-950/20",
      text: "text-amber-400",
      icon: AlertTriangle
    };
  }
  return {
    border: "border-red-500/50",
    bg: "bg-red-950/20",
    text: "text-red-400",
    icon: XCircle
  };
});
</script>

<template>
  <div
    class="rounded-2xl border p-6 shadow-2xl transition-all space-y-5"
    :class="[statusVariant.border, statusVariant.bg]"
  >
    <!-- Card Header -->
    <div class="flex items-start justify-between gap-4">
      <div class="flex items-center gap-3">
        <div class="p-3 rounded-xl bg-space-bg border border-space-border">
          <component :is="statusVariant.icon" class="w-8 h-8" :class="statusVariant.text" />
        </div>
        <div>
          <span class="text-xs font-mono uppercase tracking-wider text-gray-400">
            {{ result.assessment_type }} Clinical Evaluation
          </span>
          <h3 class="text-xl font-bold text-white">
            Readiness Index: {{ result.score }} / 100
          </h3>
        </div>
      </div>

      <TelemetryBadge :status="result.status" size="lg" />
    </div>

    <!-- Limiting Factors Warnings -->
    <div v-if="result.limiting_factors && result.limiting_factors.length > 0" class="space-y-2">
      <h4 class="text-xs font-mono uppercase tracking-wider text-amber-300 font-semibold flex items-center gap-1.5">
        <AlertTriangle class="w-4 h-4 text-amber-400" />
        Limiting Factors & Contraindications:
      </h4>
      <ul class="space-y-1.5 pl-2">
        <li
          v-for="(factor, idx) in result.limiting_factors"
          :key="idx"
          class="text-xs text-gray-200 flex items-start gap-2 bg-space-bg/60 p-2.5 rounded-lg border border-space-border/60"
        >
          <span class="text-amber-400 font-mono mt-0.5">•</span>
          <span>{{ factor }}</span>
        </li>
      </ul>
    </div>
    <div v-else class="flex items-center gap-2 text-xs text-emerald-300 bg-emerald-950/30 p-3 rounded-lg border border-emerald-500/20 font-mono">
      <CheckCircle2 class="w-4 h-4 text-emerald-400 shrink-0" />
      <span>No limiting clinical factors identified. Astronaut cleared within nominal bounds.</span>
    </div>

    <!-- NASA HRP Risk Tags -->
    <div v-if="result.hrp_risk_tags && result.hrp_risk_tags.length > 0" class="pt-3 border-t border-space-border/50">
      <div class="flex items-center gap-1.5 text-xs font-mono text-gray-400 mb-2">
        <Tag class="w-3.5 h-3.5" />
        <span>NASA Human Research Program (HRP) Risk Tags:</span>
      </div>
      <div class="flex flex-wrap gap-2">
        <span
          v-for="tag in result.hrp_risk_tags"
          :key="tag"
          class="px-2.5 py-1 rounded-full text-[11px] font-mono font-semibold bg-space-surfaceLight text-cyan-300 border border-cyan-500/30"
        >
          #{{ tag }}
        </span>
      </div>
    </div>

    <!-- Footer metadata -->
    <div class="pt-3 border-t border-space-border/50 flex items-center justify-between text-[11px] font-mono text-gray-400">
      <span>Evaluation ID: {{ result.id }}</span>
      <span>Timestamp: {{ new Date(result.submitted_at).toLocaleString() }}</span>
    </div>
  </div>
</template>
