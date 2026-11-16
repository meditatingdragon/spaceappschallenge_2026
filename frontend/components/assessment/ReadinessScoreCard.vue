<script setup lang="ts">
import {
  ShieldCheck,
  AlertTriangle,
  XCircle,
  Tag,
  CheckCircle2,
  Activity,
  Sparkles,
  Moon,
  Sun,
  Coffee,
  ShieldAlert,
  Zap,
  HeartPulse
} from "lucide-vue-next";
import type { AssessmentResult } from "~/types/assessment";
import TelemetryBadge from "~/components/layout/TelemetryBadge.vue";

const props = defineProps<{
  result: AssessmentResult;
}>();

const isNonNominal = computed(() => {
  const s = props.result.status?.toUpperCase();
  return (
    s === "NOT_READY" ||
    s === "CAUTION" ||
    s === "ADVISORY" ||
    s === "CRITICAL" ||
    props.result.score < 80
  );
});

const effectiveRecommendations = computed<string[]>(() => {
  // 1. Return backend-generated recommendations if available
  if (props.result.recommendations && props.result.recommendations.length > 0) {
    return props.result.recommendations;
  }
  if (
    props.result.metrics?.recommendations &&
    Array.isArray(props.result.metrics.recommendations) &&
    props.result.metrics.recommendations.length > 0
  ) {
    return props.result.metrics.recommendations;
  }

  // 2. Client-side fallback generation for Fatigue assessments
  if (props.result.assessment_type === "FATIGUE") {
    if (isNonNominal.value) {
      const recs: string[] = [];
      const factors = (props.result.limiting_factors || []).join(" ").toLowerCase();

      if (
        factors.includes("sleep debt") ||
        factors.includes("fragmentation") ||
        factors.includes("efficiency")
      ) {
        recs.push(
          "Schedule a priority 90-minute sleep extension or 45-minute tactical recovery nap in Crew Sleep Quarters."
        );
        recs.push(
          "Enforce full acoustic dampening and 100% light-blocked sleep quarters enclosure to facilitate restorative slow-wave delta sleep."
        );
      }

      if (
        factors.includes("restlessness") ||
        factors.includes("restfulness") ||
        factors.includes("quality")
      ) {
        recs.push(
          "Verify Crew Sleep Quarters ECLSS climate parameters (target: 19°C – 21°C, relative humidity 40% – 50%) to reduce microgravity restlessness."
        );
      }

      if (
        factors.includes("latency") ||
        factors.includes("vigilance") ||
        factors.includes("cognitive")
      ) {
        recs.push(
          "Operational Task Restriction: Stand down from high-consequence flight activities (EVA prep, manual docking, robotic arm operation) until PVT latency recovers to <350 ms."
        );
        recs.push(
          "Implement mandatory cross-crew dual verification for all technical checklists and telemetry configurations."
        );
      }

      if (factors.includes("fatigue") || factors.includes("strain")) {
        recs.push(
          "Tactical Alertness Management: If active duty is unavoidable, administer 100–200 mg tactical caffeine with a strict 6-hour pre-sleep washout window."
        );
      }

      recs.push(
        "Expose eyes to 30 minutes of 460–480 nm blue-enriched light therapy (1,000 lux) upon waking to accelerate melatonin suppression and circadian alignment."
      );
      recs.push(
        "Maintain minimum 2.5 L daily microgravity electrolyte fluid intake to mitigate cephalic fluid shift fatigue."
      );

      return recs;
    } else {
      return [
        "Readiness nominal. Maintain current sleep hygiene and scheduled circadian rest intervals.",
        "Continue regular baseline hydration and scheduled cardiovascular countermeasure workouts."
      ];
    }
  }

  return [];
});

const getRecIcon = (rec: string) => {
  const text = rec.toLowerCase();
  if (text.includes("sleep") || text.includes("nap") || text.includes("quarters")) return Moon;
  if (text.includes("light") || text.includes("melatonin") || text.includes("waking")) return Sun;
  if (text.includes("caffeine") || text.includes("alertness")) return Coffee;
  if (
    text.includes("restriction") ||
    text.includes("stand down") ||
    text.includes("verification")
  )
    return ShieldAlert;
  if (text.includes("latency") || text.includes("vigilance") || text.includes("pvt")) return Zap;
  if (text.includes("hydration") || text.includes("fluid")) return HeartPulse;
  return Sparkles;
};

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

    <!-- Clinical Recommendations & Fatigue Countermeasures -->
    <div
      v-if="effectiveRecommendations.length > 0"
      class="pt-3 border-t border-space-border/50 space-y-3"
    >
      <div class="flex items-center justify-between">
        <h4 class="text-xs font-mono uppercase tracking-wider text-purple-300 font-semibold flex items-center gap-1.5">
          <Sparkles class="w-4 h-4 text-purple-400" />
          NASA Fatigue Countermeasures & Clinical Recommendations:
        </h4>
        <span
          v-if="isNonNominal"
          class="px-2 py-0.5 rounded text-[10px] font-mono font-semibold bg-amber-950/80 border border-amber-500/60 text-amber-300"
        >
          Action Required
        </span>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-2.5">
        <div
          v-for="(rec, idx) in effectiveRecommendations"
          :key="idx"
          class="p-3 rounded-xl bg-space-bg/70 border border-space-border/80 flex items-start gap-2.5 transition-all hover:border-purple-500/40"
        >
          <div class="p-1.5 rounded-lg bg-purple-500/10 text-purple-400 border border-purple-500/20 shrink-0 mt-0.5">
            <component :is="getRecIcon(rec)" class="w-4 h-4" />
          </div>
          <div class="text-xs text-gray-200 leading-relaxed">
            {{ rec }}
          </div>
        </div>
      </div>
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
