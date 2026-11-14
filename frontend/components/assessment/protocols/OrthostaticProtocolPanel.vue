<script setup lang="ts">
import { Activity, HelpCircle, AlertTriangle, ArrowUpRight, ArrowDownRight } from "lucide-vue-next";
import type { SecondaryOrthostaticVitals } from "~/types/assessment";

const props = withDefaults(
  defineProps<{
    modelValue?: SecondaryOrthostaticVitals;
  }>(),
  {
    modelValue: () => ({
      supine_systolic_bp: 118,
      supine_diastolic_bp: 78,
      supine_heart_rate: 64,
      standing_systolic_bp: 112,
      standing_diastolic_bp: 76,
      standing_heart_rate: 74,
      delta_heart_rate: 10,
      delta_systolic_bp: 6
    })
  }
);

const emit = defineEmits<{
  (e: "update:modelValue", val: SecondaryOrthostaticVitals): void;
  (e: "openGuidance", vitalType: string): void;
}>();

const localValues = reactive<SecondaryOrthostaticVitals>({
  supine_systolic_bp: props.modelValue?.supine_systolic_bp ?? 118,
  supine_diastolic_bp: props.modelValue?.supine_diastolic_bp ?? 78,
  supine_heart_rate: props.modelValue?.supine_heart_rate ?? 64,
  standing_systolic_bp: props.modelValue?.standing_systolic_bp ?? 112,
  standing_diastolic_bp: props.modelValue?.standing_diastolic_bp ?? 76,
  standing_heart_rate: props.modelValue?.standing_heart_rate ?? 74,
  delta_heart_rate: props.modelValue?.delta_heart_rate ?? 10,
  delta_systolic_bp: props.modelValue?.delta_systolic_bp ?? 6
});

watch(
  () => props.modelValue,
  (newVal) => {
    if (newVal) {
      localValues.supine_systolic_bp = newVal.supine_systolic_bp;
      localValues.supine_diastolic_bp = newVal.supine_diastolic_bp;
      localValues.supine_heart_rate = newVal.supine_heart_rate;
      localValues.standing_systolic_bp = newVal.standing_systolic_bp;
      localValues.standing_diastolic_bp = newVal.standing_diastolic_bp;
      localValues.standing_heart_rate = newVal.standing_heart_rate;
      recomputeDeltas();
    }
  },
  { deep: true }
);

const deltaHR = computed(() => {
  return (localValues.standing_heart_rate || 0) - (localValues.supine_heart_rate || 0);
});

const deltaSBP = computed(() => {
  return (localValues.supine_systolic_bp || 0) - (localValues.standing_systolic_bp || 0);
});

const isPOTS = computed(() => deltaHR.value >= 30);
const isOrthoHypotension = computed(() => deltaSBP.value >= 20);

const recomputeDeltas = () => {
  localValues.delta_heart_rate = deltaHR.value;
  localValues.delta_systolic_bp = deltaSBP.value;
  emit("update:modelValue", { ...localValues });
};

onMounted(() => {
  recomputeDeltas();
});
</script>

<template>
  <div
    class="rounded-xl border p-4 transition-all space-y-4"
    :class="
      isPOTS || isOrthoHypotension
        ? 'bg-amber-950/20 border-amber-500/50 shadow-md shadow-amber-950/20'
        : 'bg-space-bg/80 border-cyan-500/30'
    "
  >
    <!-- Header -->
    <div class="flex items-center justify-between border-b border-space-border/60 pb-3">
      <div class="flex items-center gap-2.5">
        <div
          class="p-2 rounded-lg"
          :class="isPOTS || isOrthoHypotension ? 'bg-amber-500/20 text-amber-300' : 'bg-cyan-500/20 text-cyan-300'"
        >
          <Activity class="w-5 h-5" />
        </div>
        <div>
          <h4 class="text-sm font-semibold text-white flex items-center gap-2">
            Orthostatic Stand Test Protocol
            <span
              v-if="isPOTS"
              class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-red-500/20 text-red-300 border border-red-500/40 uppercase"
            >
              Postural Tachycardia (&Delta;HR &ge; 30)
            </span>
            <span
              v-if="isOrthoHypotension"
              class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-amber-500/20 text-amber-300 border border-amber-500/40 uppercase"
            >
              Orthostatic Hypotension (&Delta;SBP &ge; 20)
            </span>
          </h4>
          <p class="text-[11px] font-mono text-gray-400">
            Microgravity cephalic fluid redistribution recovery assessment (5m supine &rarr; 3m standing)
          </p>
        </div>
      </div>

      <button
        type="button"
        class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-cyan-950/60 hover:bg-cyan-900/60 text-cyan-300 border border-cyan-500/40 text-xs font-mono transition-colors"
        @click="emit('openGuidance', 'orthostatic_stand_test')"
      >
        <HelpCircle class="w-3.5 h-3.5" />
        <span>How to Measure</span>
      </button>
    </div>

    <!-- Reactive Computed Delta Badges -->
    <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 p-3 rounded-lg bg-space-surface/90 border border-space-border">
      <!-- Delta HR -->
      <div class="flex items-center justify-between">
        <div class="flex items-center gap-2 text-xs font-mono">
          <ArrowUpRight class="w-4 h-4 text-cyan-400" />
          <span class="text-gray-300">&Delta; Heart Rate (Stand &minus; Supine):</span>
        </div>
        <div
          class="px-2.5 py-1 rounded font-mono font-bold text-xs"
          :class="
            isPOTS
              ? 'bg-red-500/20 text-red-300 border border-red-500/40 animate-pulse'
              : 'bg-space-bg text-cyan-300 border border-cyan-500/30'
          "
        >
          {{ deltaHR >= 0 ? `+${deltaHR}` : deltaHR }} bpm
          <span class="text-[10px] text-gray-400 font-normal">(&lt; 30 nominal)</span>
        </div>
      </div>

      <!-- Delta SBP -->
      <div class="flex items-center justify-between">
        <div class="flex items-center gap-2 text-xs font-mono">
          <ArrowDownRight class="w-4 h-4 text-cyan-400" />
          <span class="text-gray-300">&Delta; Systolic BP Drop (Supine &minus; Stand):</span>
        </div>
        <div
          class="px-2.5 py-1 rounded font-mono font-bold text-xs"
          :class="
            isOrthoHypotension
              ? 'bg-amber-500/20 text-amber-300 border border-amber-500/40'
              : 'bg-space-bg text-cyan-300 border border-cyan-500/30'
          "
        >
          {{ deltaSBP }} mmHg
          <span class="text-[10px] text-gray-400 font-normal">(&lt; 20 nominal)</span>
        </div>
      </div>
    </div>

    <!-- Alert if intolerance detected -->
    <div
      v-if="isPOTS || isOrthoHypotension"
      class="p-2.5 rounded-lg text-xs font-mono flex items-start gap-2 bg-amber-950/40 border border-amber-500/40 text-amber-200"
    >
      <AlertTriangle class="w-4 h-4 shrink-0 mt-0.5 text-amber-400" />
      <div>
        <span class="font-bold">Cardiovascular Orthostatic Intolerance:</span>
        <span v-if="isPOTS">
          Standing heart rate surge of +{{ deltaHR }} bpm flags microgravity baroreflex deconditioning / hypovolemia.
        </span>
        <span v-if="isOrthoHypotension" class="ml-1">
          Standing systolic drop of -{{ deltaSBP }} mmHg indicates risk of presyncope upon postural transition.
        </span>
      </div>
    </div>

    <!-- Two Stage Inputs: Supine vs Standing -->
    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <!-- Supine Stage -->
      <div class="p-3 rounded-lg bg-space-surface/50 border border-space-border/60 space-y-3">
        <div class="text-xs font-mono font-semibold text-cyan-400 uppercase tracking-wide">
          Phase A: Supine Resting Baseline
        </div>
        <div class="grid grid-cols-3 gap-2">
          <div>
            <label class="block text-[11px] font-mono text-gray-300">Supine SBP</label>
            <input
              v-model.number="localValues.supine_systolic_bp"
              type="number"
              min="70"
              max="220"
              class="w-full bg-space-bg border border-space-border rounded px-2 py-1.5 text-xs font-mono text-white focus:outline-none focus:border-cyan-500"
              @input="recomputeDeltas"
            />
          </div>
          <div>
            <label class="block text-[11px] font-mono text-gray-300">Supine DBP</label>
            <input
              v-model.number="localValues.supine_diastolic_bp"
              type="number"
              min="40"
              max="140"
              class="w-full bg-space-bg border border-space-border rounded px-2 py-1.5 text-xs font-mono text-white focus:outline-none focus:border-cyan-500"
              @input="recomputeDeltas"
            />
          </div>
          <div>
            <label class="block text-[11px] font-mono text-gray-300">Supine HR</label>
            <input
              v-model.number="localValues.supine_heart_rate"
              type="number"
              min="35"
              max="180"
              class="w-full bg-space-bg border border-space-border rounded px-2 py-1.5 text-xs font-mono text-white focus:outline-none focus:border-cyan-500"
              @input="recomputeDeltas"
            />
          </div>
        </div>
      </div>

      <!-- Standing Stage -->
      <div class="p-3 rounded-lg bg-space-surface/50 border border-space-border/60 space-y-3">
        <div class="text-xs font-mono font-semibold text-cyan-400 uppercase tracking-wide">
          Phase B: 3-Minute Standing Challenge
        </div>
        <div class="grid grid-cols-3 gap-2">
          <div>
            <label class="block text-[11px] font-mono text-gray-300">Standing SBP</label>
            <input
              v-model.number="localValues.standing_systolic_bp"
              type="number"
              min="70"
              max="220"
              class="w-full bg-space-bg border border-space-border rounded px-2 py-1.5 text-xs font-mono text-white focus:outline-none focus:border-cyan-500"
              @input="recomputeDeltas"
            />
          </div>
          <div>
            <label class="block text-[11px] font-mono text-gray-300">Standing DBP</label>
            <input
              v-model.number="localValues.standing_diastolic_bp"
              type="number"
              min="40"
              max="140"
              class="w-full bg-space-bg border border-space-border rounded px-2 py-1.5 text-xs font-mono text-white focus:outline-none focus:border-cyan-500"
              @input="recomputeDeltas"
            />
          </div>
          <div>
            <label class="block text-[11px] font-mono text-gray-300">Standing HR</label>
            <input
              v-model.number="localValues.standing_heart_rate"
              type="number"
              min="35"
              max="220"
              class="w-full bg-space-bg border border-space-border rounded px-2 py-1.5 text-xs font-mono text-white focus:outline-none focus:border-cyan-500"
              @input="recomputeDeltas"
            />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
