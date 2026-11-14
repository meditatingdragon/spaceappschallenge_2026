<script setup lang="ts">
import { Play, Pause, RotateCcw, Volume2 } from "lucide-vue-next";

const props = withDefaults(
  defineProps<{
    durationSeconds: number;
    autoStart?: boolean;
  }>(),
  {
    autoStart: false
  }
);

const emit = defineEmits<{
  (e: "complete"): void;
}>();

const remainingSeconds = ref(props.durationSeconds);
const isRunning = ref(false);
const hasCompleted = ref(false);

let timerInterval: any = null;

const formattedTime = computed(() => {
  const mins = Math.floor(remainingSeconds.value / 60);
  const secs = remainingSeconds.value % 60;
  return `${mins.toString().padStart(2, "0")}:${secs.toString().padStart(2, "0")}`;
});

const progressPercent = computed(() => {
  if (props.durationSeconds <= 0) return 100;
  return Math.min(100, Math.max(0, ((props.durationSeconds - remainingSeconds.value) / props.durationSeconds) * 100));
});

// SVG ring math: radius = 42, circumference = 2 * PI * 42 ~= 263.89
const radius = 42;
const circumference = 2 * Math.PI * radius;
const strokeDashoffset = computed(() => {
  const fraction = (props.durationSeconds - remainingSeconds.value) / props.durationSeconds;
  return circumference * (1 - fraction);
});

// Synthesized 2-tone chime: 880 Hz (120ms) -> 1175 Hz (200ms)
const playChime = () => {
  if (typeof window === "undefined") return;
  try {
    const AudioContextClass = window.AudioContext || (window as any).webkitAudioContext;
    if (!AudioContextClass) return;
    const ctx = new AudioContextClass();

    const now = ctx.currentTime;

    // Tone 1: 880 Hz sine wave
    const osc1 = ctx.createOscillator();
    const gain1 = ctx.createGain();
    osc1.type = "sine";
    osc1.frequency.setValueAtTime(880, now);
    gain1.gain.setValueAtTime(0.2, now);
    gain1.gain.exponentialRampToValueAtTime(0.001, now + 0.12);
    osc1.connect(gain1);
    gain1.connect(ctx.destination);
    osc1.start(now);
    osc1.stop(now + 0.12);

    // Tone 2: 1175 Hz sine wave
    const osc2 = ctx.createOscillator();
    const gain2 = ctx.createGain();
    osc2.type = "sine";
    osc2.frequency.setValueAtTime(1175, now + 0.13);
    gain2.gain.setValueAtTime(0.25, now + 0.13);
    gain2.gain.exponentialRampToValueAtTime(0.001, now + 0.33);
    osc2.connect(gain2);
    gain2.connect(ctx.destination);
    osc2.start(now + 0.13);
    osc2.stop(now + 0.33);
  } catch (err) {
    console.warn("Could not play audio chime:", err);
  }
};

const tick = () => {
  if (remainingSeconds.value > 1) {
    remainingSeconds.value -= 1;
  } else {
    remainingSeconds.value = 0;
    isRunning.value = false;
    hasCompleted.value = true;
    clearInterval(timerInterval);
    timerInterval = null;
    playChime();
    emit("complete");
  }
};

const startTimer = () => {
  if (isRunning.value) return;
  if (remainingSeconds.value <= 0) {
    remainingSeconds.value = props.durationSeconds;
    hasCompleted.value = false;
  }
  isRunning.value = true;
  timerInterval = setInterval(tick, 1000);
};

const pauseTimer = () => {
  isRunning.value = false;
  if (timerInterval) {
    clearInterval(timerInterval);
    timerInterval = null;
  }
};

const resetTimer = () => {
  pauseTimer();
  remainingSeconds.value = props.durationSeconds;
  hasCompleted.value = false;
};

watch(
  () => props.durationSeconds,
  (newDuration) => {
    resetTimer();
    remainingSeconds.value = newDuration;
  }
);

onMounted(() => {
  remainingSeconds.value = props.durationSeconds;
  if (props.autoStart) {
    startTimer();
  }
});

onUnmounted(() => {
  if (timerInterval) {
    clearInterval(timerInterval);
  }
});
</script>

<template>
  <div class="flex flex-col items-center justify-center p-4 rounded-xl bg-space-bg/90 border border-cyan-500/30 space-y-3">
    <!-- Circular Progress Graphic -->
    <div class="relative w-32 h-32 flex items-center justify-center">
      <svg class="w-full h-full -rotate-90" viewBox="0 0 100 100">
        <!-- Background Track -->
        <circle
          cx="50"
          cy="50"
          :r="radius"
          class="stroke-slate-800"
          stroke-width="8"
          fill="none"
        />
        <!-- Progress Ring -->
        <circle
          cx="50"
          cy="50"
          :r="radius"
          class="transition-all duration-500 stroke-cyan-400"
          :class="hasCompleted ? 'stroke-emerald-400' : isRunning ? 'stroke-cyan-400' : 'stroke-amber-400'"
          stroke-width="8"
          stroke-linecap="round"
          fill="none"
          :stroke-dasharray="circumference"
          :stroke-dashoffset="strokeDashoffset"
        />
      </svg>

      <!-- Center Digital Monospace Display -->
      <div class="absolute inset-0 flex flex-col items-center justify-center text-center">
        <span
          class="text-2xl font-mono font-bold tracking-tight"
          :class="hasCompleted ? 'text-emerald-400' : 'text-white'"
        >
          {{ formattedTime }}
        </span>
        <span class="text-[10px] font-mono uppercase text-gray-400">
          {{ hasCompleted ? "Completed" : isRunning ? "Running" : "Paused" }}
        </span>
      </div>
    </div>

    <!-- Controls -->
    <div class="flex items-center gap-2">
      <button
        v-if="!isRunning"
        type="button"
        class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-mono font-semibold shadow-md shadow-cyan-600/20 transition-all"
        @click="startTimer"
      >
        <Play class="w-3.5 h-3.5 fill-current" />
        <span>{{ remainingSeconds < durationSeconds && remainingSeconds > 0 ? "Resume" : "Start" }}</span>
      </button>

      <button
        v-else
        type="button"
        class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-amber-600 hover:bg-amber-500 text-white text-xs font-mono font-semibold shadow-md shadow-amber-600/20 transition-all"
        @click="pauseTimer"
      >
        <Pause class="w-3.5 h-3.5 fill-current" />
        <span>Pause</span>
      </button>

      <button
        type="button"
        class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-space-surface hover:bg-space-surfaceLight text-gray-300 border border-space-border text-xs font-mono transition-all"
        @click="resetTimer"
      >
        <RotateCcw class="w-3.5 h-3.5" />
        <span>Reset</span>
      </button>

      <!-- Test Sound Button -->
      <button
        type="button"
        class="p-1.5 rounded-lg bg-space-surface hover:bg-space-surfaceLight text-gray-400 hover:text-cyan-400 border border-space-border transition-colors"
        title="Test Chime Sound"
        @click="playChime"
      >
        <Volume2 class="w-3.5 h-3.5" />
      </button>
    </div>
  </div>
</template>
