<script setup lang="ts">
import { HelpCircle } from "lucide-vue-next";

interface Props {
  systolicValue: number | null;
  diastolicValue: number | null;
  baselineSystolic?: number;
  baselineDiastolic?: number;
  required?: boolean;
  guidanceType?: string;
  helperText?: string;
}

const props = withDefaults(defineProps<Props>(), {
  required: true,
  guidanceType: "blood_pressure",
  helperText: "Brachial arterial cuff"
});

const emit = defineEmits<{
  (e: "update:systolicValue", val: number): void;
  (e: "update:diastolicValue", val: number): void;
  (e: "update:systolic-value", val: number): void;
  (e: "update:diastolic-value", val: number): void;
  (e: "openGuidance", vitalType: string): void;
}>();

const updateSystolic = (val: number) => {
  emit("update:systolicValue", val);
  emit("update:systolic-value", val);
};

const updateDiastolic = (val: number) => {
  emit("update:diastolicValue", val);
  emit("update:diastolic-value", val);
};

const onSystolicInput = (event: Event) => {
  const target = event.target as HTMLInputElement;
  const parsed = parseFloat(target.value);
  updateSystolic(isNaN(parsed) ? (null as any) : parsed);
};

const onDiastolicInput = (event: Event) => {
  const target = event.target as HTMLInputElement;
  const parsed = parseFloat(target.value);
  updateDiastolic(isNaN(parsed) ? (null as any) : parsed);
};

const isSystolicOutOfRange = computed(() => {
  if (props.systolicValue === null || props.systolicValue === undefined || isNaN(props.systolicValue)) {
    return false;
  }
  return props.systolicValue < 70 || props.systolicValue > 220;
});

const isDiastolicOutOfRange = computed(() => {
  if (props.diastolicValue === null || props.diastolicValue === undefined || isNaN(props.diastolicValue)) {
    return false;
  }
  return props.diastolicValue < 40 || props.diastolicValue > 140;
});

const isIncoherent = computed(() => {
  if (
    props.systolicValue !== null &&
    props.systolicValue !== undefined &&
    !isNaN(props.systolicValue) &&
    props.diastolicValue !== null &&
    props.diastolicValue !== undefined &&
    !isNaN(props.diastolicValue)
  ) {
    return props.systolicValue <= props.diastolicValue;
  }
  return false;
});

const systolicDelta = computed(() => {
  if (
    props.systolicValue === null ||
    props.systolicValue === undefined ||
    isNaN(props.systolicValue) ||
    props.baselineSystolic === undefined
  ) {
    return null;
  }
  return Number((props.systolicValue - props.baselineSystolic).toFixed(0));
});

const diastolicDelta = computed(() => {
  if (
    props.diastolicValue === null ||
    props.diastolicValue === undefined ||
    isNaN(props.diastolicValue) ||
    props.baselineDiastolic === undefined
  ) {
    return null;
  }
  return Number((props.diastolicValue - props.baselineDiastolic).toFixed(0));
});

const bpDeltaStatus = computed(() => {
  if (systolicDelta.value === null || diastolicDelta.value === null) return "none";
  if (Math.abs(systolicDelta.value) > 15 || Math.abs(diastolicDelta.value) > 10) {
    return "divergent";
  }
  return "nominal";
});
</script>

<template>
  <div class="space-y-1.5">
    <!-- Header -->
    <div class="flex items-center justify-between text-xs font-mono mb-1">
      <label class="text-gray-300 font-medium truncate">
        Blood Pressure <span v-if="required" class="text-cyan-400">*</span>
      </label>
      <button
        v-if="guidanceType"
        type="button"
        class="p-1 rounded hover:bg-cyan-950/60 text-cyan-400 hover:text-cyan-300 transition-colors cursor-pointer"
        :title="`Open Blood Pressure measurement protocol`"
        @click="emit('openGuidance', guidanceType)"
      >
        <HelpCircle class="w-3.5 h-3.5" />
        <span class="sr-only">How to measure</span>
      </button>
    </div>

    <!-- Dual Numeric Input Row -->
    <div
      class="flex items-center gap-2 px-2.5 rounded-lg border bg-space-bg transition-colors h-10 shadow-sm"
      :class="[
        isIncoherent
          ? 'border-amber-500/80 bg-amber-950/10'
          : (isSystolicOutOfRange || isDiastolicOutOfRange)
            ? 'border-red-500/80 bg-red-950/10'
            : 'border-space-border focus-within:border-cyan-500/80'
      ]"
    >
      <!-- Systolic Input -->
      <div class="relative flex-1 h-full py-1">
        <input
          :value="systolicValue"
          type="number"
          min="70"
          max="220"
          step="1"
          placeholder="Sys"
          class="w-full h-full bg-space-surface text-center px-1 text-base text-white font-mono font-bold rounded border border-space-border focus:border-cyan-400 focus:outline-hidden min-w-0 placeholder-gray-500 transition-colors"
          @input="onSystolicInput"
        />
      </div>

      <!-- Monospace slash divider -->
      <span class="text-gray-400 font-mono font-bold text-base select-none shrink-0">/</span>

      <!-- Diastolic Input -->
      <div class="relative flex-1 h-full py-1">
        <input
          :value="diastolicValue"
          type="number"
          min="40"
          max="140"
          step="1"
          placeholder="Dia"
          class="w-full h-full bg-space-surface text-center px-1 text-base text-white font-mono font-bold rounded border border-space-border focus:border-cyan-400 focus:outline-hidden min-w-0 placeholder-gray-500 transition-colors"
          @input="onDiastolicInput"
        />
      </div>

      <!-- Unit Label -->
      <span class="text-gray-400 font-mono text-xs select-none shrink-0 font-medium">mmHg</span>
    </div>

    <!-- Coherence / Out of range alerts -->
    <div v-if="isIncoherent" class="text-[11px] font-mono text-amber-400">
      Systolic must exceed diastolic
    </div>
    <div v-else-if="isSystolicOutOfRange" class="text-[11px] font-mono text-red-400">
      Systolic outside normal parameters (70 - 220 mmHg)
    </div>
    <div v-else-if="isDiastolicOutOfRange" class="text-[11px] font-mono text-red-400">
      Diastolic outside normal parameters (40 - 140 mmHg)
    </div>

    <!-- Standardized Footer -->
    <div class="flex items-center justify-between text-[10px] font-mono text-gray-500 pt-0.5 gap-1">
      <span class="truncate text-gray-400" :title="helperText || 'Brachial arterial cuff'">
        {{ helperText || "Arterial cuff" }}
      </span>
      <div
        v-if="baselineSystolic !== undefined && baselineDiastolic !== undefined"
        class="flex items-center gap-1 shrink-0"
      >
        <span class="text-gray-400">Base: {{ baselineSystolic }}/{{ baselineDiastolic }}</span>
        <span
          v-if="systolicDelta !== null && diastolicDelta !== null"
          :class="[
            'px-1.5 py-0.5 rounded font-semibold text-[10px]',
            bpDeltaStatus === 'divergent'
              ? 'bg-amber-950/80 text-amber-400 border border-amber-600/40'
              : 'bg-emerald-950/80 text-emerald-400 border border-emerald-600/40'
          ]"
        >
          {{ systolicDelta > 0 ? `+${systolicDelta}` : systolicDelta }}/{{ diastolicDelta > 0 ? `+${diastolicDelta}` : diastolicDelta }}
        </span>
      </div>
    </div>
  </div>
</template>
