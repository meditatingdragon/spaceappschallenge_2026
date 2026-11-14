<script setup lang="ts">
import { HelpCircle } from "lucide-vue-next";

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
  emit("update:modelValue", parseFloat(target.value));
};

const isOutOfRange = computed(() => {
  if (props.modelValue === null || props.modelValue === undefined || isNaN(props.modelValue)) {
    return false;
  }
  if (props.min !== undefined && props.modelValue < props.min) return true;
  if (props.max !== undefined && props.modelValue > props.max) return true;
  return false;
});
</script>

<template>
  <div class="space-y-1.5">
    <div class="flex items-center justify-between text-xs font-mono">
      <div class="flex items-center gap-1.5">
        <label class="text-gray-300 font-medium">
          {{ label }} <span v-if="required" class="text-cyan-400">*</span>
        </label>
        <button
          v-if="guidanceType"
          type="button"
          class="text-[10px] text-cyan-400 hover:text-cyan-300 underline font-mono flex items-center gap-0.5 ml-1 transition-colors"
          title="Open step-by-step measurement guidance"
          @click="emit('openGuidance', guidanceType)"
        >
          <HelpCircle class="w-3 h-3" />
          <span>Guide</span>
        </button>
      </div>
      <span v-if="baseline !== undefined" class="text-gray-500 text-[11px]">
        Baseline: {{ baseline }} {{ unit }}
      </span>
    </div>

    <div class="relative rounded-lg shadow-sm">
      <input
        :value="modelValue"
        type="number"
        :min="min"
        :max="max"
        :step="step"
        :required="required"
        class="w-full bg-space-bg border rounded-lg pl-3 pr-12 py-2 text-sm font-mono text-white placeholder-gray-500 focus:outline-none transition-colors"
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

    <div v-if="isOutOfRange" class="text-[11px] font-mono text-red-400">
      Value outside normal clinical parameters ({{ min }} - {{ max }} {{ unit }})
    </div>
    <div v-else-if="helperText" class="text-[10px] font-mono text-gray-500">
      {{ helperText }}
    </div>
  </div>
</template>
