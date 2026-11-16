<script setup lang="ts">
import { Brain, ArrowRight, Moon, Zap, AlertCircle, AlertTriangle, RotateCcw, X, Mic, MicOff } from "lucide-vue-next";
import { useRosterStore } from "~/stores/rosterStore";
import { useAssessments } from "~/composables/useAssessments";
import { useVoiceAssistant } from "~/composables/useVoiceAssistant";
import type { FatigueCheckForm } from "~/types/assessment";
import VitalInputField from "~/components/assessment/VitalInputField.vue";
import ReactionTimeTester from "~/components/assessment/ReactionTimeTester.vue";
import ReadinessScoreCard from "~/components/assessment/ReadinessScoreCard.vue";

const route = useRoute();
const rosterStore = useRosterStore();
const { submitFatigue, latestResult, isSubmitting, errorDetail } = useAssessments();
const { isListening, toggleDictation, activeCrewMemberId, activeMissionId } = useVoiceAssistant();

const selectedMemberId = ref((route.query.crew_member_id as string) || "");
const selectedMissionId = ref((route.query.mission_id as string) || "");

const form = reactive<FatigueCheckForm>({
  crew_member_id: "",
  mission_id: "",
  sleep_hours_logged: 7.0,
  sleep_quality_rating: 8,
  subjective_fatigue: 4,
  reaction_time_ms: 245
});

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

const handleFatigueBatchRecorded = (event: Event) => {
  const customEvent = event as CustomEvent;
  const data = customEvent.detail;
  if (!data) return;

  if (data.sleep_hours_logged !== undefined && data.sleep_hours_logged !== null) {
    form.sleep_hours_logged = Number(data.sleep_hours_logged);
    triggerHighlight("sleep_hours_logged");
  }
  if (data.sleep_quality_rating !== undefined && data.sleep_quality_rating !== null) {
    form.sleep_quality_rating = Number(data.sleep_quality_rating);
    triggerHighlight("sleep_quality_rating");
  }
  if (data.subjective_fatigue !== undefined && data.subjective_fatigue !== null) {
    form.subjective_fatigue = Number(data.subjective_fatigue);
    triggerHighlight("subjective_fatigue");
  }
  if (data.reaction_time_ms !== undefined && data.reaction_time_ms !== null) {
    form.reaction_time_ms = Number(data.reaction_time_ms);
    triggerHighlight("reaction_time_ms");
  }
};

const handleVoiceSubmitFatigue = () => {
  if (!isSubmitting.value) {
    handleSubmit();
  }
};

onMounted(async () => {
  if (typeof window !== "undefined") {
    window.addEventListener("fatigue-vitals-batch-recorded", handleFatigueBatchRecorded);
    window.addEventListener("submit-fatigue-requested", handleVoiceSubmitFatigue);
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
    window.removeEventListener("fatigue-vitals-batch-recorded", handleFatigueBatchRecorded);
    window.removeEventListener("submit-fatigue-requested", handleVoiceSubmitFatigue);
  }
});

const currentMember = computed(() => {
  return rosterStore.members.find((m) => m.id === form.crew_member_id);
});

const sleepDebt = computed(() => {
  const target = currentMember.value?.baselines?.target_sleep_hours || 8;
  const diff = target - form.sleep_hours_logged;
  return diff > 0 ? diff.toFixed(1) : "0.0";
});

const handleRetestReaction = () => {
  errorDetail.value = null;
  triggerHighlight("reaction_time_ms");
  if (typeof document !== "undefined") {
    const el = document.getElementById("reaction-test-section");
    if (el) el.scrollIntoView({ behavior: "smooth" });
  }
};

const handleResetReactionToNominal = () => {
  form.reaction_time_ms = 250;
  errorDetail.value = null;
  triggerHighlight("reaction_time_ms");
};

const handleSubmit = async () => {
  if (!form.crew_member_id || !form.mission_id) {
    alert("Please select astronaut and mission.");
    return;
  }

  // Pre-submission client-side validation for reaction latency
  if (form.reaction_time_ms !== null && form.reaction_time_ms !== undefined) {
    if (form.reaction_time_ms > 2000) {
      errorDetail.value = `Cognitive Reaction Latency Out of Bounds (${form.reaction_time_ms} ms): Value exceeds the 2,000 ms operational ceiling. In NASA PVT protocols, reaction times over 2,000 ms represent a trial timeout or distraction rather than a valid reaction latency. Please re-run the reaction test before submitting.`;
      triggerHighlight("reaction_time_ms");
      handleRetestReaction();
      return;
    }
    if (form.reaction_time_ms < 100) {
      errorDetail.value = `Reaction Latency Too Low (${form.reaction_time_ms} ms): Value is below physiological limit (<100 ms, false start). Please re-run the reaction test.`;
      triggerHighlight("reaction_time_ms");
      handleRetestReaction();
      return;
    }
  }

  await submitFatigue({ ...form });
};
</script>

<template>
  <div class="max-w-4xl mx-auto space-y-6">
    <!-- Header -->
    <div class="pb-4 border-b border-space-border">
      <div class="flex items-center gap-3">
        <div class="p-2.5 rounded-xl bg-purple-500/10 text-purple-400 border border-purple-500/20">
          <Brain class="w-6 h-6" />
        </div>
        <div>
          <h1 class="text-2xl font-bold tracking-tight text-white">
            Fatigue Readiness & Cognitive Performance
          </h1>
          <p class="text-xs font-mono text-gray-400 mt-1">
            Circadian rest tracking, psychomotor reaction latency testing, and cumulative sleep debt analysis
          </p>
        </div>
      </div>
    </div>

    <!-- Latest Result Banner if submitted -->
    <ReadinessScoreCard
      v-if="latestResult && latestResult.assessment_type === 'FATIGUE'"
      :result="latestResult"
    />

    <!-- Main Assessment Form -->
    <div class="bg-space-surface border border-space-border rounded-2xl p-6 shadow-xl space-y-6">
      <form class="space-y-6" @submit.prevent="handleSubmit">
        <!-- Human-Readable Aerospace Error / Notice Banner -->
        <div
          v-if="errorDetail"
          class="p-4 rounded-xl bg-red-950/60 border border-red-500/50 shadow-lg shadow-red-950/40 space-y-3"
          role="alert"
        >
          <div class="flex items-start justify-between gap-3">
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

          <!-- Contextual Quick Action if reaction latency is out of bounds -->
          <div
            v-if="form.reaction_time_ms && form.reaction_time_ms > 2000"
            class="flex flex-wrap items-center gap-2 pt-2 border-t border-red-500/20"
          >
            <button
              type="button"
              class="px-3 py-1.5 rounded-lg bg-red-600 hover:bg-red-500 text-white text-xs font-semibold flex items-center gap-1.5 transition-colors shadow"
              @click="handleRetestReaction"
            >
              <RotateCcw class="w-3.5 h-3.5" />
              Retake Reaction Test
            </button>
            <button
              type="button"
              class="px-3 py-1.5 rounded-lg bg-space-bg hover:bg-space-surface border border-space-border text-gray-300 hover:text-white text-xs font-mono transition-colors"
              @click="handleResetReactionToNominal"
            >
              Reset to Baseline (250 ms)
            </button>
          </div>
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

        <!-- Sleep Log & Debt -->
        <div class="space-y-4">
          <div class="flex items-center justify-between">
            <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold flex items-center gap-1.5">
              <Moon class="w-4 h-4" />
              1. Sleep Duration & Quality
            </h3>
            <div class="flex items-center gap-3">
              <button
                type="button"
                class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg border text-xs font-mono transition-all shadow-sm cursor-pointer"
                :class="
                  isListening
                    ? 'bg-red-950/80 border-red-500/80 text-red-200 animate-pulse'
                    : 'bg-purple-950/80 hover:bg-purple-900 border-purple-500/50 text-purple-300'
                "
                title="Toggle in-page voice fatigue dictation"
                @click="toggleDictation"
              >
                <Mic v-if="!isListening" class="w-3.5 h-3.5 text-purple-400" />
                <MicOff v-else class="w-3.5 h-3.5 text-red-400" />
                <span>{{ isListening ? "Listening... (Speak Now)" : "🎙 Voice Dictation" }}</span>
              </button>

              <div class="text-xs font-mono text-amber-400 bg-amber-950/30 px-2.5 py-1 rounded border border-amber-500/20">
                Est. Sleep Debt: <span class="font-bold">{{ sleepDebt }} hrs</span>
              </div>
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div
              class="rounded-xl p-1 transition-all duration-300"
              :class="{
                'ring-2 ring-purple-400 bg-purple-950/20 shadow-lg shadow-purple-500/10': highlightedFields['sleep_hours_logged']
              }"
            >
              <VitalInputField
                v-model="form.sleep_hours_logged"
                label="Sleep Hours Logged"
                unit="hrs"
                :baseline="currentMember?.baselines?.target_sleep_hours"
                :min="0"
                :max="24"
                :step="0.5"
              />
            </div>

            <!-- Sleep Quality Slider -->
            <div
              class="space-y-1.5 rounded-xl p-2 transition-all duration-300"
              :class="{
                'ring-2 ring-purple-400 bg-purple-950/20 shadow-lg shadow-purple-500/10': highlightedFields['sleep_quality_rating']
              }"
            >
              <div class="flex items-center justify-between text-xs font-mono">
                <label class="text-gray-300 font-medium">Perceived Sleep Quality (1 - 10)</label>
                <span class="text-cyan-400 font-bold">{{ form.sleep_quality_rating }} / 10</span>
              </div>
              <input
                v-model.number="form.sleep_quality_rating"
                type="range"
                min="1"
                max="10"
                class="w-full h-2 bg-space-bg rounded-lg appearance-none cursor-pointer accent-cyan-500"
              />
              <div class="flex justify-between text-[10px] font-mono text-gray-500">
                <span>Fragmented / Restless</span>
                <span>Deep / Restorative</span>
              </div>
            </div>
          </div>

          <!-- Subjective Fatigue Rating -->
          <div
            class="p-4 rounded-xl bg-space-bg/60 border border-space-border/60 space-y-2 transition-all duration-300"
            :class="{
              'ring-2 ring-purple-400 bg-purple-950/20 shadow-lg shadow-purple-500/10': highlightedFields['subjective_fatigue']
            }"
          >
            <div class="flex items-center justify-between text-xs font-mono">
              <label class="text-gray-200 font-semibold">Subjective Fatigue & Workload Strain (1 - 10)</label>
              <span class="text-purple-400 font-bold text-sm">{{ form.subjective_fatigue }} / 10</span>
            </div>
            <input
              v-model.number="form.subjective_fatigue"
              type="range"
              min="1"
              max="10"
              class="w-full h-2 bg-space-surface rounded-lg appearance-none cursor-pointer accent-purple-500"
            />
            <div class="flex justify-between text-[10px] font-mono text-gray-400">
              <span>Fully Alert (1)</span>
              <span>Moderate Strain (5)</span>
              <span>Exhausted / Drowsy (10)</span>
            </div>
          </div>
        </div>

        <!-- Interactive Reaction Latency Test -->
        <div id="reaction-test-section" class="pt-4 border-t border-space-border space-y-3">
          <div class="flex items-center justify-between">
            <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold flex items-center gap-1.5">
              <Zap class="w-4 h-4" />
              2. Psychomotor Vigilance & Latency Assessment
            </h3>
            <span
              v-if="form.reaction_time_ms && form.reaction_time_ms > 2000"
              class="px-2 py-0.5 rounded text-[11px] font-mono bg-red-950/80 border border-red-500/70 text-red-300 flex items-center gap-1"
            >
              <AlertCircle class="w-3 h-3" />
              Invalid Latency: {{ form.reaction_time_ms }} ms (> 2,000 ms)
            </span>
          </div>
          <div
            class="rounded-xl p-1 transition-all duration-300"
            :class="{
              'ring-2 ring-purple-400 bg-purple-950/20 shadow-lg shadow-purple-500/10': highlightedFields['reaction_time_ms']
            }"
          >
            <ReactionTimeTester v-model="form.reaction_time_ms" />
          </div>
        </div>

        <!-- Submit Button -->
        <div class="pt-4 border-t border-space-border flex items-center justify-end gap-4">
          <button
            type="submit"
            class="inline-flex items-center gap-2 px-6 py-2.5 rounded-xl bg-purple-600 hover:bg-purple-500 text-white font-semibold text-sm shadow-xl shadow-purple-600/20 transition-all disabled:opacity-50"
            :disabled="isSubmitting"
          >
            <span>{{ isSubmitting ? "Calculating Fatigue Score..." : "Calculate Fatigue Index" }}</span>
            <ArrowRight class="w-4 h-4" />
          </button>
        </div>
      </form>
    </div>
  </div>
</template>
