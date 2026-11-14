<script setup lang="ts">
import { Clock, Calendar, Hash } from "lucide-vue-next";

interface Props {
  modelValue?: number;
}

const props = withDefaults(defineProps<Props>(), {
  modelValue: undefined
});

const emit = defineEmits<{
  (e: "update:modelValue", value: number): void;
}>();

const days = ref<number>(14);
const hours = ref<number>(0);

const totalHours = computed(() => {
  const d = Math.max(0, Math.floor(Number(days.value) || 0));
  const h = Math.max(0, Math.floor(Number(hours.value) || 0));
  return d * 24 + h;
});

const syncFromTotal = (total: number) => {
  const safeTotal = Math.max(0, Math.floor(Number(total) || 0));
  days.value = Math.floor(safeTotal / 24);
  hours.value = safeTotal % 24;
};

if (props.modelValue !== undefined) {
  syncFromTotal(props.modelValue);
}

watch(
  () => props.modelValue,
  (newVal) => {
    if (newVal !== undefined && newVal !== totalHours.value) {
      syncFromTotal(newVal);
    }
  }
);

const onDaysChange = (event: Event) => {
  const val = (event.target as HTMLInputElement).value;
  const num = val === "" ? 0 : Math.max(0, Math.floor(Number(val)));
  days.value = num;
  emit("update:modelValue", totalHours.value);
};

const onHoursChange = (event: Event) => {
  const val = (event.target as HTMLInputElement).value;
  const num = val === "" ? 0 : Math.max(0, Math.floor(Number(val)));
  hours.value = num;
  emit("update:modelValue", totalHours.value);
};

const onTotalHoursChange = (event: Event) => {
  const val = (event.target as HTMLInputElement).value;
  const num = val === "" ? 0 : Math.max(0, Math.floor(Number(val)));
  syncFromTotal(num);
  emit("update:modelValue", totalHours.value);
};

const formattedDisplay = computed(() => {
  const d = days.value;
  const h = hours.value;
  const total = totalHours.value;
  const dayStr = d === 1 ? "1 day" : `${d} days`;
  const hrStr = h === 1 ? "1 hour" : `${h} hours`;
  return `${dayStr}, ${hrStr} (${total} total hours stored)`;
});
</script>

<template>
  <div class="space-y-4 duration-converter">
    <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
      <!-- Days Input -->
      <div>
        <label class="block text-xs font-mono font-medium text-gray-300 mb-1.5 flex items-center gap-1.5">
          <Calendar class="w-3.5 h-3.5 text-cyan-400" />
          <span>Mission Days</span>
        </label>
        <div class="relative">
          <input
            data-testid="duration-days-input"
            type="number"
            min="0"
            max="3650"
            :value="days"
            class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-sm font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500 transition-colors"
            placeholder="e.g. 14"
            @input="onDaysChange"
          />
          <span class="absolute right-3 top-2.5 text-xs font-mono text-gray-500">days</span>
        </div>
      </div>

      <!-- Hours Input -->
      <div>
        <label class="block text-xs font-mono font-medium text-gray-300 mb-1.5 flex items-center gap-1.5">
          <Clock class="w-3.5 h-3.5 text-cyan-400" />
          <span>Remaining Hours</span>
        </label>
        <div class="relative">
          <input
            data-testid="duration-hours-input"
            type="number"
            min="0"
            max="23"
            :value="hours"
            class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-sm font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500 transition-colors"
            placeholder="0-23"
            @input="onHoursChange"
          />
          <span class="absolute right-3 top-2.5 text-xs font-mono text-gray-500">hrs</span>
        </div>
      </div>

      <!-- Total Hours Input (Direct Override) -->
      <div>
        <label class="block text-xs font-mono font-medium text-gray-300 mb-1.5 flex items-center gap-1.5">
          <Hash class="w-3.5 h-3.5 text-purple-400" />
          <span>Total Hours (DB Value)</span>
        </label>
        <div class="relative">
          <input
            data-testid="duration-total-hours-input"
            type="number"
            min="1"
            max="87600"
            :value="totalHours"
            class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-sm font-mono text-white placeholder-gray-500 focus:outline-none focus:border-purple-500 focus:ring-1 focus:ring-purple-500 transition-colors"
            placeholder="Total hours"
            @input="onTotalHoursChange"
          />
          <span class="absolute right-3 top-2.5 text-xs font-mono text-gray-500">total</span>
        </div>
      </div>
    </div>

    <!-- Live Formatter Banner -->
    <div
      data-testid="duration-display-banner"
      class="p-3 rounded-lg bg-cyan-950/30 border border-cyan-800/40 text-xs font-mono flex items-center justify-between text-cyan-300"
    >
      <div class="flex items-center gap-2">
        <Clock class="w-4 h-4 text-cyan-400 shrink-0" />
        <span>Formatted: <strong class="text-white">{{ formattedDisplay }}</strong></span>
      </div>
      <span class="text-[10px] text-cyan-400/80 uppercase tracking-wider">
        {{ Math.round((totalHours / 24) * 10) / 10 }} MET Days
      </span>
    </div>
  </div>
</template>
