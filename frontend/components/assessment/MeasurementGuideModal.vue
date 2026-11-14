<script setup lang="ts">
import {
  X,
  BookOpen,
  CheckCircle,
  AlertTriangle,
  Clock,
  ArrowRight,
  ArrowLeft,
  Shield,
  Layers,
  Wrench
} from "lucide-vue-next";
import type { VitalGuidanceResponse, MeasurementGuidanceStep } from "~/types/assessment";
import StepCountdownTimer from "./StepCountdownTimer.vue";

const props = withDefaults(
  defineProps<{
    isOpen: boolean;
    vitalType: string;
  }>(),
  {
    isOpen: false,
    vitalType: "tonometry_iop"
  }
);

const emit = defineEmits<{
  (e: "close"): void;
  (e: "complete"): void;
}>();

const { fetchApi } = useApiClient();

const currentStepIndex = ref(0);
const guidanceData = ref<VitalGuidanceResponse | null>(null);
const isLoading = ref(false);
const error = ref<string | null>(null);

// Complete offline fallback dictionary for all 8 vital types
const FALLBACK_GUIDANCE: Record<string, VitalGuidanceResponse> = {
  tonometry_iop: {
    vital_type: "tonometry_iop",
    display_title: "Rebound Tonometry (Intraocular Pressure)",
    description: "Measurement of intraocular pressure to evaluate optic nerve sheath congestion and SANS cephalic fluid shift.",
    target_hazard: "SANS_NEURO_OCULAR",
    nominal_range_label: "10.0 - 21.0 mmHg",
    equipment_list: [
      "Handheld Rebound Tonometer (Kit Alpha - Drawer 2)",
      "Sterile Single-Use Probe Tip",
      "Alcohol Prep Pad",
      "Calibration Check Target"
    ],
    total_estimated_minutes: 4,
    steps: [
      {
        step_number: 1,
        title: "Sterile Probe Loading",
        instruction: "Unwrap single-use probe cartridge without touching magnetized tip. Insert probe into central collar until positive mechanical click.",
        equipment_needed: ["Rebound Tonometer", "Sterile Probe Tip"],
        anatomical_focus: "Central Cornea",
        caution_note: "Do not touch the sterilized tip to prevent bacterial keratitis.",
        microgravity_technique: "Tether the probe packaging to velcro workmat before opening to avoid free-floating debris."
      },
      {
        step_number: 2,
        title: "Astronaut Seated Stabilization",
        instruction: "Seat astronaut with lower limb restraints locked. Direct patient gaze straight forward toward green fixation ring.",
        equipment_needed: ["Foot Restraints"],
        anatomical_focus: "Horizontal Visual Axis",
        caution_note: "Patient must avoid Valsalva maneuver or neck flexion which artificially spikes IOP.",
        microgravity_technique: "Firmly brace operator forearm against module frame for micro-tremor suppression."
      },
      {
        step_number: 3,
        title: "Perpendicular Corneal Alignment",
        instruction: "Position device 4 to 8 mm from central cornea. Align internal LED ring until solid green illumination is achieved.",
        equipment_needed: ["Rebound Tonometer"],
        anatomical_focus: "Central Cornea (0° Angle)",
        caution_note: "If LED shows amber or red, distance or tilt is incorrect.",
        microgravity_technique: "Ensure steady floating posture to maintain constant 5 mm standoff distance."
      },
      {
        step_number: 4,
        title: "Rapid Measurement Actuation",
        instruction: "Press and hold measurement trigger. Device will execute 6 rapid micro-rebounds and produce an audible double confirmation chime.",
        equipment_needed: ["Rebound Tonometer"],
        anatomical_focus: "Right Eye (OD)",
        caution_note: "Patient should maintain steady gaze without blinking during rapid actuation.",
        microgravity_technique: "Record right eye reading (OD) before repeating sequence on left eye (OS)."
      },
      {
        step_number: 5,
        title: "Bilateral Log & Probe Ejection",
        instruction: "Record IOP for both eyes. Press probe ejector button over medical waste receptacle. Inspect display for low standard deviation (< 1.2).",
        equipment_needed: ["Biohazard Disposal"],
        anatomical_focus: "Bilateral Optic Globus",
        microgravity_technique: "Cover ejection port with disposal pouch to prevent airborne probe rebound."
      }
    ]
  },
  pulse_oximetry_spo2: {
    vital_type: "pulse_oximetry_spo2",
    display_title: "Pulse Oximetry (SpO2 & Heart Rate)",
    description: "Assessment of arterial hemoglobin oxygen saturation and peripheral perfusion in pressurized cabin environments.",
    target_hazard: "HOSTILE_CLOSED_ENVIRONMENT",
    nominal_range_label: "SpO2 ≥ 96.0%, RR 12 - 18 bpm",
    equipment_list: [
      "Clinical Dual-Wavelength Pulse Oximeter",
      "Alcohol Surface Wipe"
    ],
    total_estimated_minutes: 2,
    steps: [
      {
        step_number: 1,
        title: "Sensor Preparation & Cleaning",
        instruction: "Wipe optical diode sensor window with alcohol wipe. Allow to air-dry completely.",
        equipment_needed: ["Pulse Oximeter", "Alcohol Wipe"],
        anatomical_focus: "Non-dominant index or middle finger",
        microgravity_technique: "Ensure device lanyard is looped around wrist."
      },
      {
        step_number: 2,
        title: "Sensor Attachment & Finger Warmth Check",
        instruction: "Insert index finger until fingertip rests against internal stop. If cold peripheral temperature is present, massage hand to restore capillary circulation.",
        equipment_needed: ["Pulse Oximeter"],
        anatomical_focus: "Digital Capillary Bed",
        caution_note: "Excessive suit glove compression or dark nail polish degrades infrared signal.",
        microgravity_technique: "Keep arm motionless at heart level."
      },
      {
        step_number: 3,
        title: "Waveform Stabilization Wait",
        instruction: "Allow 30 seconds for the plethysmographic photoplethysmogram wave to stabilize and perfusion index (PI) to exceed 1.0%.",
        equipment_needed: ["Pulse Oximeter"],
        anatomical_focus: "Radial / Digital Artery",
        timed_seconds: 30,
        caution_note: "Low perfusion (< 0.8%) produces erratic reading artifacts.",
        microgravity_technique: "Breathe normally; avoid breath-holding."
      },
      {
        step_number: 4,
        title: "Metric Logging",
        instruction: "Record stable SpO2% and pulse rate. Verify SpO2 remains ≥ 96.0%.",
        equipment_needed: ["Telemetry Logger"],
        anatomical_focus: "Systemic Circulation",
        microgravity_technique: "Record both SpO2 and perfusion index."
      }
    ]
  },
  orthostatic_stand_test: {
    vital_type: "orthostatic_stand_test",
    display_title: "Orthostatic Stand Challenge Test",
    description: "Evaluation of cardiovascular autonomic baroreflex compensation and postural tachycardia following microgravity exposure.",
    target_hazard: "CARDIOVASCULAR",
    nominal_range_label: "ΔHR < 30 bpm, ΔSBP < 20 mmHg",
    equipment_list: [
      "Automated Blood Pressure Cuff",
      "Continuous Telemetry Heart Rate Strap",
      "Wall Anchor / Foot Restraint Bar"
    ],
    total_estimated_minutes: 9,
    steps: [
      {
        step_number: 1,
        title: "Phase 1: Supine Resting Stabilization",
        instruction: "Rest comfortably in horizontal supine position (or neutral microgravity float) for 5 minutes without physical exertion.",
        equipment_needed: ["HR Monitor"],
        anatomical_focus: "Cardiovascular System",
        timed_seconds: 300,
        caution_note: "Avoid talking or sudden movements during resting equilibration.",
        microgravity_technique: "Float freely with slack tether to eliminate core muscle isometric engagement."
      },
      {
        step_number: 2,
        title: "Phase 2: Baseline Vitals Recording",
        instruction: "Trigger automated blood pressure cuff on left brachial artery. Record baseline supine SBP, DBP, and resting HR.",
        equipment_needed: ["Blood Pressure Cuff"],
        anatomical_focus: "Brachial Artery",
        microgravity_technique: "Keep cuff level with the mid-sternum atrium."
      },
      {
        step_number: 3,
        title: "Phase 3: Active Standing Postural Transition",
        instruction: "Transition smoothly to an upright standing posture with feet secured in floor restraints. Stand fully erect without knee lock.",
        equipment_needed: ["Foot Restraints"],
        anatomical_focus: "Lower Extremity Venous Return",
        caution_note: "Immediately report any presyncope, dizziness, or peripheral tunnel vision.",
        microgravity_technique: "Secure instep straps firmly to anchor feet to floor grid."
      },
      {
        step_number: 4,
        title: "Phase 4: 3-Minute Orthostatic Challenge Wait",
        instruction: "Maintain upright standing posture for 3 minutes to permit gravitational venous pooling and baroreflex compensation.",
        equipment_needed: ["Continuous Telemetry"],
        anatomical_focus: "Baroreceptor Reflex",
        timed_seconds: 180,
        caution_note: "Do not cross legs or perform calf pumping exercises during the test.",
        microgravity_technique: "Keep upper body relaxed with arms at side."
      },
      {
        step_number: 5,
        title: "Phase 5: Standing Vitals & Delta Analysis",
        instruction: "Measure standing blood pressure and heart rate. Review calculated ΔHR and ΔSBP on the protocol panel.",
        equipment_needed: ["Blood Pressure Cuff"],
        anatomical_focus: "Cardiovascular Autonomic System",
        caution_note: "ΔHR ≥ 30 bpm flags Postural Orthostatic Tachycardia Syndrome (POTS).",
        microgravity_technique: "Sit down immediately if dizziness or nausea occurs."
      }
    ]
  },
  joint_ultrasound_rom: {
    vital_type: "joint_ultrasound_rom",
    display_title: "Bedside POCUS Joint Ultrasound & ROM",
    description: "Ultrasound assessment for joint capsule effusion, microgravity cartilage decompression, and active mobility range.",
    target_hazard: "BIOMECHANICS_EVA",
    nominal_range_label: "No effusion detected, ROM ≥ 70%",
    equipment_list: [
      "Portable Ultrasound Transducer (Linear Probe 12 MHz)",
      "Sterile Ultrasound Acoustic Gel",
      "Goniometer / Joint ROM Ruler",
      "Sanitizing Wipe"
    ],
    total_estimated_minutes: 5,
    steps: [
      {
        step_number: 1,
        title: "Transducer Preparation & Acoustic Gel",
        instruction: "Connect high-frequency linear ultrasound probe to tablet. Apply bubble-free acoustic gel onto transducer acoustic window.",
        equipment_needed: ["Linear Ultrasound Probe", "Acoustic Gel"],
        anatomical_focus: "Joint Articulation",
        microgravity_technique: "Keep gel bottle inverted and dispense slowly to prevent air bubbles."
      },
      {
        step_number: 2,
        title: "Longitudinal Synovial Capsule Scan",
        instruction: "Place probe in longitudinal orientation across target joint capsule (e.g. suprapatellar pouch or subacromial space). Scan for anechoic fluid pockets.",
        equipment_needed: ["Ultrasound Probe"],
        anatomical_focus: "Suprapatellar / Subacromial Bursa",
        caution_note: "Avoid excessive probe pressure that compresses hypoechoic joint fluid out of the viewing plane.",
        microgravity_technique: "Anchor hand against patient limb to stabilize probe angle."
      },
      {
        step_number: 3,
        title: "Active Range of Motion (ROM) Quantification",
        instruction: "Ask astronaut to perform active flexion and extension through maximal tolerable joint arc. Record estimated percentage compared to nominal 100%.",
        equipment_needed: ["Goniometer"],
        anatomical_focus: "Active Joint Arc",
        caution_note: "Stop immediately if sharp pinching or crepitus is reported.",
        microgravity_technique: "Measure without resistance against suit bearings."
      }
    ]
  },
  blood_pressure: {
    vital_type: "blood_pressure",
    display_title: "Automated Brachial Blood Pressure",
    description: "Measurement of arterial systolic and diastolic pressure at heart level.",
    target_hazard: "CARDIOVASCULAR",
    nominal_range_label: "90 - 130 / 60 - 85 mmHg",
    equipment_list: ["Automated Oscillometric BP Cuff"],
    total_estimated_minutes: 3,
    steps: [
      {
        step_number: 1,
        title: "Cuff Placement",
        instruction: "Wrap cuff around bare upper arm 2 cm above antecubital fossa. Align arterial marker with brachial pulse.",
        equipment_needed: ["BP Cuff"],
        anatomical_focus: "Left Brachial Artery",
        microgravity_technique: "Fasten velcro snugly with room for one finger underneath."
      },
      {
        step_number: 2,
        title: "Stabilization Wait",
        instruction: "Rest arm quietly at heart level for 60 seconds before initiating cuff inflation.",
        equipment_needed: ["BP Cuff"],
        anatomical_focus: "Heart Level",
        timed_seconds: 60,
        microgravity_technique: "Support elbow on armrest to prevent isometric contraction."
      },
      {
        step_number: 3,
        title: "Measurement Execution",
        instruction: "Press start. Maintain silence and avoid arm movement until cuff fully deflates.",
        equipment_needed: ["BP Cuff"],
        anatomical_focus: "Brachial Pulse",
        microgravity_technique: "Record systolic and diastolic pressure."
      }
    ]
  },
  heart_rate: {
    vital_type: "heart_rate",
    display_title: "Resting Heart Rate Stabilization",
    description: "Measurement of baseline resting chronotropic cardiac tone.",
    target_hazard: "CARDIOVASCULAR",
    nominal_range_label: "50 - 90 bpm",
    equipment_list: ["Chest Lead ECG or Bioharness Strap"],
    total_estimated_minutes: 2,
    steps: [
      {
        step_number: 1,
        title: "Sensor Contact Verification",
        instruction: "Ensure telemetry strap electrodes have firm conductive contact with skin below pectoralis muscles.",
        equipment_needed: ["Telemetry Strap"],
        anatomical_focus: "Precordium",
        microgravity_technique: "Moisten conductive pads with water if dry."
      },
      {
        step_number: 2,
        title: "Resting Wait",
        instruction: "Rest quietly without talking for 60 seconds to obtain a stable resting heart rate.",
        equipment_needed: ["Bioharness"],
        anatomical_focus: "Sinus Node",
        timed_seconds: 60,
        microgravity_technique: "Breathe evenly in slow relaxed cycles."
      }
    ]
  },
  body_temperature: {
    vital_type: "body_temperature",
    display_title: "Core Body Temperature (Infrared Tympanic)",
    description: "Assessment of core circadian thermoregulation and spaceflight fever screening.",
    target_hazard: "HOSTILE_CLOSED_ENVIRONMENT",
    nominal_range_label: "36.2 - 37.5 °C",
    equipment_list: ["Infrared Tympanic Thermometer", "Single-Use Disposable Lens Filter"],
    total_estimated_minutes: 1,
    steps: [
      {
        step_number: 1,
        title: "Clean Probe Filter Placement",
        instruction: "Attach a clean single-use lens filter onto the probe tip until clicked.",
        equipment_needed: ["Tympanic Thermometer", "Lens Filter"],
        anatomical_focus: "Tympanic Membrane",
        microgravity_technique: "Discard filter directly into waste pouch."
      },
      {
        step_number: 2,
        title: "Ear Canal Insertion & Reading",
        instruction: "Gently pull auricle posterior-superiorly to straighten external acoustic meatus. Insert probe snugly and press activation trigger.",
        equipment_needed: ["Tympanic Thermometer"],
        anatomical_focus: "Tympanic Membrane / Carotid Blood Flow",
        microgravity_technique: "Ensure steady hand contact with astronaut temple."
      }
    ]
  },
  blood_glucose: {
    vital_type: "blood_glucose",
    display_title: "Capillary Blood Glucose (Glucometer)",
    description: "Measurement of fasting capillary blood glucose for metabolic and nutritional monitoring.",
    target_hazard: "NUTRITION_METABOLIC",
    nominal_range_label: "70.0 - 115.0 mg/dL",
    equipment_list: ["Capillary Glucometer", "Test Strip", "Micro-Lancet Device", "Alcohol Swab"],
    total_estimated_minutes: 3,
    steps: [
      {
        step_number: 1,
        title: "Sterile Finger Prep & Lancet Loading",
        instruction: "Clean lateral fingertip with alcohol pad. Load sterile lancet into device.",
        equipment_needed: ["Lancet", "Alcohol Swab"],
        anatomical_focus: "Lateral Fingertip",
        microgravity_technique: "Tether strip vial before opening to prevent floating test strips."
      },
      {
        step_number: 2,
        title: "Capillary Blood Sample Aspiration",
        instruction: "Trigger lancet against lateral fingertip. Apply gentle pressure to form single blood droplet. Touch test strip capillary channel to droplet until fill chime sounds.",
        equipment_needed: ["Glucometer", "Test Strip"],
        anatomical_focus: "Capillary Drop",
        caution_note: "Contain blood droplet immediately to avoid microgravity droplet detachment.",
        microgravity_technique: "Immediately cover puncture with sterile gauze."
      }
    ]
  }
};

const loadGuidance = async () => {
  if (!props.vitalType) return;
  currentStepIndex.value = 0;
  guidanceData.value = FALLBACK_GUIDANCE[props.vitalType] || FALLBACK_GUIDANCE.tonometry_iop;

  try {
    const res = await fetchApi<VitalGuidanceResponse>(
      `/api/assessments/guidance/${props.vitalType}`
    );
    if (res && res.steps && res.steps.length > 0) {
      guidanceData.value = res;
    }
  } catch (err: any) {
    // Graceful offline fallback remains active
  }
};

watch(
  () => [props.isOpen, props.vitalType],
  ([newOpen]) => {
    if (newOpen) {
      loadGuidance();
    }
  },
  { immediate: true }
);

const currentStep = computed<MeasurementGuidanceStep | null>(() => {
  if (!guidanceData.value || !guidanceData.value.steps) return null;
  return guidanceData.value.steps[currentStepIndex.value] || null;
});

const totalSteps = computed(() => guidanceData.value?.steps?.length || 0);
const isLastStep = computed(() => currentStepIndex.value >= totalSteps.value - 1);
const isFirstStep = computed(() => currentStepIndex.value === 0);

const nextStep = () => {
  if (!isLastStep.value) {
    currentStepIndex.value += 1;
  } else {
    emit("complete");
    emit("close");
  }
};

const prevStep = () => {
  if (!isFirstStep.value) {
    currentStepIndex.value -= 1;
  }
};

const handleKeyDown = (e: KeyboardEvent) => {
  if (!props.isOpen) return;
  if (e.key === "Escape") {
    emit("close");
  } else if (e.key === "ArrowRight") {
    nextStep();
  } else if (e.key === "ArrowLeft") {
    prevStep();
  }
};

onMounted(() => {
  if (typeof window !== "undefined") {
    window.addEventListener("keydown", handleKeyDown);
  }
});

onUnmounted(() => {
  if (typeof window !== "undefined") {
    window.removeEventListener("keydown", handleKeyDown);
  }
});
</script>

<template>
  <div
    v-if="isOpen"
    class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md transition-all"
    role="dialog"
    aria-modal="true"
  >
    <div
      class="w-full max-w-2xl bg-space-surface border border-cyan-500/40 rounded-2xl shadow-2xl shadow-cyan-950/80 flex flex-col max-h-[90vh] overflow-hidden transition-all"
    >
      <!-- Modal Header -->
      <div class="p-5 bg-gradient-to-r from-space-surfaceLight to-space-surface border-b border-space-border flex items-center justify-between">
        <div class="flex items-center gap-3">
          <div class="w-9 h-9 rounded-xl bg-cyan-500/20 text-cyan-400 border border-cyan-500/30 flex items-center justify-center">
            <BookOpen class="w-5 h-5" />
          </div>
          <div>
            <h3 class="text-base font-semibold text-white tracking-wide">
              {{ guidanceData?.display_title || "Measurement Guidance Protocol" }}
            </h3>
            <div class="flex items-center gap-2 mt-0.5 text-xs font-mono text-gray-400">
              <span
                v-if="guidanceData?.target_hazard"
                class="px-2 py-0.5 rounded bg-cyan-950/70 border border-cyan-500/40 text-cyan-300 font-semibold"
              >
                HRP: {{ guidanceData.target_hazard }}
              </span>
              <span class="flex items-center gap-1 text-gray-400">
                <Clock class="w-3.5 h-3.5 text-gray-500" />
                ~{{ guidanceData?.total_estimated_minutes || 3 }} min
              </span>
              <span class="text-gray-500">•</span>
              <span class="text-emerald-400 font-semibold">
                Nominal: {{ guidanceData?.nominal_range_label || "Standard" }}
              </span>
            </div>
          </div>
        </div>

        <button
          type="button"
          class="p-2 text-gray-400 hover:text-white rounded-lg hover:bg-space-surfaceLight transition-colors"
          aria-label="Close guidance modal"
          @click="emit('close')"
        >
          <X class="w-5 h-5" />
        </button>
      </div>

      <!-- Equipment Checklist Strip -->
      <div
        v-if="guidanceData?.equipment_list && guidanceData.equipment_list.length > 0"
        class="px-5 py-3 bg-space-bg/60 border-b border-space-border/60"
      >
        <div class="flex items-center gap-2 text-xs font-mono text-gray-300 mb-2">
          <Wrench class="w-3.5 h-3.5 text-cyan-400" />
          <span class="font-semibold uppercase tracking-wider text-[11px] text-cyan-300">
            Required Kit & Tools:
          </span>
        </div>
        <div class="flex flex-wrap gap-2">
          <span
            v-for="(item, idx) in guidanceData.equipment_list"
            :key="idx"
            class="px-2.5 py-1 rounded-md text-xs font-mono bg-space-surfaceLight border border-space-border text-gray-300 flex items-center gap-1.5"
          >
            <CheckCircle class="w-3 h-3 text-cyan-400" />
            {{ item }}
          </span>
        </div>
      </div>

      <!-- Stepper Progress Dots -->
      <div class="px-5 py-2.5 bg-space-surface border-b border-space-border/40 flex items-center justify-between">
        <span class="text-xs font-mono text-gray-400">
          Step {{ currentStepIndex + 1 }} of {{ totalSteps }}
        </span>

        <div class="flex items-center gap-1.5">
          <button
            v-for="(_, idx) in totalSteps"
            :key="idx"
            type="button"
            class="w-6 h-1.5 rounded-full transition-all"
            :class="
              idx === currentStepIndex
                ? 'bg-cyan-400 w-8'
                : idx < currentStepIndex
                ? 'bg-emerald-500'
                : 'bg-space-border'
            "
            :title="`Go to step ${idx + 1}`"
            @click="currentStepIndex = idx"
          />
        </div>
      </div>

      <!-- Step Content Area -->
      <div class="flex-1 p-6 overflow-y-auto space-y-5">
        <div v-if="isLoading" class="text-center py-12 text-cyan-400 font-mono text-xs">
          Loading procedural checklist telemetry...
        </div>

        <div v-else-if="currentStep" class="space-y-4">
          <!-- Step Title -->
          <div class="flex items-start justify-between">
            <div>
              <span class="text-xs font-mono text-cyan-400 uppercase font-semibold">
                Procedure Step {{ currentStep.step_number }}
              </span>
              <h4 class="text-lg font-bold text-white mt-0.5">
                {{ currentStep.title }}
              </h4>
            </div>
            <div
              v-if="currentStep.anatomical_focus"
              class="px-2.5 py-1 rounded-lg text-xs font-mono bg-cyan-950/50 text-cyan-300 border border-cyan-500/30 flex items-center gap-1"
            >
              <Shield class="w-3.5 h-3.5" />
              <span>{{ currentStep.anatomical_focus }}</span>
            </div>
          </div>

          <!-- Main Instruction Card -->
          <div class="p-4 rounded-xl bg-space-surfaceLight border border-space-border text-sm leading-relaxed text-gray-200">
            {{ currentStep.instruction }}
          </div>

          <!-- Microgravity Technique Callout -->
          <div
            v-if="currentStep.microgravity_technique"
            class="p-3 rounded-xl bg-blue-950/30 border border-blue-500/40 text-xs font-mono text-blue-200 flex items-start gap-2.5"
          >
            <Layers class="w-4 h-4 shrink-0 mt-0.5 text-blue-400" />
            <div>
              <span class="font-bold text-blue-300">Zero-G Operational Technique:</span>
              {{ currentStep.microgravity_technique }}
            </div>
          </div>

          <!-- Caution Alert Callout -->
          <div
            v-if="currentStep.caution_note"
            class="p-3 rounded-xl bg-amber-950/30 border border-amber-500/40 text-xs font-mono text-amber-200 flex items-start gap-2.5"
          >
            <AlertTriangle class="w-4 h-4 shrink-0 mt-0.5 text-amber-400" />
            <div>
              <span class="font-bold text-amber-300">Caution & Artifact Prevention:</span>
              {{ currentStep.caution_note }}
            </div>
          </div>

          <!-- Integrated Countdown Timer if timed step -->
          <div v-if="currentStep.timed_seconds" class="pt-2">
            <div class="text-xs font-mono text-center text-cyan-300 mb-2 font-semibold">
              Timed Stabilization Required ({{ currentStep.timed_seconds }} seconds)
            </div>
            <StepCountdownTimer
              :duration-seconds="currentStep.timed_seconds"
              @complete="() => {}"
            />
          </div>
        </div>
      </div>

      <!-- Modal Footer -->
      <div class="p-4 bg-space-surface border-t border-space-border flex items-center justify-between">
        <button
          type="button"
          class="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-space-surfaceLight hover:bg-space-border text-gray-300 font-semibold text-xs font-mono transition-all disabled:opacity-40 disabled:cursor-not-allowed"
          :disabled="isFirstStep"
          @click="prevStep"
        >
          <ArrowLeft class="w-4 h-4" />
          <span>Previous Step</span>
        </button>

        <div class="flex items-center gap-2">
          <button
            type="button"
            class="px-4 py-2.5 rounded-xl bg-space-surface hover:bg-space-surfaceLight text-gray-400 hover:text-white text-xs font-mono transition-colors"
            @click="emit('close')"
          >
            Cancel
          </button>

          <button
            type="button"
            class="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl font-semibold text-xs font-mono text-white shadow-xl transition-all"
            :class="
              isLastStep
                ? 'bg-emerald-600 hover:bg-emerald-500 shadow-emerald-600/20'
                : 'bg-cyan-600 hover:bg-cyan-500 shadow-cyan-600/20'
            "
            @click="nextStep"
          >
            <span>{{ isLastStep ? "Mark Complete & Return" : "Next Step" }}</span>
            <CheckCircle v-if="isLastStep" class="w-4 h-4" />
            <ArrowRight v-else class="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
