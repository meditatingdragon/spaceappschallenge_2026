<script setup lang="ts">
import { Zap, RotateCcw, CheckCircle2, AlertTriangle, AlertOctagon, AlertCircle, Edit2, Check } from "lucide-vue-next";

const props = defineProps<{
  modelValue: number | null;
}>();

const emit = defineEmits<{
  (e: "update:modelValue", value: number): void;
}>();

type TestState = "IDLE" | "WAITING" | "READY" | "FALSE_START" | "COMPLETED";

const state = ref<TestState>("IDLE");
const trials = ref<number[]>([]);
const currentTrialIndex = ref(0);
const startTime = ref<number>(0);
const timerTimeout = ref<any>(null);
const isManualEditing = ref(false);
const manualInputVal = ref<number | null>(null);

const maxTrials = 3;

const averageTime = computed(() => {
  if (trials.value.length === 0) return null;
  const sum = trials.value.reduce((acc, t) => acc + t, 0);
  return Math.round(sum / trials.value.length);
});

const latencyFeedback = computed(() => {
  const ms = averageTime.value ?? props.modelValue;
  if (ms === null || ms === undefined) return null;

  if (ms < 400) {
    return {
      tier: "NOMINAL",
      label: "Nominal Response",
      detail: "Restorative range (NASA ~250 ms benchmark)",
      badgeClass: "bg-emerald-950/80 border-emerald-500/60 text-emerald-300",
      textClass: "text-emerald-400",
      bgClass: "bg-emerald-950/30 border-emerald-500/50",
      isValid: true
    };
  }
  if (ms <= 1000) {
    return {
      tier: "CAUTION",
      label: "Mild Latency Degradation",
      detail: "Cognitive slowing detected (fatigue penalty applied)",
      badgeClass: "bg-amber-950/80 border-amber-500/60 text-amber-300",
      textClass: "text-amber-400",
      bgClass: "bg-amber-950/30 border-amber-500/50",
      isValid: true
    };
  }
  if (ms <= 2000) {
    return {
      tier: "WARNING",
      label: "Severe Cognitive Latency",
      detail: "Elevated lapse vulnerability near operational limit",
      badgeClass: "bg-orange-950/80 border-orange-500/60 text-orange-300",
      textClass: "text-orange-400",
      bgClass: "bg-orange-950/30 border-orange-500/50",
      isValid: true
    };
  }
  return {
    tier: "INVALID",
    label: "Trial Timeout Window Exceeded (>2,000 ms)",
    detail: "Exceeds valid physiological PVT window (interruption, distraction, or severe lapse). Retest required.",
    badgeClass: "bg-red-950/90 border-red-500/80 text-red-200",
    textClass: "text-red-400",
    bgClass: "bg-red-950/50 border-red-500/70",
    isValid: false
  };
});

const startTest = () => {
  isManualEditing.value = false;
  trials.value = [];
  currentTrialIndex.value = 1;
  runTrial();
};

const runTrial = () => {
  state.value = "WAITING";
  // Random delay between 1500ms and 4000ms
  const delay = Math.floor(Math.random() * 2500) + 1500;
  timerTimeout.value = setTimeout(() => {
    state.value = "READY";
    startTime.value = performance.now();
  }, delay);
};

const handleScreenTap = () => {
  if (state.value === "WAITING") {
    // False start!
    clearTimeout(timerTimeout.value);
    state.value = "FALSE_START";
  } else if (state.value === "READY") {
    const elapsed = Math.round(performance.now() - startTime.value);
    trials.value.push(elapsed);

    if (trials.value.length >= maxTrials) {
      state.value = "COMPLETED";
      if (averageTime.value !== null) {
        emit("update:modelValue", averageTime.value);
      }
    } else {
      currentTrialIndex.value++;
      runTrial();
    }
  }
};

const resetTest = () => {
  clearTimeout(timerTimeout.value);
  state.value = "IDLE";
  trials.value = [];
  currentTrialIndex.value = 0;
  isManualEditing.value = false;
};

const toggleManualEdit = () => {
  isManualEditing.value = !isManualEditing.value;
  if (isManualEditing.value) {
    manualInputVal.value = props.modelValue ?? 250;
  }
};

const applyManualValue = () => {
  if (manualInputVal.value !== null && !isNaN(manualInputVal.value)) {
    emit("update:modelValue", Math.round(manualInputVal.value));
    isManualEditing.value = false;
  }
};

const resetToBenchmark = () => {
  emit("update:modelValue", 250);
  resetTest();
};

onUnmounted(() => {
  if (timerTimeout.value) clearTimeout(timerTimeout.value);
});
</script>

<template>
  <div class="space-y-3">
    <div class="flex items-center justify-between text-xs font-mono text-gray-300">
      <span class="flex items-center gap-1.5 font-semibold text-cyan-400">
        <Zap class="w-4 h-4" />
        Cognitive Reaction Latency Test
      </span>
      <div class="flex items-center gap-2">
        <span
          v-if="latencyFeedback && !latencyFeedback.isValid"
          class="px-2 py-0.5 rounded text-[10px] font-semibold bg-red-950/80 border border-red-500/70 text-red-300"
        >
          Invalid: > 2,000 ms
        </span>
        <span v-if="trials.length > 0" class="text-gray-400">
          Trial {{ trials.length }}/{{ maxTrials }}
        </span>
      </div>
    </div>

    <!-- Interactive Tap Screen -->
    <div
      class="min-h-44 rounded-xl flex flex-col items-center justify-center p-6 text-center select-none cursor-pointer transition-all border shadow-inner relative overflow-hidden"
      :class="[
        state === 'IDLE' ? 'bg-space-bg border-space-border hover:border-cyan-500/50' : '',
        state === 'WAITING' ? 'bg-red-950/40 border-red-500/50 cursor-wait' : '',
        state === 'READY' ? 'bg-emerald-500 text-gray-950 border-emerald-400 font-bold scale-[1.01]' : '',
        state === 'FALSE_START' ? 'bg-red-900 border-red-500 text-white' : '',
        state === 'COMPLETED' ? (latencyFeedback?.bgClass || 'bg-cyan-950/40 border-cyan-500/50') : ''
      ]"
      @click="handleScreenTap"
    >
      <!-- State: IDLE -->
      <div v-if="state === 'IDLE'" class="space-y-2">
        <p class="text-sm font-semibold text-gray-200">
          Click "Begin Reaction Test" to measure psychomotor latency
        </p>
        <p class="text-xs text-gray-400">
          Screen turns red. Tap as fast as possible when it flashes GREEN.
        </p>
        <p class="text-[11px] font-mono text-cyan-400/80">
          Standard NASA PVT benchmark: 200 – 350 ms (max valid window: 2,000 ms)
        </p>
      </div>

      <!-- State: WAITING -->
      <div v-else-if="state === 'WAITING'" class="space-y-1">
        <div class="h-3 w-3 rounded-full bg-red-500 animate-ping mx-auto mb-2" />
        <p class="text-sm font-mono font-semibold text-red-300">
          WAIT FOR GREEN...
        </p>
        <p class="text-[11px] font-mono text-red-400">
          Trial {{ currentTrialIndex }} of {{ maxTrials }}
        </p>
      </div>

      <!-- State: READY -->
      <div v-else-if="state === 'READY'" class="space-y-1">
        <p class="text-2xl font-black tracking-wider uppercase text-gray-950 animate-bounce">
          TAP NOW!
        </p>
      </div>

      <!-- State: FALSE START -->
      <div v-else-if="state === 'FALSE_START'" class="space-y-2">
        <p class="text-sm font-bold text-red-200">
          False Start! Tapped too early. (&lt;100 ms anticipation)
        </p>
        <button
          type="button"
          class="px-3 py-1 rounded bg-red-700 hover:bg-red-600 text-xs font-semibold text-white"
          @click.stop="runTrial"
        >
          Retry Trial
        </button>
      </div>

      <!-- State: COMPLETED -->
      <div v-else-if="state === 'COMPLETED'" class="space-y-2.5">
        <!-- Nominal / Valid Tier Icon -->
        <template v-if="latencyFeedback?.isValid">
          <CheckCircle2 v-if="latencyFeedback.tier === 'NOMINAL'" class="w-8 h-8 text-emerald-400 mx-auto" />
          <AlertTriangle v-else-if="latencyFeedback.tier === 'CAUTION'" class="w-8 h-8 text-amber-400 mx-auto" />
          <AlertOctagon v-else class="w-8 h-8 text-orange-400 mx-auto" />

          <div class="text-xl font-bold font-mono" :class="latencyFeedback.textClass">
            Avg Reaction: {{ averageTime }} ms
          </div>

          <div
            class="inline-flex items-center gap-1.5 px-3 py-0.5 rounded-full text-xs font-mono border"
            :class="latencyFeedback.badgeClass"
          >
            {{ latencyFeedback.label }}
          </div>

          <p class="text-xs text-gray-400 max-w-sm mx-auto">
            {{ latencyFeedback.detail }}
          </p>
        </template>

        <!-- Invalid / Out of Bounds (>2,000 ms) -->
        <template v-else>
          <AlertCircle class="w-8 h-8 text-red-400 mx-auto animate-pulse" />

          <div class="text-xl font-bold font-mono text-red-400">
            Avg Reaction: {{ averageTime }} ms
          </div>

          <div
            class="inline-flex items-center gap-1.5 px-3 py-0.5 rounded-full text-xs font-mono border"
            :class="latencyFeedback?.badgeClass"
          >
            Trial Timeout Window Exceeded (&gt;2,000 ms)
          </div>

          <p class="text-xs text-red-300 max-w-md mx-auto leading-relaxed">
            Reaction latency exceeds the valid 2,000 ms NASA PVT window. Responses above 2,000 ms represent a trial timeout, distraction, or severe lapse and cannot be submitted.
          </p>

          <div class="pt-1">
            <button
              type="button"
              class="px-3 py-1.5 rounded-lg bg-red-600 hover:bg-red-500 text-white text-xs font-semibold shadow transition-colors inline-flex items-center gap-1.5"
              @click.stop="startTest"
            >
              <RotateCcw class="w-3.5 h-3.5" />
              Retake Reaction Test
            </button>
          </div>
        </template>

        <div class="flex items-center justify-center gap-2.5 text-xs font-mono text-gray-400 pt-1 border-t border-space-border/40">
          <span
            v-for="(t, i) in trials"
            :key="i"
            :class="t > 2000 ? 'text-red-400 font-bold' : t > 400 ? 'text-amber-400' : 'text-emerald-400'"
          >
            T{{ i + 1 }}: {{ t }}ms
          </span>
        </div>
      </div>
    </div>

    <!-- Controls -->
    <div class="flex flex-wrap items-center justify-between gap-3 text-xs pt-1">
      <div class="flex items-center gap-2">
        <button
          v-if="state === 'IDLE'"
          type="button"
          class="px-4 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white font-semibold transition-colors shadow"
          @click="startTest"
        >
          Begin Reaction Test
        </button>

        <button
          v-else
          type="button"
          class="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-space-bg hover:bg-space-surface border border-space-border text-gray-300 hover:text-white transition-colors"
          @click="resetTest"
        >
          <RotateCcw class="w-3.5 h-3.5" /> Reset Test
        </button>

        <button
          v-if="modelValue !== null && modelValue > 2000"
          type="button"
          class="px-2.5 py-1.5 rounded-lg bg-red-950/60 hover:bg-red-900 border border-red-500/40 text-red-200 text-xs font-mono transition-colors"
          title="Reset to nominal 250 ms benchmark"
          @click="resetToBenchmark"
        >
          Reset to 250 ms
        </button>
      </div>

      <div class="flex items-center gap-3">
        <!-- Manual Value Editor -->
        <div v-if="isManualEditing" class="flex items-center gap-1.5">
          <input
            v-model.number="manualInputVal"
            type="number"
            min="100"
            max="2000"
            step="10"
            class="w-24 bg-space-bg border border-cyan-500/60 rounded px-2 py-1 text-xs text-white font-mono focus:outline-none focus:border-cyan-400"
            placeholder="ms"
            @keyup.enter="applyManualValue"
          />
          <button
            type="button"
            class="p-1 rounded bg-cyan-600 hover:bg-cyan-500 text-white"
            title="Save value"
            @click="applyManualValue"
          >
            <Check class="w-3.5 h-3.5" />
          </button>
          <button
            type="button"
            class="p-1 rounded text-gray-400 hover:text-white"
            title="Cancel"
            @click="isManualEditing = false"
          >
            &times;
          </button>
        </div>

        <div v-else-if="modelValue !== null" class="flex items-center gap-2 font-mono text-gray-300">
          <span class="text-gray-400">Logged:</span>
          <span
            class="font-bold"
            :class="[
              modelValue > 2000 ? 'text-red-400' :
              modelValue > 400 ? 'text-amber-400' :
              'text-cyan-400'
            ]"
          >
            {{ modelValue }} ms
          </span>
          <button
            type="button"
            class="p-1 text-gray-400 hover:text-cyan-300 transition-colors"
            title="Override or calibrate manually"
            @click="toggleManualEdit"
          >
            <Edit2 class="w-3 h-3" />
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
