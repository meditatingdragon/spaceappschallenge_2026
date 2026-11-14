<script setup lang="ts">
import { Wind, HelpCircle, AlertTriangle, ShieldAlert } from "lucide-vue-next";
import type { SecondaryRespiratoryVitals } from "~/types/assessment";

const props = withDefaults(
  defineProps<{
    modelValue?: SecondaryRespiratoryVitals;
  }>(),
  {
    modelValue: () => ({
      spo2_percentage: 98.0,
      respiratory_rate_bpm: 14,
      perfusion_index: 2.5
    })
  }
);

const emit = defineEmits<{
  (e: "update:modelValue", val: SecondaryRespiratoryVitals): void;
  (e: "openGuidance", vitalType: string): void;
}>();

const localValues = reactive<SecondaryRespiratoryVitals>({
  spo2_percentage: props.modelValue?.spo2_percentage ?? 98.0,
  respiratory_rate_bpm: props.modelValue?.respiratory_rate_bpm ?? 14,
  perfusion_index: props.modelValue?.perfusion_index ?? 2.5
});

watch(
  () => props.modelValue,
  (newVal) => {
    if (newVal) {
      localValues.spo2_percentage = newVal.spo2_percentage;
      localValues.respiratory_rate_bpm = newVal.respiratory_rate_bpm;
      localValues.perfusion_index = newVal.perfusion_index ?? 2.5;
    }
  },
  { deep: true }
);

const updateParent = () => {
  emit("update:modelValue", { ...localValues });
};

const isHypoxic = computed(() => (localValues.spo2_percentage ?? 100) < 95.0);
const isCriticalHypoxia = computed(() => (localValues.spo2_percentage ?? 100) < 92.0);
const isTachypneic = computed(() => (localValues.respiratory_rate_bpm ?? 0) > 22);
</script>

<template>
  <div
    class="rounded-xl border p-4 transition-all space-y-4"
    :class="
      isCriticalHypoxia
        ? 'bg-red-950/25 border-red-500/60 shadow-lg shadow-red-950/30'
        : isHypoxic || isTachypneic
        ? 'bg-amber-950/20 border-amber-500/50 shadow-md shadow-amber-950/20'
        : 'bg-space-bg/80 border-cyan-500/30'
    "
  >
    <!-- Header -->
    <div class="flex items-center justify-between border-b border-space-border/60 pb-3">
      <div class="flex items-center gap-2.5">
        <div
          class="p-2 rounded-lg"
          :class="isCriticalHypoxia ? 'bg-red-500/20 text-red-300' : isHypoxic ? 'bg-amber-500/20 text-amber-300' : 'bg-cyan-500/20 text-cyan-300'"
        >
          <Wind class="w-5 h-5" />
        </div>
        <div>
          <h4 class="text-sm font-semibold text-white flex items-center gap-2">
            Respiratory & Hypercapnia Protocol
            <span
              v-if="isCriticalHypoxia"
              class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-red-500/20 text-red-300 border border-red-500/40 uppercase"
            >
              Critical Hypoxemia
            </span>
            <span
              v-else-if="isHypoxic"
              class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-amber-500/20 text-amber-300 border border-amber-500/40 uppercase"
            >
              Sub-Optimal SpO2
            </span>
            <span
              v-if="isTachypneic"
              class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-amber-500/20 text-amber-300 border border-amber-500/40 uppercase"
            >
              Tachypnea
            </span>
          </h4>
          <p class="text-[11px] font-mono text-gray-400">
            Continuous pulse oximetry, respiratory rate, and microgravity ventilation check
          </p>
        </div>
      </div>

      <button
        type="button"
        class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-cyan-950/60 hover:bg-cyan-900/60 text-cyan-300 border border-cyan-500/40 text-xs font-mono transition-colors"
        @click="emit('openGuidance', 'pulse_oximetry_spo2')"
      >
        <HelpCircle class="w-3.5 h-3.5" />
        <span>How to Measure</span>
      </button>
    </div>

    <!-- Alert Banner -->
    <div
      v-if="isCriticalHypoxia || isHypoxic || isTachypneic"
      class="p-2.5 rounded-lg text-xs font-mono flex items-start gap-2"
      :class="isCriticalHypoxia ? 'bg-red-950/40 border border-red-500/40 text-red-200' : 'bg-amber-950/40 border border-amber-500/40 text-amber-200'"
    >
      <ShieldAlert v-if="isCriticalHypoxia" class="w-4 h-4 shrink-0 mt-0.5 text-red-400" />
      <AlertTriangle v-else class="w-4 h-4 shrink-0 mt-0.5 text-amber-400" />
      <div>
        <span class="font-bold">ECLSS / Cabin Air Warning:</span>
        <span v-if="isCriticalHypoxia">
          Critical hypoxemia ({{ localValues.spo2_percentage }}% SpO2). Immediate supplemental O2 and cabin CO2 scrubber verification required.
        </span>
        <span v-else-if="isHypoxic">
          SpO2 ({{ localValues.spo2_percentage }}%) is below nominal threshold (&ge; 95.0%). Elevated partial pressure of CO2 (ppCO2) suspected.
        </span>
        <span v-if="isTachypneic" class="ml-1">
          Elevated respiratory rate ({{ localValues.respiratory_rate_bpm }} bpm) indicates compensatory hyperventilation.
        </span>
      </div>
    </div>

    <!-- Inputs -->
    <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
      <!-- SpO2 -->
      <div class="space-y-1.5">
        <label class="block text-xs font-mono text-gray-300">
          Pulse Oximetry (SpO2) *
        </label>
        <div class="relative">
          <input
            v-model.number="localValues.spo2_percentage"
            type="number"
            step="0.5"
            min="70"
            max="100"
            required
            class="w-full bg-space-surface border rounded-lg px-3 py-2 text-sm font-mono text-white focus:outline-none transition-colors"
            :class="
              isCriticalHypoxia
                ? 'border-red-500 text-red-200 focus:border-red-400'
                : isHypoxic
                ? 'border-amber-500 text-amber-200 focus:border-amber-400'
                : 'border-space-border focus:border-cyan-500'
            "
            @input="updateParent"
          />
          <span class="absolute right-3 top-2.5 text-xs font-mono text-gray-500">%</span>
        </div>
        <p class="text-[10px] font-mono text-gray-500">Nominal: &ge; 96.0%</p>
      </div>

      <!-- Respiratory Rate -->
      <div class="space-y-1.5">
        <label class="block text-xs font-mono text-gray-300">
          Respiratory Rate *
        </label>
        <div class="relative">
          <input
            v-model.number="localValues.respiratory_rate_bpm"
            type="number"
            step="1"
            min="6"
            max="45"
            required
            class="w-full bg-space-surface border rounded-lg px-3 py-2 text-sm font-mono text-white focus:outline-none transition-colors"
            :class="
              isTachypneic
                ? 'border-amber-500 text-amber-200 focus:border-amber-400'
                : 'border-space-border focus:border-cyan-500'
            "
            @input="updateParent"
          />
          <span class="absolute right-3 top-2.5 text-xs font-mono text-gray-500">bpm</span>
        </div>
        <p class="text-[10px] font-mono text-gray-500">Nominal: 12 - 18 bpm</p>
      </div>

      <!-- Perfusion Index -->
      <div class="space-y-1.5">
        <label class="block text-xs font-mono text-gray-300">
          Perfusion Index (PI)
        </label>
        <div class="relative">
          <input
            v-model.number="localValues.perfusion_index"
            type="number"
            step="0.1"
            min="0"
            max="20"
            class="w-full bg-space-surface border border-space-border rounded-lg px-3 py-2 text-sm font-mono text-white focus:outline-none focus:border-cyan-500"
            @input="updateParent"
          />
          <span class="absolute right-3 top-2.5 text-xs font-mono text-gray-500">%</span>
        </div>
        <p class="text-[10px] font-mono text-gray-500">Valid signal when PI &ge; 1.0%</p>
      </div>
    </div>
  </div>
</template>
