<script setup lang="ts">
import { HeartPulse, CheckCircle, ArrowRight } from "lucide-vue-next";
import { useRosterStore } from "~/stores/rosterStore";
import { useAssessments } from "~/composables/useAssessments";
import type { DailyHealthForm } from "~/types/assessment";
import VitalInputField from "~/components/assessment/VitalInputField.vue";
import SymptomCheckGrid from "~/components/assessment/SymptomCheckGrid.vue";
import ReadinessScoreCard from "~/components/assessment/ReadinessScoreCard.vue";

const route = useRoute();
const rosterStore = useRosterStore();
const { submitDaily, latestResult, isSubmitting, errorDetail } = useAssessments();

const selectedMemberId = ref((route.query.crew_member_id as string) || "");
const selectedMissionId = ref((route.query.mission_id as string) || "");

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
  symptoms: []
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

  await submitDaily({ ...form });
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
            24-hour physiological telemetry, circadian logs, and spaceflight symptom screening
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
        <div v-if="errorDetail" class="p-4 rounded-xl bg-red-950/40 border border-red-500/40 text-sm text-red-300">
          {{ errorDetail }}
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

        <!-- Vitals Input Grid -->
        <div class="space-y-3">
          <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold">
            1. Physiological Telemetry
          </h3>
          <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <VitalInputField
              v-model="form.heart_rate"
              label="Resting Heart Rate"
              unit="bpm"
              :baseline="currentMember?.baselines?.resting_heart_rate"
              :min="40"
              :max="180"
            />
            <VitalInputField
              v-model="form.systolic_bp"
              label="Blood Pressure (Systolic)"
              unit="mmHg"
              :baseline="currentMember?.baselines?.blood_pressure_systolic"
              :min="70"
              :max="220"
            />
            <VitalInputField
              v-model="form.diastolic_bp"
              label="Blood Pressure (Diastolic)"
              unit="mmHg"
              :baseline="currentMember?.baselines?.blood_pressure_diastolic"
              :min="40"
              :max="140"
            />
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-2">
            <VitalInputField
              v-model="form.body_temperature"
              label="Core Body Temperature"
              unit="°C"
              :min="35"
              :max="42"
              :step="0.1"
              helper-text="Ear / temporal sensor"
            />
            <VitalInputField
              v-model="form.blood_glucose"
              label="Fasting Blood Glucose"
              unit="mg/dL"
              :min="50"
              :max="300"
              helper-text="Capillary glucometer"
            />
          </div>
        </div>

        <!-- Sleep & Mood Section -->
        <div class="space-y-3 pt-4 border-t border-space-border">
          <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold">
            2. Circadian Sleep & Psychological Readiness
          </h3>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <VitalInputField
              v-model="form.sleep_hours"
              label="Sleep Duration (Last 24h)"
              unit="hrs"
              :baseline="currentMember?.baselines?.target_sleep_hours"
              :min="0"
              :max="24"
              :step="0.5"
            />

            <div class="space-y-1.5">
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

        <!-- Symptoms Checklist -->
        <div class="pt-4 border-t border-space-border">
          <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold mb-3">
            3. Microgravity Symptom Review
          </h3>
          <SymptomCheckGrid v-model="form.symptoms" />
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
  </div>
</template>
