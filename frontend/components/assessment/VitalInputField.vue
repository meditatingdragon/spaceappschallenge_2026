<script setup lang="ts">
import { HelpCircle, Minus, Plus } from "lucide-vue-next";

const props = withDefaults(
  defineProps<{
    modelValue: number | null;
    label: string;
    unit: string;
    baseline?: number;
    min?: number;
    max?: number;
    step?: number;
    required?: boolean;
    helperText?: string;
    guidanceType?: string;
  }>(),
  {
    step: 1,
    required: true
  }
);

const emit = defineEmits<{
  (e: "update:modelValue", value: number): void;
  (e: "openGuidance", vitalType: string): void;
}>();

const onInput = (event: Event) => {
  const target = event.target as HTMLInputElement;
  const parsed = parseFloat(target.value);
  emit("update:modelValue", isNaN(parsed) ? (null as any) : parsed);
};

const isOutOfRange = computed(() => {
  if (props.modelValue === null || props.modelValue === undefined || isNaN(props.modelValue)) {
    return false;
  }
  if (props.min !== undefined && props.modelValue < props.min) return true;
  if (props.max !== undefined && props.modelValue > props.max) return true;
  return false;
});

const stepDown = () => {
  const current = (props.modelValue === null || props.modelValue === undefined || isNaN(props.modelValue))
    ? (props.baseline ?? (props.min !== undefined ? props.min : 0))
    : props.modelValue;
  let next = current - props.step;
  if (props.min !== undefined && next < props.min) {
    next = props.min;
  }
  emit("update:modelValue", Number(next.toFixed(props.step < 1 ? 1 : 0)));
};

const stepUp = () => {
  const current = (props.modelValue === null || props.modelValue === undefined || isNaN(props.modelValue))
    ? (props.baseline ?? (props.min !== undefined ? props.min : 0))
    : props.modelValue;
  let next = current + props.step;
  if (props.max !== undefined && next > props.max) {
    next = props.max;
  }
  emit("update:modelValue", Number(next.toFixed(props.step < 1 ? 1 : 0)));
};

const delta = computed(() => {
  if (props.modelValue === null || props.modelValue === undefined || isNaN(props.modelValue) || props.baseline === undefined) {
    return null;
  }
  return Number((props.modelValue - props.baseline).toFixed(1));
});

const deltaStatus = computed(() => {
  if (delta.value === null) return "none";
  const absDelta = Math.abs(delta.value);
  // Tolerances based on metric type
  const threshold = props.step < 1 ? 0.5 : 10;
  if (absDelta === 0) return "exact";
  if (absDelta <= threshold) return "nominal";
  return "divergent";
});
</script>

<template>
  <div class="space-y-1.5">
    <!-- Header -->
    <div class="flex items-center justify-between text-xs font-mono mb-1">
      <label class="text-gray-300 font-medium truncate">
        {{ label }} <span v-if="required" class="text-cyan-400">*</span>
      </label>
      <button
        v-if="guidanceType"
        type="button"
        class="p-1 rounded hover:bg-cyan-950/60 text-cyan-400 hover:text-cyan-300 transition-colors cursor-pointer"
        :title="`Open ${label} measurement protocol`"
        @click="emit('openGuidance', guidanceType)"
      >
        <HelpCircle class="w-3.5 h-3.5" />
        <span class="sr-only">How to measure</span>
      </button>
    </div>

    <!-- Stepper & Input Container -->
    <div class="relative flex items-center shadow-sm">
      <button
        type="button"
        class="p-2 text-gray-400 hover:text-cyan-300 hover:bg-space-dark rounded-l-lg border-y border-l border-space-border transition-colors disabled:opacity-40 cursor-pointer"
        :disabled="modelValue !== null && modelValue !== undefined && min !== undefined && modelValue <= min"
        aria-label="Decrease value"
        @click="stepDown"
      >
        <Minus class="w-3.5 h-3.5" />
      </button>

      <div class="relative flex-1">
        <input
          :value="modelValue"
          type="number"
          :step="step"
          :min="min"
          :max="max"
          :required="required"
          class="w-full bg-space-dark/80 text-center py-2 pr-10 pl-3 text-sm text-gray-100 font-mono border-y border-space-border focus:border-cyan-400 focus:outline-hidden transition-colors"
          :class="
            isOutOfRange
              ? 'border-red-500 focus:border-red-400 bg-red-950/10'
              : 'border-space-border focus:border-cyan-500'
          "
          @input="onInput"
        />
        <div class="absolute inset-y-0 right-0 pr-3 flex items-center pointer-events-none text-xs font-mono text-gray-500">
          {{ unit }}
        </div>
      </div>

      <button
        type="button"
        class="p-2 text-gray-400 hover:text-cyan-300 hover:bg-space-dark rounded-r-lg border-y border-r border-space-border transition-colors disabled:opacity-40 cursor-pointer"
        :disabled="modelValue !== null && modelValue !== undefined && max !== undefined && modelValue >= max"
        aria-label="Increase value"
        @click="stepUp"
      >
        <Plus class="w-3.5 h-3.5" />
      </button>
    </div>

    <!-- Out of range alert -->
    <div v-if="isOutOfRange" class="text-[11px] font-mono text-red-400">
      Value outside normal clinical parameters ({{ min }} - {{ max }} {{ unit }})
    </div>

    <!-- Standardized Footer -->
    <div class="flex items-center justify-between text-[10px] font-mono text-gray-500 pt-1">
      <span class="truncate">{{ helperText || "Standard Telemetry" }}</span>
      <div v-if="baseline !== undefined" class="flex items-center gap-1.5 shrink-0">
        <span>Base: {{ baseline }} {{ unit }}</span>
        <span
          v-if="delta !== null"
          :class="[
            'px-1 py-0.2 rounded font-semibold',
            deltaStatus === 'divergent'
              ? 'bg-amber-950/80 text-amber-400 border border-amber-600/40'
              : 'bg-emerald-950/80 text-emerald-400 border border-emerald-600/40'
          ]"
        >
          {{ delta > 0 ? `+${delta}` : delta }}
        </span>
      </div>
    </div>
  </div>
</template>
