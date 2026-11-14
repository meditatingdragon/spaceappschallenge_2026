<script setup lang="ts">
import { Zap, RotateCcw, CheckCircle2 } from "lucide-vue-next";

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

const maxTrials = 3;

const averageTime = computed(() => {
  if (trials.value.length === 0) return null;
  const sum = trials.value.reduce((acc, t) => acc + t, 0);
  return Math.round(sum / trials.value.length);
});

const startTest = () => {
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
      <span v-if="trials.length > 0" class="text-gray-400">
        Trial {{ trials.length }}/{{ maxTrials }}
      </span>
    </div>

    <!-- Interactive Tap Screen -->
    <div
      class="h-44 rounded-xl flex flex-col items-center justify-center p-6 text-center select-none cursor-pointer transition-all border shadow-inner relative overflow-hidden"
      :class="[
        state === 'IDLE' ? 'bg-space-bg border-space-border hover:border-cyan-500/50' : '',
        state === 'WAITING' ? 'bg-red-950/40 border-red-500/50 cursor-wait' : '',
        state === 'READY' ? 'bg-emerald-500 text-gray-950 border-emerald-400 font-bold scale-[1.01]' : '',
        state === 'FALSE_START' ? 'bg-red-900 border-red-500 text-white' : '',
        state === 'COMPLETED' ? 'bg-cyan-950/40 border-cyan-500/50' : ''
      ]"
      @click="handleScreenTap"
    >
      <!-- State: IDLE -->
      <div v-if="state === 'IDLE'" class="space-y-2">
        <p class="text-sm font-semibold text-gray-200">
          Click "Begin Reaction Test" to measure psychomotor latency
        </p>
        <p class="text-xs text-gray-500">
          Screen turns red. Tap as fast as possible when it flashes GREEN.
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
          False Start! Tapped too early.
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
      <div v-else-if="state === 'COMPLETED'" class="space-y-2">
        <CheckCircle2 class="w-8 h-8 text-emerald-400 mx-auto" />
        <div class="text-lg font-bold font-mono text-cyan-300">
          Avg Reaction: {{ averageTime }} ms
        </div>
        <div class="flex items-center justify-center gap-2 text-xs font-mono text-gray-400">
          <span v-for="(t, i) in trials" :key="i">T{{ i + 1 }}: {{ t }}ms</span>
        </div>
      </div>
    </div>

    <!-- Controls -->
    <div class="flex items-center justify-between text-xs">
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
        class="flex items-center gap-1.5 text-gray-400 hover:text-white transition-colors"
        @click="resetTest"
      >
        <RotateCcw class="w-3.5 h-3.5" /> Reset Test
      </button>

      <div v-if="modelValue !== null" class="font-mono text-gray-300">
        Logged: <span class="text-cyan-400 font-bold">{{ modelValue }} ms</span>
      </div>
    </div>
  </div>
</template>
