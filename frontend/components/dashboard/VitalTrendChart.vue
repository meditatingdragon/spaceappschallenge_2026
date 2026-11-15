<script setup lang="ts">
import { Activity, Heart, Moon, Zap, BarChart3, Radio, Eye } from "lucide-vue-next";
import type { VitalDataPoint } from "~/types/dashboard";
import type { ActigraphyPacket, EstimatedState } from "~/types/telemetryStream";

interface AstronautOption {
  id: string;
  name: string;
  callsign: string;
}

const props = withDefaults(
  defineProps<{
    data: VitalDataPoint[];
    actigraphyPackets?: ActigraphyPacket[];
    astronauts?: AstronautOption[];
    selectedAstronautId?: string | null;
  }>(),
  {
    actigraphyPackets: () => [],
    astronauts: () => [],
    selectedAstronautId: null
  }
);

const emit = defineEmits<{
  (e: "select-astronaut", astronautId: string | null): void;
}>();

const activeMetric = ref<"vitals" | "sleep" | "fatigue" | "actigraphy">("vitals");
const showActigraphyOverlay = ref(true);
const hoveredPoint = ref<VitalDataPoint | null>(null);
const hoveredPacket = ref<ActigraphyPacket | null>(null);

// Chart Dimensions
const svgWidth = 800;
const svgHeight = 260;
const padding = { top: 20, right: 55, bottom: 40, left: 50 };

const chartWidth = svgWidth - padding.left - padding.right;
const chartHeight = svgHeight - padding.top - padding.bottom;

const points = computed(() => props.data);
const packets = computed(() => props.actigraphyPackets || []);

const selectedAstronaut = computed(() => {
  if (!props.selectedAstronautId || !props.astronauts) return null;
  return props.astronauts.find((a) => a.id === props.selectedAstronautId) || null;
});

// X coordinate calculation
const xCoord = (index: number) => {
  if (points.value.length <= 1) return padding.left + chartWidth / 2;
  return padding.left + (index / (points.value.length - 1)) * chartWidth;
};

const packetXCoord = (index: number) => {
  if (packets.value.length <= 1) return padding.left + chartWidth / 2;
  return padding.left + (index / (packets.value.length - 1)) * chartWidth;
};

// Metric Scalers (Primary Axis)
const hrY = (hr: number) => {
  const min = 50;
  const max = 150;
  const clamped = Math.max(min, Math.min(max, hr));
  return padding.top + chartHeight - ((clamped - min) / (max - min)) * chartHeight;
};

const bpY = (bp: number) => {
  const min = 60;
  const max = 180;
  const clamped = Math.max(min, Math.min(max, bp));
  return padding.top + chartHeight - ((clamped - min) / (max - min)) * chartHeight;
};

const sleepY = (sleep: number) => {
  const min = 0;
  const max = 12;
  const clamped = Math.max(min, Math.min(max, sleep));
  return padding.top + chartHeight - ((clamped - min) / (max - min)) * chartHeight;
};

const fatigueY = (score: number) => {
  const min = 0;
  const max = 100;
  const clamped = Math.max(min, Math.min(max, score));
  return padding.top + chartHeight - ((clamped - min) / (max - min)) * chartHeight;
};

// Secondary Scaler: Actigraphy Activity Counts (0 - 500 counts/min)
const activityCountY = (counts: number) => {
  const min = 0;
  const max = 500;
  const clamped = Math.max(min, Math.min(max, counts));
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

// Actigraphy polyline path
const actigraphyActivityPath = computed(() => {
  if (packets.value.length === 0) return "";
  return packets.value.map((p, i) => `${packetXCoord(i)},${activityCountY(p.activity_count)}`).join(" ");
});

// Shaded Epoch Bands
interface EpochBand {
  x: number;
  width: number;
  state: EstimatedState;
  fill: string;
}

const epochBands = computed<EpochBand[]>(() => {
  if (packets.value.length === 0) return [];
  const count = packets.value.length;
  const bandWidth = chartWidth / count;

  return packets.value.map((p, i) => {
    let fill = "transparent";
    if (p.estimated_state === "NREM_SLEEP") {
      fill = "rgba(49, 46, 129, 0.35)"; // deep indigo
    } else if (p.estimated_state === "REM_SLEEP") {
      fill = "rgba(88, 28, 135, 0.35)"; // purple
    } else if (p.estimated_state === "RESTING") {
      fill = "rgba(30, 41, 59, 0.25)";
    }

    return {
      x: padding.left + i * bandWidth,
      width: Math.max(bandWidth, 1),
      state: p.estimated_state,
      fill
    };
  });
});
</script>

<template>
  <div class="bg-space-surface border border-space-border rounded-2xl p-5 shadow-xl space-y-4">
    <!-- Header with astronaut filter and metric switches -->
    <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-3 pb-3 border-b border-space-border">
      <div class="flex items-center gap-2">
        <div class="p-1.5 rounded-lg bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
          <BarChart3 class="w-4 h-4" />
        </div>
        <div>
          <h3 class="text-sm font-semibold text-white flex items-center gap-2 flex-wrap">
            <span>Longitudinal Telemetry Trends</span>
            <span v-if="selectedAstronaut" class="text-xs px-2 py-0.5 rounded-md bg-cyan-500/20 text-cyan-300 border border-cyan-500/30 font-normal font-mono">
              {{ selectedAstronaut.name }} ({{ selectedAstronaut.callsign }})
            </span>
            <span v-else class="text-xs px-2 py-0.5 rounded-md bg-gray-800 text-gray-400 border border-gray-700 font-normal font-mono">
              All Mission Cohort
            </span>
          </h3>
          <p class="text-[11px] font-mono text-gray-400">
            Mission Elapsed Timeline (Days) • Continuous Actigraphy Stream
          </p>
        </div>
      </div>

      <!-- Controls Right: Astronaut Filter & Metric Mode Segmented Groups -->
      <div class="flex flex-wrap items-center gap-2.5">
        <!-- Astronaut Filter Pills (if provided) -->
        <div v-if="astronauts && astronauts.length > 0" class="flex items-center gap-1 bg-space-bg/80 p-1 rounded-xl border border-space-border overflow-x-auto text-xs font-mono">
          <span class="text-[10px] uppercase text-gray-500 font-semibold px-1.5 hidden sm:inline">Focus:</span>
          <button
            type="button"
            class="px-2.5 py-1 rounded-lg transition-colors whitespace-nowrap"
            :class="selectedAstronautId === null ? 'bg-cyan-600 text-white font-semibold shadow-sm' : 'text-gray-400 hover:text-white'"
            @click="emit('select-astronaut', null)"
          >
            All Mission
          </button>
          <button
            v-for="astro in astronauts"
            :key="astro.id"
            type="button"
            class="px-2.5 py-1 rounded-lg transition-colors whitespace-nowrap"
            :class="selectedAstronautId === astro.id ? 'bg-cyan-600 text-white font-semibold shadow-sm' : 'text-gray-400 hover:text-white'"
            @click="emit('select-astronaut', astro.id)"
          >
            {{ astro.callsign }}
          </button>
        </div>

        <!-- Metric Selector Pills -->
        <div class="flex items-center gap-1 bg-space-bg/80 p-1 rounded-xl border border-space-border text-xs font-mono">
          <button
            type="button"
            class="px-2.5 py-1 rounded-lg transition-colors flex items-center gap-1.5"
            :class="activeMetric === 'vitals' ? 'bg-cyan-600 text-white font-semibold shadow-sm' : 'text-gray-400 hover:text-white'"
            @click="activeMetric = 'vitals'"
          >
            <Heart class="w-3.5 h-3.5" /> <span>HR & BP</span>
          </button>

          <button
            type="button"
            class="px-2.5 py-1 rounded-lg transition-colors flex items-center gap-1.5"
            :class="activeMetric === 'sleep' ? 'bg-indigo-600 text-white font-semibold shadow-sm' : 'text-gray-400 hover:text-white'"
            @click="activeMetric = 'sleep'"
          >
            <Moon class="w-3.5 h-3.5" /> <span>Sleep Rest</span>
          </button>

          <button
            type="button"
            class="px-2.5 py-1 rounded-lg transition-colors flex items-center gap-1.5"
            :class="activeMetric === 'fatigue' ? 'bg-purple-600 text-white font-semibold shadow-sm' : 'text-gray-400 hover:text-white'"
            @click="activeMetric = 'fatigue'"
          >
            <Zap class="w-3.5 h-3.5" /> <span>Fatigue</span>
          </button>

          <button
            v-if="packets.length > 0"
            type="button"
            class="px-2.5 py-1 rounded-lg transition-colors flex items-center gap-1.5"
            :class="activeMetric === 'actigraphy' ? 'bg-emerald-600 text-white font-semibold shadow-sm' : 'text-gray-400 hover:text-white'"
            @click="activeMetric = 'actigraphy'"
          >
            <Activity class="w-3.5 h-3.5" /> <span>Actigraphy</span>
          </button>
        </div>
      </div>
    </div>

    <!-- SVG Chart Canvas -->
    <div class="relative w-full overflow-x-auto">
      <svg
        :viewBox="`0 0 ${svgWidth} ${svgHeight}`"
        class="w-full h-auto min-w-[550px] overflow-visible"
      >
        <!-- Shaded Background Epoch Bands (NREM / REM) -->
        <g v-if="packets.length > 0 && showActigraphyOverlay" class="epoch-bands">
          <rect
            v-for="(band, idx) in epochBands"
            :key="`band-${idx}`"
            :x="band.x"
            :y="padding.top"
            :width="band.width"
            :height="chartHeight"
            :fill="band.fill"
            class="transition-opacity duration-300"
          />
        </g>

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

        <!-- Primary Y Axis Guidelines (Left) -->
        <g class="fill-gray-400 font-mono text-[9px]">
          <text :x="padding.left - 8" :y="padding.top + 4" text-anchor="end">
            {{ activeMetric === "vitals" ? "150" : activeMetric === "sleep" ? "12h" : activeMetric === "fatigue" ? "100" : "500" }}
          </text>
          <text :x="padding.left - 8" :y="padding.top + chartHeight / 2 + 4" text-anchor="end">
            {{ activeMetric === "vitals" ? "100" : activeMetric === "sleep" ? "6h" : activeMetric === "fatigue" ? "50" : "250" }}
          </text>
          <text :x="padding.left - 8" :y="padding.top + chartHeight + 4" text-anchor="end">
            {{ activeMetric === "vitals" ? "50" : activeMetric === "sleep" ? "0h" : activeMetric === "fatigue" ? "0" : "0" }}
          </text>
        </g>

        <!-- Secondary Y Axis Labels (Right: Activity Counts 0 - 500) -->
        <g v-if="packets.length > 0" class="fill-emerald-400 font-mono text-[9px]">
          <text :x="svgWidth - padding.right + 8" :y="padding.top + 4" text-anchor="start">500 cpm</text>
          <text :x="svgWidth - padding.right + 8" :y="padding.top + chartHeight / 2 + 4" text-anchor="start">250</text>
          <text :x="svgWidth - padding.right + 8" :y="padding.top + chartHeight + 4" text-anchor="start">0 cpm</text>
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

        <!-- Secondary Axis Overlay: Actigraphy Activity Counts (When packets available) -->
        <g v-if="packets.length > 0 && (activeMetric === 'actigraphy' || showActigraphyOverlay)" class="actigraphy-activity-counts">
          <polyline
            data-testid="actigraphy-activity-line"
            fill="none"
            stroke="#10B981"
            stroke-width="1.8"
            stroke-linecap="round"
            stroke-linejoin="round"
            opacity="0.75"
            :points="actigraphyActivityPath"
          />
          <circle
            v-for="(p, i) in packets"
            :key="`act-${i}`"
            :cx="packetXCoord(i)"
            :cy="activityCountY(p.activity_count)"
            r="3"
            fill="#10B981"
            class="cursor-pointer hover:r-5 transition-all opacity-80"
            @mouseenter="hoveredPacket = p"
            @mouseleave="hoveredPacket = null"
          />
        </g>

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

        <!-- X Axis Labels -->
        <g class="fill-gray-400 font-mono text-[11px]">
          <template v-if="packets.length > 0 && activeMetric === 'actigraphy'">
            <text
              v-for="(p, i) in packets.filter((_, idx) => idx % Math.max(1, Math.floor(packets.length / 5)) === 0)"
              :key="`xp-${i}`"
              :x="packetXCoord(packets.indexOf(p))"
              :y="svgHeight - 12"
              text-anchor="middle"
            >
              MET +{{ p.timestamp_met.toFixed(1) }}h
            </text>
          </template>
          <template v-else>
            <text
              v-for="(p, i) in points"
              :key="`x-${i}`"
              :x="xCoord(i)"
              :y="svgHeight - 12"
              text-anchor="middle"
            >
              Day {{ p.mission_day }}
            </text>
          </template>
        </g>
      </svg>

      <!-- Tooltip Box for Vital Data Point -->
      <div
        v-if="hoveredPoint"
        class="absolute top-2 right-14 bg-space-surfaceLight border border-space-border/80 rounded-lg p-2.5 shadow-xl text-xs font-mono space-y-1 pointer-events-none z-10"
      >
        <div class="text-cyan-400 font-bold">Mission Day {{ hoveredPoint.mission_day }}</div>
        <div class="text-red-400">Heart Rate: {{ hoveredPoint.heart_rate }} bpm</div>
        <div class="text-cyan-300">Blood Pressure: {{ hoveredPoint.systolic_bp }}/{{ hoveredPoint.diastolic_bp }}</div>
        <div class="text-indigo-300">Sleep: {{ hoveredPoint.sleep_hours }} hrs</div>
        <div class="text-purple-300">Fatigue Score: {{ hoveredPoint.fatigue_score }}/100</div>
      </div>

      <!-- Tooltip Box for Actigraphy Packet -->
      <div
        v-if="hoveredPacket"
        class="absolute top-2 right-14 bg-space-surfaceLight border border-emerald-500/50 rounded-lg p-2.5 shadow-xl text-xs font-mono space-y-1 pointer-events-none z-10"
      >
        <div class="text-emerald-400 font-bold">MET +{{ hoveredPacket.timestamp_met.toFixed(1) }}h | {{ hoveredPacket.estimated_state }}</div>
        <div class="text-emerald-300">Activity Count: {{ hoveredPacket.activity_count }} counts/min</div>
        <div v-if="hoveredPacket.heart_rate_bpm" class="text-red-400">Heart Rate: {{ hoveredPacket.heart_rate_bpm }} bpm</div>
        <div v-if="hoveredPacket.heart_rate_variability_ms" class="text-cyan-400">HRV: {{ hoveredPacket.heart_rate_variability_ms }} ms</div>
        <div v-if="hoveredPacket.skin_temperature_celsius" class="text-amber-400">Skin Temp: {{ hoveredPacket.skin_temperature_celsius }} °C</div>
        <div v-if="hoveredPacket.micro_arousal_detected" class="text-red-400 font-bold">⚠ Micro-Arousal Event Detected</div>
      </div>
    </div>

    <!-- Chart Legend & Overlays Toggle -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between text-xs font-mono pt-2 border-t border-space-border/60 text-gray-400 gap-2">
      <div class="flex items-center flex-wrap gap-4">
        <span v-if="activeMetric === 'vitals'" class="flex items-center gap-1.5 text-red-400">
          <span class="w-3 h-0.5 bg-red-500 rounded" /> Heart Rate (bpm)
        </span>
        <span v-if="activeMetric === 'vitals'" class="flex items-center gap-1.5 text-cyan-400">
          <span class="w-3 h-0.5 bg-cyan-400 rounded" /> Systolic BP
        </span>
        <span v-if="activeMetric === 'vitals'" class="flex items-center gap-1.5 text-blue-400">
          <span class="w-3 h-0.5 bg-blue-500 rounded" /> Diastolic BP
        </span>
        <span v-if="activeMetric === 'sleep'" class="flex items-center gap-1.5 text-indigo-400">
          <span class="w-3 h-0.5 bg-indigo-400 rounded" /> Sleep Duration (hrs)
        </span>
        <span v-if="activeMetric === 'fatigue'" class="flex items-center gap-1.5 text-purple-400">
          <span class="w-3 h-0.5 bg-purple-400 rounded" /> Fatigue Score
        </span>
        <span v-if="packets.length > 0" class="flex items-center gap-1.5 text-emerald-400">
          <span class="w-3 h-0.5 bg-emerald-500 rounded" /> Actigraphy (0-500 cpm)
        </span>

        <!-- Epoch Band Legends -->
        <span v-if="packets.length > 0" class="flex items-center gap-1.5 text-indigo-300">
          <span class="w-2.5 h-2.5 bg-indigo-900/60 border border-indigo-500/40 rounded-sm" /> NREM Sleep
        </span>
        <span v-if="packets.length > 0" class="flex items-center gap-1.5 text-purple-300">
          <span class="w-2.5 h-2.5 bg-purple-900/60 border border-purple-500/40 rounded-sm" /> REM Sleep
        </span>
      </div>

      <div class="flex items-center gap-3 text-[10px] text-gray-500">
        <button
          v-if="packets.length > 0"
          type="button"
          class="hover:text-cyan-400 transition-colors flex items-center gap-1"
          @click="showActigraphyOverlay = !showActigraphyOverlay"
        >
          <Eye class="w-3 h-3" />
          {{ showActigraphyOverlay ? 'Hide Bands' : 'Show Bands' }}
        </button>
        <span>Source: ARCHeR Wearable Tri-Axial Bio-telemetry</span>
      </div>
    </div>
  </div>
</template>
