<script setup lang="ts">
import { HeartPulse, CheckCircle, ArrowRight, Activity, Layers, ListChecks, BookOpen, Zap, AlertCircle, X, Mic, MicOff } from "lucide-vue-next";
import { useRosterStore } from "~/stores/rosterStore";
import { useAssessments } from "~/composables/useAssessments";
import { useVoiceAssistant } from "~/composables/useVoiceAssistant";
import type {
  DailyHealthForm,
  SecondaryOcularVitals,
  SecondaryRespiratoryVitals,
  SecondaryOrthostaticVitals,
  SecondaryJointVitals
} from "~/types/assessment";
import VitalInputField from "~/components/assessment/VitalInputField.vue";
import PairedBloodPressureField from "~/components/assessment/PairedBloodPressureField.vue";
import SymptomCheckGrid from "~/components/assessment/SymptomCheckGrid.vue";
import ReadinessScoreCard from "~/components/assessment/ReadinessScoreCard.vue";
import HumanBodyMapper from "~/components/assessment/HumanBodyMapper.vue";
import MeasurementGuideModal from "~/components/assessment/MeasurementGuideModal.vue";

// Protocol Panels
import OcularProtocolPanel from "~/components/assessment/protocols/OcularProtocolPanel.vue";
import RespiratoryProtocolPanel from "~/components/assessment/protocols/RespiratoryProtocolPanel.vue";
import OrthostaticProtocolPanel from "~/components/assessment/protocols/OrthostaticProtocolPanel.vue";
import JointProtocolPanel from "~/components/assessment/protocols/JointProtocolPanel.vue";

const route = useRoute();
const rosterStore = useRosterStore();
const { submitDaily, fetchTelemetryPreset, latestResult, isSubmitting, errorDetail } = useAssessments();

const selectedMemberId = ref((route.query.crew_member_id as string) || "");
const selectedMissionId = ref((route.query.mission_id as string) || "");

// Pre-fill nominal baselines state
const isPrefilling = ref(false);
const prefillSuccess = ref(false);

const handlePrefillBaselines = async () => {
  if (!form.crew_member_id) {
    alert("Please select astronaut first.");
    return;
  }
  isPrefilling.value = true;
  try {
    const preset = await fetchTelemetryPreset(form.crew_member_id);
    if (preset) {
      form.heart_rate = preset.heart_rate;
      form.systolic_bp = preset.systolic_bp;
      form.diastolic_bp = preset.diastolic_bp;
      form.body_temperature = preset.body_temperature;
      form.blood_glucose = preset.blood_glucose;
      form.sleep_hours = preset.sleep_hours;
      form.mood_score = preset.mood_score;

      prefillSuccess.value = true;
      setTimeout(() => {
        prefillSuccess.value = false;
      }, 3000);
    }
  } catch (err) {
    console.error("Failed to pre-fill nominal baselines", err);
  } finally {
    isPrefilling.value = false;
  }
};

// View Mode toggle: "map" (Anatomical Body Map) vs "grid" (Quick Checklist)
const symptomViewMode = ref<"map" | "grid">("map");

// Guidance modal state
const isGuidanceModalOpen = ref(false);
const selectedGuidanceVital = ref("tonometry_iop");

const openGuidance = (vitalType: string) => {
  selectedGuidanceVital.value = vitalType;
  isGuidanceModalOpen.value = true;
};

const form = reactive<DailyHealthForm>({
  crew_member_id: "",
  mission_id: "",
  systolic_bp: 120,
  diastolic_bp: 80,
  heart_rate: 68,
  blood_glucose: 95,
  body_temperature: 36.8,
  sleep_hours: 7.5,
  mood_score: 8,
  symptoms: [],
  anatomical_regions_flagged: [],
  ocular_vitals: {
    iop_right_eye_mmhg: 16.0,
    iop_left_eye_mmhg: 16.0,
    near_acuity_logmar: 0.0,
    amsler_grid_scotoma: false
  },
  respiratory_vitals: {
    spo2_percentage: 98.0,
    respiratory_rate_bpm: 14,
    perfusion_index: 2.5
  },
  orthostatic_vitals: {
    supine_systolic_bp: 118,
    supine_diastolic_bp: 78,
    supine_heart_rate: 64,
    standing_systolic_bp: 112,
    standing_diastolic_bp: 76,
    standing_heart_rate: 74,
    delta_heart_rate: 10,
    delta_systolic_bp: 6
  },
  joint_vitals: {
    joint_location: "Right Shoulder",
    range_of_motion_percent: 100.0,
    circumference_delta_cm: 0.0,
    pocus_effusion_detected: false
  }
});

// Protocol Active Flags (Dynamic Expansion)
const isOcularProtocolActive = computed(() => {
  return (
    form.symptoms.includes("SANS_OCULAR_PRESSURE") ||
    route.query.protocol === "ocular"
  );
});

const isRespiratoryProtocolActive = computed(() => {
  return (
    form.symptoms.includes("RESPIRATORY_IRRITATION") ||
    route.query.protocol === "respiratory"
  );
});

const isOrthostaticProtocolActive = computed(() => {
  return (
    form.symptoms.includes("ORTHOSTATIC_DIZZINESS") ||
    route.query.protocol === "orthostatic"
  );
});

const isJointProtocolActive = computed(() => {
  return (
    form.symptoms.includes("MUSCULOSKELETAL_PAIN") ||
    form.symptoms.includes("EVA_JOINT_TRAUMA") ||
    route.query.protocol === "joint"
  );
});

const hasAnySecondaryProtocol = computed(() => {
  return (
    isOcularProtocolActive.value ||
    isRespiratoryProtocolActive.value ||
    isOrthostaticProtocolActive.value ||
    isJointProtocolActive.value
  );
});

// Hands-free voice AI vital autofill listener (FE-016)
const handleVitalRecordedEvent = (event: Event) => {
  const customEvent = event as CustomEvent;
  if (!customEvent.detail) return;
  const { vital_type, data } = customEvent.detail;

  if (vital_type === "tonometry_iop" || (data && "iop_right_eye_mmhg" in data)) {
    if (!form.symptoms.includes("SANS_OCULAR_PRESSURE")) {
      form.symptoms.push("SANS_OCULAR_PRESSURE");
    }
    if (!form.ocular_vitals) {
      form.ocular_vitals = { iop_right_eye_mmhg: 16, iop_left_eye_mmhg: 16 };
    }
    if (data.iop_right_eye_mmhg !== undefined) {
      form.ocular_vitals.iop_right_eye_mmhg = Number(data.iop_right_eye_mmhg);
    }
    if (data.iop_left_eye_mmhg !== undefined) {
      form.ocular_vitals.iop_left_eye_mmhg = Number(data.iop_left_eye_mmhg);
    }
    if (data.near_acuity_logmar !== undefined) {
      form.ocular_vitals.near_acuity_logmar = Number(data.near_acuity_logmar);
    }
  } else if (vital_type === "pulse_oximetry_spo2" || (data && "spo2_percentage" in data)) {
    if (!form.symptoms.includes("RESPIRATORY_IRRITATION")) {
      form.symptoms.push("RESPIRATORY_IRRITATION");
    }
    if (!form.respiratory_vitals) {
      form.respiratory_vitals = { spo2_percentage: 98, respiratory_rate_bpm: 14 };
    }
    if (data.spo2_percentage !== undefined) {
      form.respiratory_vitals.spo2_percentage = Number(data.spo2_percentage);
    }
    if (data.respiratory_rate_bpm !== undefined) {
      form.respiratory_vitals.respiratory_rate_bpm = Number(data.respiratory_rate_bpm);
    }
  } else if (vital_type === "blood_pressure" || (data && ("systolic_bp" in data || "systolic" in data))) {
    const sbp = data.systolic_bp ?? data.systolic;
    const dbp = data.diastolic_bp ?? data.diastolic;
    if (sbp !== undefined) form.systolic_bp = Number(sbp);
    if (dbp !== undefined) form.diastolic_bp = Number(dbp);
  } else if (vital_type === "heart_rate" || (data && ("heart_rate" in data || "bpm" in data))) {
    const hr = data.heart_rate ?? data.bpm;
    if (hr !== undefined) form.heart_rate = Number(hr);
  } else if (vital_type === "body_temperature" || (data && ("body_temperature" in data || "temperature" in data))) {
    const temp = data.body_temperature ?? data.temperature;
    if (temp !== undefined) form.body_temperature = Number(temp);
  } else if (vital_type === "blood_glucose" || (data && ("blood_glucose" in data || "glucose" in data))) {
    const glucose = data.blood_glucose ?? data.glucose;
    if (glucose !== undefined) form.blood_glucose = Number(glucose);
  }
};

// FE-020 & FE-021: In-Page Voice Dictation & Batch Vitals Autofill
const { isListening, toggleDictation, activeCrewMemberId, activeMissionId } = useVoiceAssistant();

watch(
  () => form.crew_member_id,
  (newId) => {
    if (newId) activeCrewMemberId.value = newId;
  },
  { immediate: true }
);

watch(
  () => form.mission_id,
  (newId) => {
    if (newId) activeMissionId.value = newId;
  },
  { immediate: true }
);

const highlightedFields = ref<Record<string, boolean>>({});

const triggerHighlight = (fieldName: string) => {
  highlightedFields.value[fieldName] = true;
  setTimeout(() => {
    highlightedFields.value[fieldName] = false;
  }, 2000);
};

const handleBatchVitalsRecorded = (event: Event) => {
  const customEvent = event as CustomEvent;
  const data = customEvent.detail;
  if (!data) return;

  if (data.heart_rate !== undefined && data.heart_rate !== null) {
    form.heart_rate = Number(data.heart_rate);
    triggerHighlight("heart_rate");
  }
  if (data.systolic_bp !== undefined && data.systolic_bp !== null) {
    form.systolic_bp = Number(data.systolic_bp);
    triggerHighlight("blood_pressure");
  }
  if (data.diastolic_bp !== undefined && data.diastolic_bp !== null) {
    form.diastolic_bp = Number(data.diastolic_bp);
    triggerHighlight("blood_pressure");
  }
  if (data.body_temperature !== undefined && data.body_temperature !== null) {
    form.body_temperature = Number(data.body_temperature);
    triggerHighlight("body_temperature");
  }
  if (data.blood_glucose !== undefined && data.blood_glucose !== null) {
    form.blood_glucose = Number(data.blood_glucose);
    triggerHighlight("blood_glucose");
  }
  if (data.sleep_hours !== undefined && data.sleep_hours !== null) {
    form.sleep_hours = Number(data.sleep_hours);
    triggerHighlight("sleep_hours");
  }
  if (data.mood_score !== undefined && data.mood_score !== null) {
    form.mood_score = Number(data.mood_score);
    triggerHighlight("mood_score");
  }
  if (Array.isArray(data.symptoms) && data.symptoms.length > 0) {
    for (const symptom of data.symptoms) {
      if (!form.symptoms.includes(symptom)) {
        form.symptoms.push(symptom);
      }
    }
  }
};

const handleVoiceSubmitRequested = () => {
  if (!isSubmitting.value) {
    handleSubmit();
  }
};

onMounted(async () => {
  if (typeof window !== "undefined") {
    window.addEventListener("vital-recorded", handleVitalRecordedEvent);
    window.addEventListener("vitals-batch-recorded", handleBatchVitalsRecorded);
    window.addEventListener("submit-assessment-requested", handleVoiceSubmitRequested);
  }

  await Promise.all([
    rosterStore.fetchMissions(),
    rosterStore.fetchMembers()
  ]);

  if (selectedMemberId.value) {
    form.crew_member_id = selectedMemberId.value;
  } else if (rosterStore.members.length > 0) {
    form.crew_member_id = rosterStore.members[0].id;
  }

  if (selectedMissionId.value) {
    form.mission_id = selectedMissionId.value;
  } else if (rosterStore.missions.length > 0) {
    form.mission_id = rosterStore.missions[0].id;
  }
});

onUnmounted(() => {
  if (typeof window !== "undefined") {
    window.removeEventListener("vital-recorded", handleVitalRecordedEvent);
    window.removeEventListener("vitals-batch-recorded", handleBatchVitalsRecorded);
    window.removeEventListener("submit-assessment-requested", handleVoiceSubmitRequested);
  }
});

const currentMember = computed(() => {
  return rosterStore.members.find((m) => m.id === form.crew_member_id);
});

const handleSubmit = async () => {
  if (!form.crew_member_id || !form.mission_id) {
    alert("Please select astronaut and mission.");
    return;
  }

  // Package payload with active secondary protocols
  const payload: DailyHealthForm = {
    crew_member_id: form.crew_member_id,
    mission_id: form.mission_id,
    systolic_bp: form.systolic_bp,
    diastolic_bp: form.diastolic_bp,
    heart_rate: form.heart_rate,
    blood_glucose: form.blood_glucose,
    body_temperature: form.body_temperature,
    sleep_hours: form.sleep_hours,
    mood_score: form.mood_score,
    symptoms: [...form.symptoms],
    anatomical_regions_flagged: [...(form.anatomical_regions_flagged || [])]
  };

  if (isOcularProtocolActive.value && form.ocular_vitals) {
    payload.ocular_vitals = { ...form.ocular_vitals };
  }
  if (isRespiratoryProtocolActive.value && form.respiratory_vitals) {
    payload.respiratory_vitals = { ...form.respiratory_vitals };
  }
  if (isOrthostaticProtocolActive.value && form.orthostatic_vitals) {
    payload.orthostatic_vitals = { ...form.orthostatic_vitals };
  }
  if (isJointProtocolActive.value && form.joint_vitals) {
    payload.joint_vitals = { ...form.joint_vitals };
  }

  await submitDaily(payload);
};
</script>

<template>
  <div class="max-w-4xl mx-auto space-y-6">
    <!-- Header -->
    <div class="pb-4 border-b border-space-border">
      <div class="flex items-center gap-3">
        <div class="p-2.5 rounded-xl bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
          <HeartPulse class="w-6 h-6" />
        </div>
        <div>
          <h1 class="text-2xl font-bold tracking-tight text-white">
            Daily Health Assessment
          </h1>
          <p class="text-xs font-mono text-gray-400 mt-1">
            24-hour physiological telemetry, circadian logs, and guided spaceflight clinical protocols
          </p>
        </div>
      </div>
    </div>

    <!-- Latest Result Banner if submitted -->
    <ReadinessScoreCard
      v-if="latestResult && latestResult.assessment_type === 'DAILY'"
      :result="latestResult"
    />

    <!-- Main Assessment Form -->
    <div class="bg-space-surface border border-space-border rounded-2xl p-6 shadow-xl space-y-6">
      <form class="space-y-6" @submit.prevent="handleSubmit">
        <div
          v-if="errorDetail"
          class="p-4 rounded-xl bg-red-950/60 border border-red-500/50 shadow-lg shadow-red-950/40 flex items-start justify-between gap-3"
          role="alert"
        >
          <div class="flex items-start gap-3">
            <div class="p-2 rounded-lg bg-red-500/20 text-red-400 border border-red-500/30 shrink-0 mt-0.5">
              <AlertCircle class="w-5 h-5" />
            </div>
            <div class="space-y-1">
              <h4 class="text-sm font-semibold text-red-200">
                Assessment Telemetry Validation Notice
              </h4>
              <p class="text-xs text-red-300/90 whitespace-pre-line leading-relaxed">
                {{ errorDetail }}
              </p>
            </div>
          </div>
          <button
            type="button"
            class="text-red-400 hover:text-red-200 transition-colors p-1"
            title="Dismiss notification"
            @click="errorDetail = null"
          >
            <X class="w-4 h-4" />
          </button>
        </div>

        <!-- Astronaut & Mission Selectors -->
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 p-4 rounded-xl bg-space-bg/60 border border-space-border/60">
          <div>
            <label class="block text-xs font-mono text-gray-300 mb-1">Evaluating Astronaut *</label>
            <select
              v-model="form.crew_member_id"
              required
              class="w-full bg-space-surface border border-space-border rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-cyan-500 font-mono"
            >
              <option value="">-- Select Astronaut --</option>
              <option
                v-for="m in rosterStore.members"
                :key="m.id"
                :value="m.id"
              >
                {{ m.callsign }} — {{ m.name }} ({{ m.role }})
              </option>
            </select>
          </div>

          <div>
            <label class="block text-xs font-mono text-gray-300 mb-1">Mission Context *</label>
            <select
              v-model="form.mission_id"
              required
              class="w-full bg-space-surface border border-space-border rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-cyan-500 font-mono"
            >
              <option value="">-- Select Mission --</option>
              <option
                v-for="m in rosterStore.missions"
                :key="m.id"
                :value="m.id"
              >
                {{ m.name }} ({{ m.phase }})
              </option>
            </select>
          </div>
        </div>

        <!-- Baseline Vitals Input Grid with Guidance Action Links -->
        <div class="space-y-3">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold">
              1. Physiological Telemetry
            </h3>
            <div class="flex items-center gap-2">
              <span
                v-if="prefillSuccess"
                class="text-[11px] font-mono text-emerald-400 bg-emerald-950/60 border border-emerald-500/40 px-2 py-0.5 rounded animate-pulse"
              >
                Nominal Baselines Synced
              </span>
              <button
                type="button"
                class="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-cyan-950/80 hover:bg-cyan-900 text-cyan-300 border border-cyan-500/50 hover:border-cyan-400 text-xs font-mono transition-colors shadow-sm cursor-pointer disabled:opacity-50"
                :disabled="isPrefilling || !form.crew_member_id"
                title="Pre-fill form with astronaut nominal baselines"
                @click="handlePrefillBaselines"
              >
                <Zap class="w-3.5 h-3.5 text-cyan-400" />
                <span>{{ isPrefilling ? "Syncing..." : "⚡ Pre-fill Nominal Baselines" }}</span>
              </button>

              <!-- In-Page Voice Telemetry Dictation Button (FE-020) -->
              <button
                type="button"
                class="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg border text-xs font-mono transition-all cursor-pointer shadow-sm"
                :class="
                  isListening
                    ? 'bg-red-950/80 border-red-500/80 text-red-200 animate-pulse'
                    : 'bg-cyan-950/80 hover:bg-cyan-900 border-cyan-500/50 text-cyan-300'
                "
                title="Toggle in-page voice telemetry dictation"
                @click="toggleDictation"
              >
                <Mic v-if="!isListening" class="w-3.5 h-3.5 text-cyan-400" />
                <MicOff v-else class="w-3.5 h-3.5 text-red-400" />
                <span>{{ isListening ? "Listening... (Speak Now)" : "🎙 Voice Dictation" }}</span>
              </button>
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <!-- 1. Resting Heart Rate -->
            <div
              class="rounded-xl p-2 transition-all duration-300"
              :class="{
                'ring-2 ring-emerald-400 bg-emerald-950/20 shadow-lg shadow-emerald-500/10': highlightedFields['heart_rate']
              }"
            >
              <VitalInputField
                v-model="form.heart_rate"
                label="Resting Heart Rate"
                unit="bpm"
                guidance-type="heart_rate"
                :baseline="currentMember?.baselines?.resting_heart_rate"
                :min="40"
                :max="180"
                helper-text="Optical bio-harness"
                @open-guidance="openGuidance"
              />
            </div>

            <!-- 2. Paired Blood Pressure -->
            <div
              class="rounded-xl p-2 transition-all duration-300"
              :class="{
                'ring-2 ring-emerald-400 bg-emerald-950/20 shadow-lg shadow-emerald-500/10': highlightedFields['blood_pressure']
              }"
            >
              <PairedBloodPressureField
                v-model:systolic-value="form.systolic_bp"
                v-model:diastolic-value="form.diastolic_bp"
                :baseline-systolic="currentMember?.baselines?.blood_pressure_systolic"
                :baseline-diastolic="currentMember?.baselines?.blood_pressure_diastolic"
                helper-text="Brachial arterial cuff"
                @open-guidance="openGuidance"
              />
            </div>

            <!-- 3. Core Body Temperature -->
            <div
              class="rounded-xl p-2 transition-all duration-300"
              :class="{
                'ring-2 ring-emerald-400 bg-emerald-950/20 shadow-lg shadow-emerald-500/10': highlightedFields['body_temperature']
              }"
            >
              <VitalInputField
                v-model="form.body_temperature"
                label="Core Body Temp"
                unit="°C"
                guidance-type="body_temperature"
                :min="35"
                :max="42"
                :step="0.1"
                helper-text="Ear / temporal sensor"
                @open-guidance="openGuidance"
              />
            </div>

            <!-- 4. Fasting Blood Glucose -->
            <div
              class="rounded-xl p-2 transition-all duration-300"
              :class="{
                'ring-2 ring-emerald-400 bg-emerald-950/20 shadow-lg shadow-emerald-500/10': highlightedFields['blood_glucose']
              }"
            >
              <VitalInputField
                v-model="form.blood_glucose"
                label="Fasting Glucose"
                unit="mg/dL"
                guidance-type="blood_glucose"
                :min="50"
                :max="300"
                helper-text="Capillary glucometer"
                @open-guidance="openGuidance"
              />
            </div>
          </div>
        </div>

        <!-- Sleep & Mood Section -->
        <div class="space-y-3 pt-4 border-t border-space-border">
          <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold">
            2. Circadian Sleep & Psychological Readiness
          </h3>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div
              class="rounded-xl p-2 transition-all duration-300"
              :class="{
                'ring-2 ring-emerald-400 bg-emerald-950/20 shadow-lg shadow-emerald-500/10': highlightedFields['sleep_hours']
              }"
            >
              <VitalInputField
                v-model="form.sleep_hours"
                label="Sleep Duration (Last 24h)"
                unit="hrs"
                :baseline="currentMember?.baselines?.target_sleep_hours"
                :min="0"
                :max="24"
                :step="0.5"
              />
            </div>

            <div
              class="space-y-1.5 rounded-xl p-2 transition-all duration-300"
              :class="{
                'ring-2 ring-emerald-400 bg-emerald-950/20 shadow-lg shadow-emerald-500/10': highlightedFields['mood_score']
              }"
            >
              <div class="flex items-center justify-between text-xs font-mono">
                <label class="text-gray-300 font-medium">Perceived Mood & Stress (1 - 10)</label>
                <span class="text-cyan-400 font-bold">{{ form.mood_score }} / 10</span>
              </div>
              <input
                v-model.number="form.mood_score"
                type="range"
                min="1"
                max="10"
                class="w-full h-2 bg-space-bg rounded-lg appearance-none cursor-pointer accent-cyan-500"
              />
              <div class="flex justify-between text-[10px] font-mono text-gray-500">
                <span>Severe Distress (1)</span>
                <span>Optimal Morale (10)</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Section 3: Interactive Anatomical Body Map & Symptoms Review -->
        <div class="space-y-3 pt-4 border-t border-space-border">
          <div class="flex items-center justify-between">
            <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold">
              3. Microgravity Anatomical & Symptom Review
            </h3>

            <!-- View Switcher (Body Map vs Checklist) -->
            <div class="flex items-center rounded-lg bg-space-bg p-0.5 border border-space-border">
              <button
                type="button"
                class="px-2.5 py-1 text-xs font-mono rounded-md flex items-center gap-1.5 transition-all"
                :class="
                  symptomViewMode === 'map'
                    ? 'bg-cyan-600 text-white font-semibold shadow'
                    : 'text-gray-400 hover:text-gray-200'
                "
                @click="symptomViewMode = 'map'"
              >
                <Layers class="w-3.5 h-3.5" />
                <span>Anatomical Body Map</span>
              </button>

              <button
                type="button"
                class="px-2.5 py-1 text-xs font-mono rounded-md flex items-center gap-1.5 transition-all"
                :class="
                  symptomViewMode === 'grid'
                    ? 'bg-cyan-600 text-white font-semibold shadow'
                    : 'text-gray-400 hover:text-gray-200'
                "
                @click="symptomViewMode = 'grid'"
              >
                <ListChecks class="w-3.5 h-3.5" />
                <span>Quick Checklist</span>
              </button>
            </div>
          </div>

          <!-- Body Map View -->
          <HumanBodyMapper
            v-if="symptomViewMode === 'map'"
            v-model="form.symptoms"
            :flagged-regions="form.anatomical_regions_flagged"
          />

          <!-- Quick Checklist View -->
          <SymptomCheckGrid
            v-else
            v-model="form.symptoms"
          />
        </div>

        <!-- Section 4: Dynamic Secondary Vital Protocols (Reactive Expansion Area) -->
        <div v-if="hasAnySecondaryProtocol" class="space-y-4 pt-4 border-t border-space-border">
          <div class="flex items-center justify-between">
            <div class="flex items-center gap-2">
              <Activity class="w-4 h-4 text-cyan-400" />
              <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold">
                4. Triggered Secondary Clinical Protocols
              </h3>
            </div>
            <span class="text-[11px] font-mono text-amber-300">
              Triggered by active symptom indicators or query parameters
            </span>
          </div>

          <!-- Ocular / SANS Panel -->
          <Transition name="fade">
            <OcularProtocolPanel
              v-if="isOcularProtocolActive"
              v-model="form.ocular_vitals"
              @open-guidance="openGuidance"
            />
          </Transition>

          <!-- Respiratory Protocol Panel -->
          <Transition name="fade">
            <RespiratoryProtocolPanel
              v-if="isRespiratoryProtocolActive"
              v-model="form.respiratory_vitals"
              @open-guidance="openGuidance"
            />
          </Transition>

          <!-- Orthostatic Stand Test Panel -->
          <Transition name="fade">
            <OrthostaticProtocolPanel
              v-if="isOrthostaticProtocolActive"
              v-model="form.orthostatic_vitals"
              @open-guidance="openGuidance"
            />
          </Transition>

          <!-- Joint Protocol Panel -->
          <Transition name="fade">
            <JointProtocolPanel
              v-if="isJointProtocolActive"
              v-model="form.joint_vitals"
              @open-guidance="openGuidance"
            />
          </Transition>
        </div>

        <!-- Submit Button -->
        <div class="pt-4 border-t border-space-border flex items-center justify-end gap-4">
          <button
            type="submit"
            class="inline-flex items-center gap-2 px-6 py-2.5 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white font-semibold text-sm shadow-xl shadow-cyan-600/20 transition-all disabled:opacity-50"
            :disabled="isSubmitting"
          >
            <span>{{ isSubmitting ? "Evaluating Telemetry..." : "Submit Daily Assessment" }}</span>
            <ArrowRight class="w-4 h-4" />
          </button>
        </div>
      </form>
    </div>

    <!-- Procedural Guidance Modal (FE-015) -->
    <MeasurementGuideModal
      :is-open="isGuidanceModalOpen"
      :vital-type="selectedGuidanceVital"
      @close="isGuidanceModalOpen = false"
      @complete="isGuidanceModalOpen = false"
    />
  </div>
</template>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.25s ease, transform 0.25s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}
</style>
