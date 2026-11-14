<script setup lang="ts">
import { Check } from "lucide-vue-next";

const props = defineProps<{
  modelValue: string[];
}>();

const emit = defineEmits<{
  (e: "update:modelValue", value: string[]): void;
}>();

const availableSymptoms = [
  { id: "SANS_OCULAR_PRESSURE", label: "Ocular Pressure / Head Fullness (SANS)", category: "Neuro-vestibular" },
  { id: "SINUS_BAROTRAUMA", label: "Sinus / Ear Equalization Block", category: "Hyperbaric" },
  { id: "SPACE_MOTION_SICKNESS", label: "Space Motion Sickness / Nausea", category: "Vestibular" },
  { id: "MUSCULOSKELETAL_PAIN", label: "Musculoskeletal / Spine Elongation Pain", category: "Biomechanics" },
  { id: "FATIGUE_LETHARGY", label: "Subjective Lethargy / Cognitive Lag", category: "Circadian" },
  { id: "RESPIRATORY_IRRITATION", label: "CO2 Headaches / Cabin Air Irritation", category: "Life Support" }
];

const toggleSymptom = (id: string) => {
  const current = [...props.modelValue];
  const idx = current.indexOf(id);
  if (idx === -1) {
    current.push(id);
  } else {
    current.splice(idx, 1);
  }
  emit("update:modelValue", current);
};

const isSelected = (id: string) => props.modelValue.includes(id);
</script>

<template>
  <div class="space-y-2">
    <div class="flex items-center justify-between text-xs font-mono text-gray-400">
      <span>Observed Symptoms Checklist</span>
      <span>{{ modelValue.length }} active indicators</span>
    </div>

    <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
      <button
        v-for="symptom in availableSymptoms"
        :key="symptom.id"
        type="button"
        class="flex items-center justify-between p-3 rounded-lg border text-left text-xs transition-all"
        :class="
          isSelected(symptom.id)
            ? 'bg-amber-500/15 border-amber-500/50 text-amber-200 shadow-sm shadow-amber-500/10'
            : 'bg-space-bg border-space-border text-gray-400 hover:text-gray-200 hover:border-gray-600'
        "
        @click="toggleSymptom(symptom.id)"
      >
        <div class="space-y-0.5">
          <div class="font-medium text-gray-200">{{ symptom.label }}</div>
          <div class="text-[10px] font-mono text-gray-500">{{ symptom.category }}</div>
        </div>

        <div
          class="w-4 h-4 rounded border flex items-center justify-center shrink-0 ml-2"
          :class="
            isSelected(symptom.id)
              ? 'bg-amber-500 border-amber-400 text-gray-950'
              : 'border-space-border'
          "
        >
          <Check v-if="isSelected(symptom.id)" class="w-3 h-3 stroke-[3]" />
        </div>
      </button>
    </div>
  </div>
</template>
