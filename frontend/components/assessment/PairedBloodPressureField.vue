<script setup lang="ts">
import { HelpCircle, Minus, Plus } from "lucide-vue-next";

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

const stepDownSystolic = () => {
  const current = (props.systolicValue === null || props.systolicValue === undefined || isNaN(props.systolicValue))
    ? (props.baselineSystolic ?? 120)
    : props.systolicValue;
  const next = Math.max(70, current - 1);
  updateSystolic(next);
};

const stepUpSystolic = () => {
  const current = (props.systolicValue === null || props.systolicValue === undefined || isNaN(props.systolicValue))
    ? (props.baselineSystolic ?? 120)
    : props.systolicValue;
  const next = Math.min(220, current + 1);
  updateSystolic(next);
};

const stepDownDiastolic = () => {
  const current = (props.diastolicValue === null || props.diastolicValue === undefined || isNaN(props.diastolicValue))
    ? (props.baselineDiastolic ?? 80)
    : props.diastolicValue;
  const next = Math.max(40, current - 1);
  updateDiastolic(next);
};

const stepUpDiastolic = () => {
  const current = (props.diastolicValue === null || props.diastolicValue === undefined || isNaN(props.diastolicValue))
    ? (props.baselineDiastolic ?? 80)
    : props.diastolicValue;
  const next = Math.min(140, current + 1);
  updateDiastolic(next);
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

    <!-- Dual Input Row with Steppers -->
    <div
      class="flex items-center gap-1 p-1 rounded-lg border bg-space-bg transition-colors"
      :class="[
        isIncoherent
          ? 'border-amber-500/80 bg-amber-950/10'
          : (isSystolicOutOfRange || isDiastolicOutOfRange)
            ? 'border-red-500/80 bg-red-950/10'
            : 'border-space-border focus-within:border-cyan-500/80'
      ]"
    >
      <!-- Systolic Stepper & Input -->
      <div class="relative flex items-center flex-1">
        <button
          type="button"
          class="p-1.5 text-gray-400 hover:text-cyan-300 hover:bg-space-dark rounded-l border-y border-l border-space-border transition-colors disabled:opacity-40 cursor-pointer"
          :disabled="systolicValue !== null && systolicValue !== undefined && systolicValue <= 70"
          aria-label="Decrease systolic"
          @click="stepDownSystolic"
        >
          <Minus class="w-3 h-3" />
        </button>

        <input
          :value="systolicValue"
          type="number"
          min="70"
          max="220"
          step="1"
          placeholder="Sys"
          class="w-full bg-space-dark/80 text-center py-1.5 px-1 text-sm text-gray-100 font-mono border-y border-space-border focus:border-cyan-400 focus:outline-hidden min-w-0"
          @input="onSystolicInput"
        />

        <button
          type="button"
          class="p-1.5 text-gray-400 hover:text-cyan-300 hover:bg-space-dark rounded-r border-y border-r border-space-border transition-colors disabled:opacity-40 cursor-pointer"
          :disabled="systolicValue !== null && systolicValue !== undefined && systolicValue >= 220"
          aria-label="Increase systolic"
          @click="stepUpSystolic"
        >
          <Plus class="w-3 h-3" />
        </button>
      </div>

      <!-- Monospace slash divider -->
      <span class="text-gray-400 font-mono font-bold text-sm px-0.5 select-none">/</span>

      <!-- Diastolic Stepper & Input -->
      <div class="relative flex items-center flex-1">
        <button
          type="button"
          class="p-1.5 text-gray-400 hover:text-cyan-300 hover:bg-space-dark rounded-l border-y border-l border-space-border transition-colors disabled:opacity-40 cursor-pointer"
          :disabled="diastolicValue !== null && diastolicValue !== undefined && diastolicValue <= 40"
          aria-label="Decrease diastolic"
          @click="stepDownDiastolic"
        >
          <Minus class="w-3 h-3" />
        </button>

        <input
          :value="diastolicValue"
          type="number"
          min="40"
          max="140"
          step="1"
          placeholder="Dia"
          class="w-full bg-space-dark/80 text-center py-1.5 px-1 text-sm text-gray-100 font-mono border-y border-space-border focus:border-cyan-400 focus:outline-hidden min-w-0"
          @input="onDiastolicInput"
        />

        <button
          type="button"
          class="p-1.5 text-gray-400 hover:text-cyan-300 hover:bg-space-dark rounded-r border-y border-r border-space-border transition-colors disabled:opacity-40 cursor-pointer"
          :disabled="diastolicValue !== null && diastolicValue !== undefined && diastolicValue >= 140"
          aria-label="Increase diastolic"
          @click="stepUpDiastolic"
        >
          <Plus class="w-3 h-3" />
        </button>
      </div>

      <!-- Unit Label -->
      <span class="text-gray-500 font-mono text-xs pr-1 select-none shrink-0">mmHg</span>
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
    <div class="flex items-center justify-between text-[10px] font-mono text-gray-500 pt-1">
      <span class="truncate">{{ helperText }}</span>
      <div v-if="baselineSystolic !== undefined && baselineDiastolic !== undefined" class="flex items-center gap-1.5 shrink-0">
        <span>Base: {{ baselineSystolic }}/{{ baselineDiastolic }}</span>
        <span
          v-if="systolicDelta !== null && diastolicDelta !== null"
          :class="[
            'px-1 py-0.2 rounded font-semibold',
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
