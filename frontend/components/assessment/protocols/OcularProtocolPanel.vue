<script setup lang="ts">
import { Eye, HelpCircle, AlertTriangle, ShieldAlert } from "lucide-vue-next";
import type { SecondaryOcularVitals } from "~/types/assessment";

const props = withDefaults(
  defineProps<{
    modelValue?: SecondaryOcularVitals;
  }>(),
  {
    modelValue: () => ({
      iop_right_eye_mmhg: 16.0,
      iop_left_eye_mmhg: 16.0,
      near_acuity_logmar: 0.0,
      amsler_grid_scotoma: false
    })
  }
);

const emit = defineEmits<{
  (e: "update:modelValue", val: SecondaryOcularVitals): void;
  (e: "openGuidance", vitalType: string): void;
}>();

const localValues = reactive<SecondaryOcularVitals>({
  iop_right_eye_mmhg: props.modelValue?.iop_right_eye_mmhg ?? 16.0,
  iop_left_eye_mmhg: props.modelValue?.iop_left_eye_mmhg ?? 16.0,
  near_acuity_logmar: props.modelValue?.near_acuity_logmar ?? 0.0,
  amsler_grid_scotoma: props.modelValue?.amsler_grid_scotoma ?? false
});

watch(
  () => props.modelValue,
  (newVal) => {
    if (newVal) {
      localValues.iop_right_eye_mmhg = newVal.iop_right_eye_mmhg;
      localValues.iop_left_eye_mmhg = newVal.iop_left_eye_mmhg;
      localValues.near_acuity_logmar = newVal.near_acuity_logmar ?? 0.0;
      localValues.amsler_grid_scotoma = newVal.amsler_grid_scotoma ?? false;
    }
  },
  { deep: true }
);

const updateParent = () => {
  emit("update:modelValue", { ...localValues });
};

const maxIop = computed(() => {
  return Math.max(localValues.iop_right_eye_mmhg || 0, localValues.iop_left_eye_mmhg || 0);
});

const isElevated = computed(() => maxIop.value > 21.0);
const isCritical = computed(() => maxIop.value > 26.0);
</script>

<template>
  <div
    class="rounded-xl border p-4 transition-all space-y-4"
    :class="
      isCritical
        ? 'bg-red-950/25 border-red-500/60 shadow-lg shadow-red-950/30'
        : isElevated
        ? 'bg-amber-950/20 border-amber-500/50 shadow-md shadow-amber-950/20'
        : 'bg-space-bg/80 border-cyan-500/30'
    "
  >
    <!-- Header -->
    <div class="flex items-center justify-between border-b border-space-border/60 pb-3">
      <div class="flex items-center gap-2.5">
        <div
          class="p-2 rounded-lg"
          :class="isElevated ? 'bg-amber-500/20 text-amber-300' : 'bg-cyan-500/20 text-cyan-300'"
        >
          <Eye class="w-5 h-5" />
        </div>
        <div>
          <h4 class="text-sm font-semibold text-white flex items-center gap-2">
            Ocular / SANS Protocol
            <span
              v-if="isCritical"
              class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-red-500/20 text-red-300 border border-red-500/40 uppercase"
            >
              Severe Ocular HTN
            </span>
            <span
              v-else-if="isElevated"
              class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-amber-500/20 text-amber-300 border border-amber-500/40 uppercase"
            >
              Elevated IOP
            </span>
          </h4>
          <p class="text-[11px] font-mono text-gray-400">
            Rebound tonometry, near visual acuity, and central scotoma screening
          </p>
        </div>
      </div>

      <button
        type="button"
        class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-cyan-950/60 hover:bg-cyan-900/60 text-cyan-300 border border-cyan-500/40 text-xs font-mono transition-colors"
        @click="emit('openGuidance', 'tonometry_iop')"
      >
        <HelpCircle class="w-3.5 h-3.5" />
        <span>How to Measure</span>
      </button>
    </div>

    <!-- Warning / Limiting Callout -->
    <div
      v-if="isElevated"
      class="p-2.5 rounded-lg text-xs font-mono flex items-start gap-2"
      :class="isCritical ? 'bg-red-950/40 border border-red-500/40 text-red-200' : 'bg-amber-950/40 border border-amber-500/40 text-amber-200'"
    >
      <ShieldAlert v-if="isCritical" class="w-4 h-4 shrink-0 mt-0.5 text-red-400" />
      <AlertTriangle v-else class="w-4 h-4 shrink-0 mt-0.5 text-amber-400" />
      <div>
        <span class="font-bold">SANS Risk Warning:</span>
        Intraocular pressure ({{ maxIop.toFixed(1) }} mmHg) exceeds nominal microgravity ceiling (&le; 21.0 mmHg). Elevated optic nerve sheath stress suspected.
      </div>
    </div>

    <!-- Metric Inputs -->
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      <!-- Right Eye IOP -->
      <div class="space-y-1.5">
        <label class="block text-xs font-mono text-gray-300">
          IOP Right Eye (OD) *
        </label>
        <div class="relative">
          <input
            v-model.number="localValues.iop_right_eye_mmhg"
            type="number"
            step="0.1"
            min="5"
            max="50"
            required
            class="w-full bg-space-surface border rounded-lg px-3 py-2 text-sm font-mono text-white focus:outline-none transition-colors"
            :class="
              localValues.iop_right_eye_mmhg > 21
                ? 'border-amber-500 text-amber-200 focus:border-amber-400'
                : 'border-space-border focus:border-cyan-500'
            "
            @input="updateParent"
          />
          <span class="absolute right-3 top-2.5 text-xs font-mono text-gray-500">mmHg</span>
        </div>
        <p class="text-[10px] font-mono text-gray-500">Nominal: 10 - 21 mmHg</p>
      </div>

      <!-- Left Eye IOP -->
      <div class="space-y-1.5">
        <label class="block text-xs font-mono text-gray-300">
          IOP Left Eye (OS) *
        </label>
        <div class="relative">
          <input
            v-model.number="localValues.iop_left_eye_mmhg"
            type="number"
            step="0.1"
            min="5"
            max="50"
            required
            class="w-full bg-space-surface border rounded-lg px-3 py-2 text-sm font-mono text-white focus:outline-none transition-colors"
            :class="
              localValues.iop_left_eye_mmhg > 21
                ? 'border-amber-500 text-amber-200 focus:border-amber-400'
                : 'border-space-border focus:border-cyan-500'
            "
            @input="updateParent"
          />
          <span class="absolute right-3 top-2.5 text-xs font-mono text-gray-500">mmHg</span>
        </div>
        <p class="text-[10px] font-mono text-gray-500">Nominal: 10 - 21 mmHg</p>
      </div>

      <!-- Near Acuity LogMAR -->
      <div class="space-y-1.5">
        <label class="block text-xs font-mono text-gray-300">
          Near Visual Acuity
        </label>
        <select
          v-model.number="localValues.near_acuity_logmar"
          class="w-full bg-space-surface border border-space-border rounded-lg px-3 py-2 text-sm font-mono text-white focus:outline-none focus:border-cyan-500"
          @change="updateParent"
        >
          <option :value="0.0">0.0 LogMAR (20/20 - Optimal)</option>
          <option :value="0.1">0.1 LogMAR (20/25 - Mild blur)</option>
          <option :value="0.2">0.2 LogMAR (20/32 - Moderate)</option>
          <option :value="0.3">0.3 LogMAR (20/40 - Impaired)</option>
          <option :value="0.5">0.5 LogMAR (20/63 - Significant blur)</option>
        </select>
        <p class="text-[10px] font-mono text-gray-500">Handheld Sloan card (40 cm)</p>
      </div>

      <!-- Amsler Grid Distortion -->
      <div class="space-y-1.5">
        <label class="block text-xs font-mono text-gray-300">
          Amsler Grid Check
        </label>
        <div
          class="flex items-center justify-between p-2 rounded-lg border cursor-pointer transition-colors"
          :class="
            localValues.amsler_grid_scotoma
              ? 'bg-amber-950/30 border-amber-500/50 text-amber-200'
              : 'bg-space-surface border-space-border text-gray-300'
          "
          @click="
            localValues.amsler_grid_scotoma = !localValues.amsler_grid_scotoma;
            updateParent();
          "
        >
          <span class="text-xs font-mono">Scotoma / Distortion</span>
          <input
            v-model="localValues.amsler_grid_scotoma"
            type="checkbox"
            class="h-4 w-4 rounded border-gray-700 bg-space-bg text-amber-500 focus:ring-0"
            @click.stop
            @change="updateParent"
          />
        </div>
        <p class="text-[10px] font-mono text-gray-500">Flag maculopathy or visual field hole</p>
      </div>
    </div>
  </div>
</template>
