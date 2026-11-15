<script setup lang="ts">
import { ShieldCheck, AlertTriangle, ArrowRight, ShieldAlert, Activity, BookOpen } from "lucide-vue-next";
import { useRosterStore } from "~/stores/rosterStore";
import { useAssessments } from "~/composables/useAssessments";
import type { EVACheckForm } from "~/types/assessment";
import VitalInputField from "~/components/assessment/VitalInputField.vue";
import ReadinessScoreCard from "~/components/assessment/ReadinessScoreCard.vue";
import MeasurementGuideModal from "~/components/assessment/MeasurementGuideModal.vue";
import JointProtocolPanel from "~/components/assessment/protocols/JointProtocolPanel.vue";
import RespiratoryProtocolPanel from "~/components/assessment/protocols/RespiratoryProtocolPanel.vue";

const route = useRoute();
const rosterStore = useRosterStore();
const { submitEVA, latestResult, isSubmitting, errorDetail } = useAssessments();

const selectedMemberId = ref((route.query.crew_member_id as string) || "");
const selectedMissionId = ref((route.query.mission_id as string) || "");

// Guidance modal state
const isGuidanceModalOpen = ref(false);
const selectedGuidanceVital = ref("joint_ultrasound_rom");

const openGuidance = (vitalType: string) => {
  selectedGuidanceVital.value = vitalType;
  isGuidanceModalOpen.value = true;
};

const form = reactive<EVACheckForm>({
  crew_member_id: "",
  mission_id: "",
  systolic_bp: 120,
  diastolic_bp: 80,
  heart_rate: 65,
  sleep_last_24h: 8,
  sleep_last_48h: 15.5,
  recent_radiation_msv: 0.12,
  joint_musculoskeletal_pain: false,
  ear_fullness_sinus_block: false,
  joint_vitals: {
    joint_location: "Right Shoulder",
    range_of_motion_percent: 100.0,
    circumference_delta_cm: 0.0,
    pocus_effusion_detected: false
  },
  respiratory_vitals: {
    spo2_percentage: 98.0,
    respiratory_rate_bpm: 14,
    perfusion_index: 2.5
  }
});

const isJointProtocolActive = computed(() => {
  return form.joint_musculoskeletal_pain || route.query.protocol === "joint";
});

const isRespiratoryProtocolActive = computed(() => {
  return route.query.protocol === "respiratory";
});

onMounted(async () => {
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

const currentMember = computed(() => {
  return rosterStore.members.find((m) => m.id === form.crew_member_id);
});

const handleSubmit = async () => {
  if (!form.crew_member_id || !form.mission_id) {
    alert("Please select astronaut and mission.");
    return;
  }

  const payload: EVACheckForm = {
    crew_member_id: form.crew_member_id,
    mission_id: form.mission_id,
    systolic_bp: form.systolic_bp,
    diastolic_bp: form.diastolic_bp,
    heart_rate: form.heart_rate,
    sleep_last_24h: form.sleep_last_24h,
    sleep_last_48h: form.sleep_last_48h,
    recent_radiation_msv: form.recent_radiation_msv,
    joint_musculoskeletal_pain: form.joint_musculoskeletal_pain,
    ear_fullness_sinus_block: form.ear_fullness_sinus_block
  };

  if (isJointProtocolActive.value && form.joint_vitals) {
    payload.joint_vitals = { ...form.joint_vitals };
  }
  if (isRespiratoryProtocolActive.value && form.respiratory_vitals) {
    payload.respiratory_vitals = { ...form.respiratory_vitals };
  }

  await submitEVA(payload);
};
</script>

<template>
  <div class="max-w-4xl mx-auto space-y-6">
    <!-- Header -->
    <div class="pb-4 border-b border-space-border">
      <div class="flex items-center gap-3">
        <div class="p-2.5 rounded-xl bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
          <ShieldCheck class="w-6 h-6" />
        </div>
        <div>
          <h1 class="text-2xl font-bold tracking-tight text-white">
            Extravehicular Activity (EVA) Readiness Clearance
          </h1>
          <p class="text-xs font-mono text-gray-400 mt-1">
            Pre-spacewalk physiological verification, hyperbaric risk screening, and radiation dosimeter audit
          </p>
        </div>
      </div>
    </div>

    <!-- Latest Result Banner if submitted -->
    <ReadinessScoreCard
      v-if="latestResult && latestResult.assessment_type === 'EVA'"
      :result="latestResult"
    />

    <!-- Main Assessment Form -->
    <div class="bg-space-surface border border-space-border rounded-2xl p-6 shadow-xl space-y-6">
      <form class="space-y-6" @submit.prevent="handleSubmit">
        <div v-if="errorDetail" class="p-4 rounded-xl bg-red-950/40 border border-red-500/40 text-sm text-red-300">
          {{ errorDetail }}
        </div>

        <!-- Astronaut & Mission Selectors -->
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 p-4 rounded-xl bg-space-bg/60 border border-space-border/60">
          <div>
            <label class="block text-xs font-mono text-gray-300 mb-1">Astronaut Slated for EVA *</label>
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
            <label class="block text-xs font-mono text-gray-300 mb-1">Target Mission Campaign *</label>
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

        <!-- Pre-Breathe Vitals -->
        <div class="space-y-3">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold">
              1. Pre-Breathe & Cardiovascular Vitals
            </h3>
            <div class="flex items-center gap-2">
              <span class="text-[11px] font-mono text-gray-400 hidden sm:inline">
                Click any <strong class="text-cyan-300">[How to Measure]</strong> or open:
              </span>
              <button
                type="button"
                class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-cyan-950/80 hover:bg-cyan-900 text-cyan-300 border border-cyan-500/50 text-xs font-mono transition-colors shadow-sm cursor-pointer"
                title="Open Joint Ultrasound Guide"
                @click="openGuidance('joint_ultrasound_rom')"
              >
                <BookOpen class="w-3.5 h-3.5 text-cyan-400" />
                <span>Ultrasound ROM Guide</span>
              </button>
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <VitalInputField
              v-model="form.heart_rate"
              label="Pre-EVA Heart Rate"
              unit="bpm"
              guidance-type="heart_rate"
              :baseline="currentMember?.baselines?.resting_heart_rate"
              :min="40"
              :max="160"
              @open-guidance="openGuidance"
            />
            <VitalInputField
              v-model="form.systolic_bp"
              label="Pre-Breathe Systolic BP"
              unit="mmHg"
              guidance-type="blood_pressure"
              :baseline="currentMember?.baselines?.blood_pressure_systolic"
              :min="80"
              :max="180"
              @open-guidance="openGuidance"
            />
            <VitalInputField
              v-model="form.diastolic_bp"
              label="Pre-Breathe Diastolic BP"
              unit="mmHg"
              guidance-type="blood_pressure"
              :baseline="currentMember?.baselines?.blood_pressure_diastolic"
              :min="50"
              :max="120"
              @open-guidance="openGuidance"
            />
          </div>
        </div>

        <!-- Cumulative Sleep & Radiation -->
        <div class="space-y-3 pt-4 border-t border-space-border">
          <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold">
            2. Sleep Fatigue & Environmental Dosimetry
          </h3>
          <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <VitalInputField
              v-model="form.sleep_last_24h"
              label="Sleep (Last 24 Hours)"
              unit="hrs"
              :min="0"
              :max="24"
              :step="0.5"
              helper-text="Min 6.5h required for clearance"
            />
            <VitalInputField
              v-model="form.sleep_last_48h"
              label="Sleep (Last 48 Hours)"
              unit="hrs"
              :min="0"
              :max="48"
              :step="0.5"
              helper-text="Cumulative circadian rest"
            />
            <VitalInputField
              v-model="form.recent_radiation_msv"
              label="Dosimeter Reading"
              unit="mSv"
              :min="0"
              :max="50"
              :step="0.01"
              helper-text="Suit dosimeter accumulation"
            />
          </div>
        </div>

        <!-- Hyperbaric & Barotrauma Screening -->
        <div class="space-y-3 pt-4 border-t border-space-border">
          <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold">
            3. Barotrauma & Musculoskeletal Contraindications
          </h3>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <!-- Sinus / Ear Equalization -->
            <div
              class="p-4 rounded-xl border transition-all cursor-pointer"
              :class="
                form.ear_fullness_sinus_block
                  ? 'bg-red-950/20 border-red-500/50 text-red-200'
                  : 'bg-space-bg border-space-border text-gray-300'
              "
              @click="form.ear_fullness_sinus_block = !form.ear_fullness_sinus_block"
            >
              <div class="flex items-start justify-between">
                <div>
                  <h4 class="font-semibold text-sm">Ear Fullness or Sinus Block</h4>
                  <p class="text-xs text-gray-400 mt-0.5">
                    Difficulty equalizing middle ear pressure during cabin depressurization
                  </p>
                </div>
                <input
                  v-model="form.ear_fullness_sinus_block"
                  type="checkbox"
                  class="mt-1 h-4 w-4 rounded border-gray-700 bg-space-surface text-cyan-600 focus:ring-0"
                />
              </div>
              <div v-if="form.ear_fullness_sinus_block" class="mt-2 text-xs text-amber-300 flex items-center gap-1.5 font-mono">
                <AlertTriangle class="w-3.5 h-3.5" /> High barotrauma risk under suit decompression (4.3 psi)
              </div>
            </div>

            <!-- Joint Pain -->
            <div
              class="p-4 rounded-xl border transition-all cursor-pointer"
              :class="
                form.joint_musculoskeletal_pain
                  ? 'bg-amber-950/20 border-amber-500/50 text-amber-200'
                  : 'bg-space-bg border-space-border text-gray-300'
              "
              @click="form.joint_musculoskeletal_pain = !form.joint_musculoskeletal_pain"
            >
              <div class="flex items-start justify-between">
                <div>
                  <h4 class="font-semibold text-sm">Joint or Musculoskeletal Discomfort</h4>
                  <p class="text-xs text-gray-400 mt-0.5">
                    Shoulder, wrist, or knee pain that could limit EMU suit mobility
                  </p>
                </div>
                <input
                  v-model="form.joint_musculoskeletal_pain"
                  type="checkbox"
                  class="mt-1 h-4 w-4 rounded border-gray-700 bg-space-surface text-cyan-600 focus:ring-0"
                />
              </div>
              <div v-if="form.joint_musculoskeletal_pain" class="mt-2 text-xs text-amber-300 flex items-center gap-1.5 font-mono">
                <AlertTriangle class="w-3.5 h-3.5" /> Mobility caution: uncollapses Joint Ultrasound & ROM protocol
              </div>
            </div>
          </div>
        </div>

        <!-- Section 4: Secondary Protocol Expansions in EVA view -->
        <div v-if="isJointProtocolActive || isRespiratoryProtocolActive" class="space-y-4 pt-4 border-t border-space-border">
          <div class="flex items-center gap-2">
            <Activity class="w-4 h-4 text-emerald-400" />
            <h3 class="text-xs font-mono uppercase tracking-wider text-emerald-400 font-semibold">
              4. EVA Targeted Clinical Protocols
            </h3>
          </div>

          <!-- Joint Protocol Panel -->
          <JointProtocolPanel
            v-if="isJointProtocolActive"
            v-model="form.joint_vitals"
            @open-guidance="openGuidance"
          />

          <!-- Respiratory Protocol Panel -->
          <RespiratoryProtocolPanel
            v-if="isRespiratoryProtocolActive"
            v-model="form.respiratory_vitals"
            @open-guidance="openGuidance"
          />
        </div>

        <!-- Submit Button -->
        <div class="pt-4 border-t border-space-border flex items-center justify-end gap-4">
          <button
            type="submit"
            class="inline-flex items-center gap-2 px-6 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-semibold text-sm shadow-xl shadow-emerald-600/20 transition-all disabled:opacity-50"
            :disabled="isSubmitting"
          >
            <span>{{ isSubmitting ? "Evaluating EVA Suit Clearance..." : "Evaluate EVA Clearance" }}</span>
            <ArrowRight class="w-4 h-4" />
          </button>
        </div>
      </form>
    </div>

    <!-- Procedural Guidance Modal -->
    <MeasurementGuideModal
      :is-open="isGuidanceModalOpen"
      :vital-type="selectedGuidanceVital"
      @close="isGuidanceModalOpen = false"
      @complete="isGuidanceModalOpen = false"
    />
  </div>
</template>
