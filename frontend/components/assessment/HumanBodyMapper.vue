<script setup lang="ts">
import { ref, computed } from "vue";
import {
  ShieldAlert,
  Info,
  Check,
  AlertTriangle,
  RotateCcw,
  Sparkles,
  Eye,
  HeartPulse,
  Bone,
  Wind
} from "lucide-vue-next";

export interface AnatomicalRegionInfo {
  id: string;
  name: string;
  category: string;
  hazardBadge: string;
  clinicalSummary: string;
  spaceflightHazard: string;
  symptoms: { id: string; label: string }[];
}

const REGION_METADATA: Record<string, AnatomicalRegionInfo> = {
  head_ocular: {
    id: "head_ocular",
    name: "Head, Eyes & Sinuses",
    category: "Neuro-Ocular & Hyperbaric",
    hazardBadge: "SANS_NEURO_OCULAR",
    clinicalSummary: "Visual acuity, intraocular pressure, and sinus cavity equalization.",
    spaceflightHazard: "Cephalic fluid shift redistributes ~2L of venous fluid headward, flattening posterior globe and elevating optic nerve sheath diameter (SANS).",
    symptoms: [
      { id: "SANS_OCULAR_PRESSURE", label: "Ocular Pressure / Head Fullness (SANS)" },
      { id: "SINUS_BAROTRAUMA", label: "Sinus / Ear Equalization Block" }
    ]
  },
  cardiopulmonary: {
    id: "cardiopulmonary",
    name: "Chest, Heart & Pulmonary",
    category: "Cardiorespiratory & ECLSS",
    hazardBadge: "HOSTILE_CLOSED_ENVIRONMENT",
    clinicalSummary: "Central thoracic blood pooling, cabin air quality, and oxygen saturation.",
    spaceflightHazard: "Cabin ppCO2 accumulation and thoracic blood pooling induce dyspnea, resting tachycardia, and post-flight orthostatic intolerance.",
    symptoms: [
      { id: "RESPIRATORY_IRRITATION", label: "CO2 Headaches / Cabin Air Irritation" },
      { id: "ORTHOSTATIC_DIZZINESS", label: "Postural Dizziness / Orthostatic Intolerance" }
    ]
  },
  spine_core: {
    id: "spine_core",
    name: "Spine & Core Trunk",
    category: "Biomechanics & Axial Skeleton",
    hazardBadge: "ALTERED_GRAVITY",
    clinicalSummary: "Microgravity spinal elongation and core stabilizer deconditioning.",
    spaceflightHazard: "Intervertebral disc decompression produces 5-7 cm spinal elongation, lumbar muscle fatigue, and acute lower back pain.",
    symptoms: [
      { id: "MUSCULOSKELETAL_PAIN", label: "Musculoskeletal / Spine Elongation Pain" }
    ]
  },
  upper_extremity: {
    id: "upper_extremity",
    name: "Shoulders, Arms & Hands",
    category: "EVA Biomechanics & Dexterity",
    hazardBadge: "BIOMECHANICS_EVA",
    clinicalSummary: "EMU suit shoulder bearing torque, forearm grip fatigue, and fingernail bed trauma.",
    spaceflightHazard: "Pressurized suit gloves (4.3 psi) demand intense forearm grip resistance, causing glove abrasion, delamination trauma, and shoulder impingement.",
    symptoms: [
      { id: "EVA_JOINT_TRAUMA", label: "EVA Suit Glove Abrasion / Joint Trauma" },
      { id: "MUSCULOSKELETAL_PAIN", label: "Musculoskeletal / Shoulder Discomfort" }
    ]
  },
  lower_extremity: {
    id: "lower_extremity",
    name: "Hips, Knees & Calves",
    category: "Postural & Venous Return",
    hazardBadge: "CARDIOVASCULAR",
    clinicalSummary: "Calf muscle atrophy, fluid redistribution ('bird legs'), and knee joint effusion.",
    spaceflightHazard: "Postural muscle deconditioning, fluid shift bird-leg atrophy, and localized joint effusions under high-g return loads.",
    symptoms: [
      { id: "MUSCULOSKELETAL_PAIN", label: "Knee / Lower Extremity Joint Discomfort" },
      { id: "ORTHOSTATIC_DIZZINESS", label: "Postural Lightheadedness (Venous Pooling)" }
    ]
  }
};

const props = withDefaults(
  defineProps<{
    modelValue: string[];
    flaggedRegions?: string[];
    interactive?: boolean;
    compact?: boolean;
  }>(),
  {
    flaggedRegions: () => [],
    interactive: true,
    compact: false
  }
);

const emit = defineEmits<{
  (e: "update:modelValue", symptoms: string[]): void;
  (e: "selectRegion", regionId: string): void;
}>();

const selectedRegionId = ref<string>("head_ocular");
const hoveredRegionId = ref<string | null>(null);

const activeRegionInfo = computed(() => {
  return REGION_METADATA[selectedRegionId.value] || REGION_METADATA.head_ocular;
});

const isRegionActive = (regionId: string) => {
  const meta = REGION_METADATA[regionId];
  if (!meta) return false;
  return meta.symptoms.some((s) => props.modelValue.includes(s.id));
};

const isRegionFlagged = (regionId: string) => {
  return props.flaggedRegions.includes(regionId);
};

const getRegionClass = (regionId: string) => {
  const isSelected = selectedRegionId.value === regionId;
  const isFlagged = isRegionFlagged(regionId);
  const isActive = isRegionActive(regionId);

  if (isFlagged) {
    return "fill-red-500/40 stroke-red-400 stroke-2 filter drop-shadow-[0_0_8px_rgba(239,68,68,0.7)] animate-pulse";
  }
  if (isActive) {
    return "fill-amber-500/35 stroke-amber-400 stroke-2 filter drop-shadow-[0_0_8px_rgba(245,158,11,0.6)]";
  }
  if (isSelected) {
    return "fill-cyan-500/30 stroke-cyan-300 stroke-2 filter drop-shadow-[0_0_6px_rgba(6,182,212,0.5)]";
  }
  return "fill-slate-800/80 stroke-slate-700 hover:fill-cyan-950/70 hover:stroke-cyan-400 cursor-pointer transition-colors duration-200";
};

const onSelectRegion = (regionId: string) => {
  if (!props.interactive) return;
  selectedRegionId.value = regionId;
  emit("selectRegion", regionId);
};

const toggleSymptom = (symptomId: string) => {
  if (!props.interactive) return;
  const current = [...props.modelValue];
  const idx = current.indexOf(symptomId);
  if (idx === -1) {
    current.push(symptomId);
  } else {
    current.splice(idx, 1);
  }
  emit("update:modelValue", current);
};

const isSymptomChecked = (symptomId: string) => {
  return props.modelValue.includes(symptomId);
};
</script>

<template>
  <div class="rounded-2xl border border-space-border bg-space-surface/90 overflow-hidden shadow-xl p-4 sm:p-5">
    <!-- Top Bar with Legend -->
    <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 pb-4 border-b border-space-border">
      <div>
        <h4 class="text-sm font-semibold text-white flex items-center gap-2">
          <span>Interactive Anatomical Body Mapper</span>
          <span class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-cyan-500/20 text-cyan-300 border border-cyan-500/30">
            Vector SVG Telemetry
          </span>
        </h4>
        <p class="text-xs font-mono text-gray-400 mt-0.5">
          Click an anatomical region to inspect spaceflight hazards and toggle clinical symptoms
        </p>
      </div>

      <!-- Legend -->
      <div class="flex items-center gap-3 text-[11px] font-mono">
        <div class="flex items-center gap-1.5">
          <span class="w-3 h-3 rounded-full bg-slate-800 border border-slate-600" />
          <span class="text-gray-400">Nominal</span>
        </div>
        <div class="flex items-center gap-1.5">
          <span class="w-3 h-3 rounded-full bg-amber-500/40 border border-amber-400 animate-pulse" />
          <span class="text-amber-300">Active Symptom</span>
        </div>
        <div class="flex items-center gap-1.5">
          <span class="w-3 h-3 rounded-full bg-red-500/40 border border-red-400" />
          <span class="text-red-300">Flagged Risk</span>
        </div>
      </div>
    </div>

    <!-- Main Grid: SVG Anatomy Silhouette & Detail Panel -->
    <div class="grid grid-cols-1 md:grid-cols-12 gap-6 pt-5 items-center">
      <!-- Left: Interactive Vector Silhouette (5 cols) -->
      <div class="md:col-span-5 flex flex-col items-center justify-center p-3 rounded-xl bg-space-bg/80 border border-space-border/60 relative">
        <svg
          class="w-56 h-96 select-none"
          viewBox="0 0 240 420"
          xmlns="http://www.w3.org/2000/svg"
        >
          <!-- Grid Background Effect -->
          <defs>
            <pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse">
              <path d="M 20 0 L 0 0 0 20" fill="none" stroke="#1e293b" stroke-width="0.5" />
            </pattern>
          </defs>
          <rect width="240" height="420" fill="url(#grid)" opacity="0.3" />

          <!-- Region 1: Head, Eyes & Sinuses -->
          <g
            id="region-head_ocular"
            data-testid="region-head_ocular"
            :class="getRegionClass('head_ocular')"
            @click="onSelectRegion('head_ocular')"
            @mouseenter="hoveredRegionId = 'head_ocular'"
            @mouseleave="hoveredRegionId = null"
          >
            <!-- Head Oval & Neck -->
            <ellipse cx="120" cy="45" rx="26" ry="32" />
            <!-- Eyes Target Overlay -->
            <circle cx="112" cy="42" r="3.5" class="fill-cyan-400 stroke-none" />
            <circle cx="128" cy="42" r="3.5" class="fill-cyan-400 stroke-none" />
            <rect x="113" y="74" width="14" height="12" rx="3" />
          </g>

          <!-- Region 2: Cardiopulmonary & Chest -->
          <g
            id="region-cardiopulmonary"
            data-testid="region-cardiopulmonary"
            :class="getRegionClass('cardiopulmonary')"
            @click="onSelectRegion('cardiopulmonary')"
            @mouseenter="hoveredRegionId = 'cardiopulmonary'"
            @mouseleave="hoveredRegionId = null"
          >
            <path
              d="M 94,86 L 146,86 L 152,148 L 88,148 Z"
              rx="6"
            />
            <!-- Precordium / Heart Indicator -->
            <circle cx="128" cy="116" r="6" class="fill-red-400/80 stroke-none animate-ping" />
            <circle cx="128" cy="116" r="4" class="fill-red-500 stroke-none" />
          </g>

          <!-- Region 3: Spine & Core Trunk -->
          <g
            id="region-spine_core"
            data-testid="region-spine_core"
            :class="getRegionClass('spine_core')"
            @click="onSelectRegion('spine_core')"
            @mouseenter="hoveredRegionId = 'spine_core'"
            @mouseleave="hoveredRegionId = null"
          >
            <!-- Abdomen & Lumbar Core -->
            <path
              d="M 90,152 L 150,152 L 142,210 L 98,210 Z"
            />
            <!-- Spinal Axial Column Line -->
            <line x1="120" y1="154" x2="120" y2="208" class="stroke-cyan-400 stroke-[2] stroke-dasharray-[2,2]" />
          </g>

          <!-- Region 4: Upper Extremities (Shoulders, Arms, Hands) -->
          <g
            id="region-upper_extremity"
            data-testid="region-upper_extremity"
            :class="getRegionClass('upper_extremity')"
            @click="onSelectRegion('upper_extremity')"
            @mouseenter="hoveredRegionId = 'upper_extremity'"
            @mouseleave="hoveredRegionId = null"
          >
            <!-- Left Arm / Shoulder -->
            <path d="M 88,88 L 60,110 L 46,180 L 38,230 L 48,232 L 60,185 L 76,125 L 90,105 Z" />
            <!-- Right Arm / Shoulder -->
            <path d="M 152,88 L 180,110 L 194,180 L 202,230 L 192,232 L 180,185 L 164,125 L 150,105 Z" />
          </g>

          <!-- Region 5: Lower Extremities (Hips, Knees, Feet) -->
          <g
            id="region-lower_extremity"
            data-testid="region-lower_extremity"
            :class="getRegionClass('lower_extremity')"
            @click="onSelectRegion('lower_extremity')"
            @mouseenter="hoveredRegionId = 'lower_extremity'"
            @mouseleave="hoveredRegionId = null"
          >
            <!-- Left Leg -->
            <path d="M 100,214 L 116,214 L 112,310 L 116,395 L 96,395 L 92,310 L 96,220 Z" />
            <!-- Right Leg -->
            <path d="M 124,214 L 140,214 L 144,220 L 148,310 L 144,395 L 124,395 L 128,310 Z" />
            <!-- Knee Caps indicators -->
            <circle cx="102" cy="308" r="4.5" class="fill-cyan-400/70 stroke-none" />
            <circle cx="138" cy="308" r="4.5" class="fill-cyan-400/70 stroke-none" />
          </g>
        </svg>

        <!-- Quick Region Selector Pills below silhouette -->
        <div class="flex flex-wrap gap-1.5 justify-center mt-3">
          <button
            v-for="(meta, regId) in REGION_METADATA"
            :key="regId"
            type="button"
            class="px-2 py-1 rounded text-[10px] font-mono transition-all border"
            :class="
              selectedRegionId === regId
                ? 'bg-cyan-500/25 border-cyan-400 text-cyan-200 font-bold'
                : isRegionActive(regId)
                ? 'bg-amber-500/20 border-amber-400 text-amber-200'
                : 'bg-space-surface border-space-border text-gray-400 hover:text-gray-200'
            "
            @click="onSelectRegion(regId)"
          >
            {{ meta.name.split(',')[0] }}
          </button>
        </div>
      </div>

      <!-- Right: Detailed Region Clinical Inspector Card (7 cols) -->
      <div class="md:col-span-7 space-y-4">
        <!-- Selected Region Header -->
        <div class="p-4 rounded-xl bg-space-surfaceLight border border-space-border space-y-2">
          <div class="flex items-center justify-between">
            <span class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold">
              {{ activeRegionInfo.category }}
            </span>
            <span class="px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold bg-cyan-950/80 text-cyan-300 border border-cyan-500/40">
              HRP: {{ activeRegionInfo.hazardBadge }}
            </span>
          </div>

          <h3 class="text-lg font-bold text-white">
            {{ activeRegionInfo.name }}
          </h3>

          <p class="text-xs text-gray-300 leading-relaxed">
            {{ activeRegionInfo.clinicalSummary }}
          </p>
        </div>

        <!-- Spaceflight Pathology Explanation -->
        <div class="p-3.5 rounded-xl bg-blue-950/20 border border-blue-500/30 text-xs leading-relaxed text-blue-200 space-y-1">
          <div class="flex items-center gap-1.5 font-bold font-mono text-blue-300">
            <Info class="w-4 h-4 text-cyan-400 shrink-0" />
            <span>Spaceflight Physiological Mechanism:</span>
          </div>
          <p class="font-sans text-gray-300 pl-5">
            {{ activeRegionInfo.spaceflightHazard }}
          </p>
        </div>

        <!-- Linked Symptoms Checklist -->
        <div class="space-y-2 pt-1">
          <div class="text-xs font-mono text-gray-300 font-semibold uppercase tracking-wider">
            Reportable Clinical Symptoms for this Zone:
          </div>

          <div class="space-y-2">
            <div
              v-for="sym in activeRegionInfo.symptoms"
              :key="sym.id"
              class="flex items-center justify-between p-3 rounded-xl border cursor-pointer transition-all text-xs"
              :class="
                isSymptomChecked(sym.id)
                  ? 'bg-amber-500/15 border-amber-500/50 text-amber-200 shadow-sm shadow-amber-500/10'
                  : 'bg-space-bg border-space-border text-gray-300 hover:border-gray-600'
              "
              @click="toggleSymptom(sym.id)"
            >
              <div class="space-y-0.5">
                <div class="font-medium text-white">{{ sym.label }}</div>
                <div class="text-[10px] font-mono text-gray-400">
                  {{ isSymptomChecked(sym.id) ? "Selected • Uncollapses secondary protocol" : "Tap to toggle symptom" }}
                </div>
              </div>

              <div
                class="w-5 h-5 rounded-md border flex items-center justify-center shrink-0 ml-3"
                :class="
                  isSymptomChecked(sym.id)
                    ? 'bg-amber-500 border-amber-400 text-gray-950 font-bold'
                    : 'border-space-border bg-space-surface'
                "
              >
                <Check v-if="isSymptomChecked(sym.id)" class="w-3.5 h-3.5 stroke-[3]" />
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
