<script setup lang="ts">
import { Activity, Heart, Moon, Zap, BarChart3 } from "lucide-vue-next";
import type { VitalDataPoint } from "~/types/dashboard";

const props = defineProps<{
  data: VitalDataPoint[];
}>();

const activeMetric = ref<"vitals" | "sleep" | "fatigue">("vitals");
const hoveredPoint = ref<VitalDataPoint | null>(null);

// Chart Dimensions
const svgWidth = 800;
const svgHeight = 260;
const padding = { top: 20, right: 30, bottom: 40, left: 50 };

const chartWidth = svgWidth - padding.left - padding.right;
const chartHeight = svgHeight - padding.top - padding.bottom;

const points = computed(() => props.data);

const xCoord = (index: number) => {
  if (points.value.length <= 1) return padding.left + chartWidth / 2;
  return padding.left + (index / (points.value.length - 1)) * chartWidth;
};

// Metric Scalers
const hrY = (hr: number) => {
  // Scale 50 - 150 bpm
  const min = 50;
  const max = 150;
  const clamped = Math.max(min, Math.min(max, hr));
  return padding.top + chartHeight - ((clamped - min) / (max - min)) * chartHeight;
};

const bpY = (bp: number) => {
  // Scale 60 - 180 mmHg
  const min = 60;
  const max = 180;
  const clamped = Math.max(min, Math.min(max, bp));
  return padding.top + chartHeight - ((clamped - min) / (max - min)) * chartHeight;
};

const sleepY = (sleep: number) => {
  // Scale 0 - 12 hours
  const min = 0;
  const max = 12;
  const clamped = Math.max(min, Math.min(max, sleep));
  return padding.top + chartHeight - ((clamped - min) / (max - min)) * chartHeight;
};

const fatigueY = (score: number) => {
  // Scale 0 - 100
  const min = 0;
  const max = 100;
  const clamped = Math.max(min, Math.min(max, score));
  return padding.top + chartHeight - ((clamped - min) / (max - min)) * chartHeight;
};

// Polyline Paths
const hrPath = computed(() => {
  if (points.value.length === 0) return "";
  return points.value.map((p, i) => `${xCoord(i)},${hrY(p.heart_rate)}`).join(" ");
});

const systolicPath = computed(() => {
  if (points.value.length === 0) return "";
  return points.value.map((p, i) => `${xCoord(i)},${bpY(p.systolic_bp)}`).join(" ");
});

const diastolicPath = computed(() => {
  if (points.value.length === 0) return "";
  return points.value.map((p, i) => `${xCoord(i)},${bpY(p.diastolic_bp)}`).join(" ");
});

const sleepPath = computed(() => {
  if (points.value.length === 0) return "";
  return points.value.map((p, i) => `${xCoord(i)},${sleepY(p.sleep_hours)}`).join(" ");
});

const fatiguePath = computed(() => {
  if (points.value.length === 0) return "";
  return points.value.map((p, i) => `${xCoord(i)},${fatigueY(p.fatigue_score)}`).join(" ");
});
</script>

<template>
  <div class="bg-space-surface border border-space-border rounded-2xl p-5 shadow-xl space-y-4">
    <!-- Header with metric switches -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-space-border">
      <div class="flex items-center gap-2">
        <div class="p-1.5 rounded-lg bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
          <BarChart3 class="w-4 h-4" />
        </div>
        <div>
          <h3 class="text-sm font-semibold text-white">Longitudinal Telemetry Trends</h3>
          <p class="text-[11px] font-mono text-gray-400">Mission Elapsed Timeline (Days)</p>
        </div>
      </div>

      <!-- Metric Pills -->
      <div class="flex items-center gap-1.5 bg-space-bg p-1 rounded-xl border border-space-border text-xs font-mono">
        <button
          type="button"
          class="px-2.5 py-1 rounded-lg transition-colors flex items-center gap-1"
          :class="activeMetric === 'vitals' ? 'bg-cyan-600 text-white font-semibold' : 'text-gray-400 hover:text-white'"
          @click="activeMetric = 'vitals'"
        >
          <Heart class="w-3.5 h-3.5" /> HR & BP
        </button>

        <button
          type="button"
          class="px-2.5 py-1 rounded-lg transition-colors flex items-center gap-1"
          :class="activeMetric === 'sleep' ? 'bg-indigo-600 text-white font-semibold' : 'text-gray-400 hover:text-white'"
          @click="activeMetric = 'sleep'"
        >
          <Moon class="w-3.5 h-3.5" /> Sleep Rest
        </button>

        <button
          type="button"
          class="px-2.5 py-1 rounded-lg transition-colors flex items-center gap-1"
          :class="activeMetric === 'fatigue' ? 'bg-purple-600 text-white font-semibold' : 'text-gray-400 hover:text-white'"
          @click="activeMetric = 'fatigue'"
        >
          <Zap class="w-3.5 h-3.5" /> Fatigue Index
        </button>
      </div>
    </div>

    <!-- SVG Chart Canvas -->
    <div class="relative w-full overflow-x-auto">
      <svg
        :viewBox="`0 0 ${svgWidth} ${svgHeight}`"
        class="w-full h-auto min-w-[550px] overflow-visible"
      >
        <!-- Horizontal Grid Lines -->
        <g class="opacity-20 stroke-gray-600">
          <line
            v-for="i in 5"
            :key="i"
            :x1="padding.left"
            :y1="padding.top + ((i - 1) * chartHeight) / 4"
            :x2="svgWidth - padding.right"
            :y2="padding.top + ((i - 1) * chartHeight) / 4"
            stroke-dasharray="4 4"
          />
        </g>

        <!-- Baseline Reference Guideline -->
        <line
          v-if="activeMetric === 'vitals'"
          :x1="padding.left"
          :y1="hrY(65)"
          :x2="svgWidth - padding.right"
          :y2="hrY(65)"
          stroke="#10B981"
          stroke-dasharray="2 4"
          stroke-width="1.5"
          opacity="0.6"
        />

        <!-- Metric 1: Vitals (HR, Systolic, Diastolic) -->
        <g v-if="activeMetric === 'vitals'">
          <!-- Systolic line -->
          <polyline
            fill="none"
            stroke="#06B6D4"
            stroke-width="2.5"
            stroke-linecap="round"
            stroke-linejoin="round"
            :points="systolicPath"
          />
          <!-- Diastolic line -->
          <polyline
            fill="none"
            stroke="#3B82F6"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
            :points="diastolicPath"
          />
          <!-- Heart Rate line -->
          <polyline
            fill="none"
            stroke="#EF4444"
            stroke-width="2.5"
            stroke-linecap="round"
            stroke-linejoin="round"
            :points="hrPath"
          />

          <!-- Data Points -->
          <circle
            v-for="(p, i) in points"
            :key="`hr-${i}`"
            :cx="xCoord(i)"
            :cy="hrY(p.heart_rate)"
            r="4"
            fill="#EF4444"
            class="cursor-pointer hover:r-6 transition-all"
            @mouseenter="hoveredPoint = p"
            @mouseleave="hoveredPoint = null"
          />
        </g>

        <!-- Metric 2: Sleep Hours -->
        <g v-else-if="activeMetric === 'sleep'">
          <polyline
            fill="none"
            stroke="#818CF8"
            stroke-width="3"
            stroke-linecap="round"
            stroke-linejoin="round"
            :points="sleepPath"
          />
          <circle
            v-for="(p, i) in points"
            :key="`sl-${i}`"
            :cx="xCoord(i)"
            :cy="sleepY(p.sleep_hours)"
            r="4.5"
            fill="#818CF8"
            class="cursor-pointer hover:r-6 transition-all"
            @mouseenter="hoveredPoint = p"
            @mouseleave="hoveredPoint = null"
          />
        </g>

        <!-- Metric 3: Fatigue Index -->
        <g v-else-if="activeMetric === 'fatigue'">
          <polyline
            fill="none"
            stroke="#C084FC"
            stroke-width="3"
            stroke-linecap="round"
            stroke-linejoin="round"
            :points="fatiguePath"
          />
          <circle
            v-for="(p, i) in points"
            :key="`ft-${i}`"
            :cx="xCoord(i)"
            :cy="fatigueY(p.fatigue_score)"
            r="4.5"
            fill="#C084FC"
            class="cursor-pointer hover:r-6 transition-all"
            @mouseenter="hoveredPoint = p"
            @mouseleave="hoveredPoint = null"
          />
        </g>

        <!-- X Axis Labels (Days) -->
        <g class="fill-gray-400 font-mono text-[11px]">
          <text
            v-for="(p, i) in points"
            :key="`x-${i}`"
            :x="xCoord(i)"
            :y="svgHeight - 12"
            text-anchor="middle"
          >
            Day {{ p.mission_day }}
          </text>
        </g>
      </svg>

      <!-- Tooltip Box -->
      <div
        v-if="hoveredPoint"
        class="absolute top-2 right-4 bg-space-surfaceLight border border-space-border/80 rounded-lg p-2.5 shadow-xl text-xs font-mono space-y-1 pointer-events-none"
      >
        <div class="text-cyan-400 font-bold">Mission Day {{ hoveredPoint.mission_day }}</div>
        <div class="text-red-400">Heart Rate: {{ hoveredPoint.heart_rate }} bpm</div>
        <div class="text-cyan-300">Blood Pressure: {{ hoveredPoint.systolic_bp }}/{{ hoveredPoint.diastolic_bp }}</div>
        <div class="text-indigo-300">Sleep: {{ hoveredPoint.sleep_hours }} hrs</div>
        <div class="text-purple-300">Fatigue Score: {{ hoveredPoint.fatigue_score }}/100</div>
      </div>
    </div>

    <!-- Chart Legend -->
    <div class="flex items-center justify-between text-xs font-mono pt-2 border-t border-space-border/60 text-gray-400">
      <div class="flex items-center gap-4">
        <span v-if="activeMetric === 'vitals'" class="flex items-center gap-1.5 text-red-400">
          <span class="w-3 h-0.5 bg-red-500 rounded" /> Heart Rate (bpm)
        </span>
        <span v-if="activeMetric === 'vitals'" class="flex items-center gap-1.5 text-cyan-400">
          <span class="w-3 h-0.5 bg-cyan-400 rounded" /> Systolic BP (mmHg)
        </span>
        <span v-if="activeMetric === 'vitals'" class="flex items-center gap-1.5 text-blue-400">
          <span class="w-3 h-0.5 bg-blue-500 rounded" /> Diastolic BP (mmHg)
        </span>
        <span v-if="activeMetric === 'sleep'" class="flex items-center gap-1.5 text-indigo-400">
          <span class="w-3 h-0.5 bg-indigo-400 rounded" /> Sleep Duration (hrs)
        </span>
        <span v-if="activeMetric === 'fatigue'" class="flex items-center gap-1.5 text-purple-400">
          <span class="w-3 h-0.5 bg-purple-400 rounded" /> Cognitive Fatigue (0 - 100)
        </span>
      </div>

      <div class="text-[10px] text-gray-500">
        Source: Bio-telemetry downlink stream
      </div>
    </div>
  </div>
</template>
