<script setup lang="ts">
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
  }>(),
  {
    step: 1,
    required: true
  }
);

const emit = defineEmits<{
  (e: "update:modelValue", value: number): void;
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
      <label class="text-gray-300 font-medium">
        {{ label }} <span v-if="required" class="text-cyan-400">*</span>
      </label>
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
