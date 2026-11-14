<script setup lang="ts">
import { Bone, HelpCircle, AlertTriangle, ShieldAlert } from "lucide-vue-next";
import type { SecondaryJointVitals } from "~/types/assessment";

const props = withDefaults(
  defineProps<{
    modelValue?: SecondaryJointVitals;
  }>(),
  {
    modelValue: () => ({
      joint_location: "Right Shoulder",
      range_of_motion_percent: 100.0,
      circumference_delta_cm: 0.0,
      pocus_effusion_detected: false
    })
  }
);

const emit = defineEmits<{
  (e: "update:modelValue", val: SecondaryJointVitals): void;
  (e: "openGuidance", vitalType: string): void;
}>();

const localValues = reactive<SecondaryJointVitals>({
  joint_location: props.modelValue?.joint_location || "Right Shoulder",
  range_of_motion_percent: props.modelValue?.range_of_motion_percent ?? 100.0,
  circumference_delta_cm: props.modelValue?.circumference_delta_cm ?? 0.0,
  pocus_effusion_detected: props.modelValue?.pocus_effusion_detected ?? false
});

watch(
  () => props.modelValue,
  (newVal) => {
    if (newVal) {
      localValues.joint_location = newVal.joint_location || "Right Shoulder";
      localValues.range_of_motion_percent = newVal.range_of_motion_percent ?? 100.0;
      localValues.circumference_delta_cm = newVal.circumference_delta_cm ?? 0.0;
      localValues.pocus_effusion_detected = newVal.pocus_effusion_detected ?? false;
    }
  },
  { deep: true }
);

const updateParent = () => {
  emit("update:modelValue", { ...localValues });
};

const jointOptions = [
  "Right Shoulder",
  "Left Shoulder",
  "Right Knee",
  "Left Knee",
  "Lumbar / Spine",
  "Right Wrist",
  "Left Wrist"
];

const hasEffusion = computed(() => localValues.pocus_effusion_detected);
const hasRestrictedROM = computed(() => (localValues.range_of_motion_percent ?? 100) < 70.0);
</script>

<template>
  <div
    class="rounded-xl border p-4 transition-all space-y-4"
    :class="
      hasEffusion || hasRestrictedROM
        ? 'bg-amber-950/20 border-amber-500/50 shadow-md shadow-amber-950/20'
        : 'bg-space-bg/80 border-cyan-500/30'
    "
  >
    <!-- Header -->
    <div class="flex items-center justify-between border-b border-space-border/60 pb-3">
      <div class="flex items-center gap-2.5">
        <div
          class="p-2 rounded-lg"
          :class="hasEffusion || hasRestrictedROM ? 'bg-amber-500/20 text-amber-300' : 'bg-cyan-500/20 text-cyan-300'"
        >
          <Bone class="w-5 h-5" />
        </div>
        <div>
          <h4 class="text-sm font-semibold text-white flex items-center gap-2">
            Joint Trauma & ROM Protocol
            <span
              v-if="hasEffusion"
              class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-red-500/20 text-red-300 border border-red-500/40 uppercase"
            >
              POCUS Effusion
            </span>
            <span
              v-if="hasRestrictedROM"
              class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-amber-500/20 text-amber-300 border border-amber-500/40 uppercase"
            >
              Restricted ROM (&lt; 70%)
            </span>
          </h4>
          <p class="text-[11px] font-mono text-gray-400">
            Ultrasound effusion screening, joint circumference delta, and active range of motion
          </p>
        </div>
      </div>

      <button
        type="button"
        class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-cyan-950/60 hover:bg-cyan-900/60 text-cyan-300 border border-cyan-500/40 text-xs font-mono transition-colors"
        @click="emit('openGuidance', 'joint_ultrasound_rom')"
      >
        <HelpCircle class="w-3.5 h-3.5" />
        <span>How to Measure</span>
      </button>
    </div>

    <!-- Alert Banner -->
    <div
      v-if="hasEffusion || hasRestrictedROM"
      class="p-2.5 rounded-lg text-xs font-mono flex items-start gap-2 bg-amber-950/40 border border-amber-500/40 text-amber-200"
    >
      <AlertTriangle class="w-4 h-4 shrink-0 mt-0.5 text-amber-400" />
      <div>
        <span class="font-bold">Musculoskeletal EMU Suit Contraindication:</span>
        <span v-if="hasEffusion">
          Fluid accumulation detected on bedside POCUS ultrasound. High risk of torque exacerbation during suited EVA.
        </span>
        <span v-if="hasRestrictedROM" class="ml-1">
          Range of motion restricted to {{ localValues.range_of_motion_percent }}% (nominal &ge; 70%).
        </span>
      </div>
    </div>

    <!-- Inputs -->
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      <!-- Target Joint -->
      <div class="space-y-1.5">
        <label class="block text-xs font-mono text-gray-300">Target Joint *</label>
        <select
          v-model="localValues.joint_location"
          class="w-full bg-space-surface border border-space-border rounded-lg px-3 py-2 text-sm font-mono text-white focus:outline-none focus:border-cyan-500"
          @change="updateParent"
        >
          <option v-for="j in jointOptions" :key="j" :value="j">{{ j }}</option>
        </select>
        <p class="text-[10px] font-mono text-gray-500">Affected joint articulation</p>
      </div>

      <!-- Range of Motion Slider -->
      <div class="space-y-1.5">
        <div class="flex items-center justify-between text-xs font-mono">
          <label class="text-gray-300">Active ROM</label>
          <span
            class="font-bold"
            :class="hasRestrictedROM ? 'text-amber-300' : 'text-cyan-400'"
          >
            {{ localValues.range_of_motion_percent }}%
          </span>
        </div>
        <input
          v-model.number="localValues.range_of_motion_percent"
          type="range"
          min="10"
          max="100"
          step="5"
          class="w-full h-2 bg-space-bg rounded-lg appearance-none cursor-pointer accent-cyan-500"
          @input="updateParent"
        />
        <div class="flex justify-between text-[10px] font-mono text-gray-500">
          <span>Severe (10%)</span>
          <span>Nominal (100%)</span>
        </div>
      </div>

      <!-- Circumference Delta -->
      <div class="space-y-1.5">
        <label class="block text-xs font-mono text-gray-300">Circumference Delta</label>
        <div class="relative">
          <input
            v-model.number="localValues.circumference_delta_cm"
            type="number"
            step="0.5"
            min="0"
            max="15"
            class="w-full bg-space-surface border border-space-border rounded-lg px-3 py-2 text-sm font-mono text-white focus:outline-none focus:border-cyan-500"
            @input="updateParent"
          />
          <span class="absolute right-3 top-2.5 text-xs font-mono text-gray-500">cm</span>
        </div>
        <p class="text-[10px] font-mono text-gray-500">Swelling compared to baseline</p>
      </div>

      <!-- Ultrasound Effusion Checkbox -->
      <div class="space-y-1.5">
        <label class="block text-xs font-mono text-gray-300">POCUS Effusion</label>
        <div
          class="flex items-center justify-between p-2 rounded-lg border cursor-pointer transition-colors"
          :class="
            localValues.pocus_effusion_detected
              ? 'bg-red-950/30 border-red-500/50 text-red-200'
              : 'bg-space-surface border-space-border text-gray-300'
          "
          @click="
            localValues.pocus_effusion_detected = !localValues.pocus_effusion_detected;
            updateParent();
          "
        >
          <span class="text-xs font-mono">Fluid Detected</span>
          <input
            v-model="localValues.pocus_effusion_detected"
            type="checkbox"
            class="h-4 w-4 rounded border-gray-700 bg-space-bg text-red-500 focus:ring-0"
            @click.stop
            @change="updateParent"
          />
        </div>
        <p class="text-[10px] font-mono text-gray-500">Anechoic joint space fluid</p>
      </div>
    </div>
  </div>
</template>
