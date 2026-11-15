<script setup lang="ts">
import {
  X,
  Activity,
  Radio,
  Clock,
  Sparkles,
  AlertTriangle,
  CheckCircle2,
  Moon,
  Zap,
  Wind
} from "lucide-vue-next";
import { useTelemetryStore } from "~/stores/telemetryStore";
import type { CrewMember } from "~/types/roster";
import type {
  SimulateTelemetryRequest,
  SimulationResultResponse
} from "~/types/telemetryStream";

const props = defineProps<{
  isOpen: boolean;
  crewMembers: CrewMember[];
  missionId: string;
}>();

const emit = defineEmits<{
  (e: "close"): void;
  (e: "simulated", result: SimulationResultResponse): void;
}>();

const telemetryStore = useTelemetryStore();

// Form State
const selectedCrewMemberId = ref<string>("");
const durationHours = ref<number>(24);
const selectedProfile = ref<
  "NOMINAL_CIRCADIAN" | "ACUTE_SLEEP_DEBT" | "PRE_EVA_RESTLESS" | "CO2_INDUCED_AROUSAL"
>("NOMINAL_CIRCADIAN");

const resultSummary = ref<SimulationResultResponse | null>(null);
const localError = ref<string | null>(null);

// Initialize default crew member when opened
watch(
  () => props.isOpen,
  (open) => {
    if (open) {
      resultSummary.value = null;
      localError.value = null;
      if (!selectedCrewMemberId.value && props.crewMembers.length > 0) {
        selectedCrewMemberId.value = props.crewMembers[0].id;
      }
    }
  },
  { immediate: true }
);

watch(
  () => props.crewMembers,
  (members) => {
    if (members.length > 0 && !selectedCrewMemberId.value) {
      selectedCrewMemberId.value = members[0].id;
    }
  },
  { immediate: true }
);

interface ScenarioProfileOption {
  id: "NOMINAL_CIRCADIAN" | "ACUTE_SLEEP_DEBT" | "PRE_EVA_RESTLESS" | "CO2_INDUCED_AROUSAL";
  title: string;
  badge: string;
  badgeColor: string;
  description: string;
  effects: string;
  icon: any;
}

const scenarioProfiles: ScenarioProfileOption[] = [
  {
    id: "NOMINAL_CIRCADIAN",
    title: "Nominal Circadian Rest",
    badge: "NOMINAL",
    badgeColor: "bg-emerald-500/10 text-emerald-400 border-emerald-500/30",
    description: "Healthy 8h consolidated sleep cycle with high HRV, stable skin temperature, and low fragmentation.",
    effects: "Fatigue Score > 85 • EVA Clearance: READY",
    icon: Moon
  },
  {
    id: "ACUTE_SLEEP_DEBT",
    title: "Acute Sleep Debt & Fatigue",
    badge: "CRITICAL",
    badgeColor: "bg-red-500/10 text-red-400 border-red-500/30",
    description: "Severely truncated sleep window (< 4.5h), autonomic strain, and acute circadian misalignment.",
    effects: "Fatigue Score < 50 • EVA Clearance: NOT_READY Locked",
    icon: AlertTriangle
  },
  {
    id: "PRE_EVA_RESTLESS",
    title: "Pre-EVA Restless Night",
    badge: "CAUTION",
    badgeColor: "bg-amber-500/10 text-amber-400 border-amber-500/30",
    description: "Frequent micro-arousals (> 10 events) with elevated motor activity counts during NREM cycles.",
    effects: "Efficiency < 75% • EVA Clearance: CAUTION Flagged",
    icon: Zap
  },
  {
    id: "CO2_INDUCED_AROUSAL",
    title: "CO2-Induced Sleep Arousals",
    badge: "ECLSS HAZARD",
    badgeColor: "bg-orange-500/10 text-orange-400 border-orange-500/30",
    description: "Elevated habitat ppCO2 causing persistent nocturnal tachycardia, tachypnea drift, and frequent awakenings.",
    effects: "Elevated Resting HR • Multi-astronaut headache cluster",
    icon: Wind
  }
];

const handleSubmit = async () => {
  if (!selectedCrewMemberId.value) {
    localError.value = "Please select an astronaut.";
    return;
  }

  localError.value = null;
  resultSummary.value = null;

  try {
    const payload: SimulateTelemetryRequest = {
      crew_member_id: selectedCrewMemberId.value,
      mission_id: props.missionId,
      duration_hours: Number(durationHours.value),
      scenario_profile: selectedProfile.value
    };

    const res = await telemetryStore.simulateStream(payload);
    resultSummary.value = res;
    emit("simulated", res);
  } catch (err: any) {
    localError.value = err.message || "Failed to inject simulated telemetry stream";
  }
};
</script>

<template>
  <div
    v-if="isOpen"
    class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm"
    @click.self="emit('close')"
  >
    <div
      class="bg-space-surface border border-space-border rounded-2xl w-full max-w-2xl max-h-[90vh] overflow-y-auto shadow-2xl space-y-6 p-6"
    >
      <!-- Modal Header -->
      <div class="flex items-center justify-between pb-4 border-b border-space-border">
        <div class="flex items-center gap-3">
          <div class="p-2.5 rounded-xl bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
            <Radio class="w-5 h-5 animate-pulse" />
          </div>
          <div>
            <h2 class="text-lg font-bold text-white flex items-center gap-2">
              NASA ARCHeR Telemetry Stream Simulator
              <span class="text-xs font-mono px-2 py-0.5 rounded bg-cyan-950 text-cyan-300 border border-cyan-500/30">
                EPIC-006
              </span>
            </h2>
            <p class="text-xs font-mono text-gray-400">
              Inject synthetic continuous tri-axial actigraphy & sleep epoch data
            </p>
          </div>
        </div>

        <button
          type="button"
          class="p-2 text-gray-400 hover:text-white rounded-xl hover:bg-space-surfaceLight transition-colors"
          @click="emit('close')"
        >
          <X class="w-5 h-5" />
        </button>
      </div>

      <!-- Success Injection Result Card -->
      <div
        v-if="resultSummary"
        data-testid="simulation-success-summary"
        class="p-4 rounded-xl bg-emerald-950/40 border border-emerald-500/50 space-y-2"
      >
        <div class="flex items-center gap-2 text-emerald-400 font-bold text-sm">
          <CheckCircle2 class="w-4 h-4" />
          <span>Telemetry Injection Successful</span>
        </div>
        <div class="grid grid-cols-3 gap-2 text-xs font-mono pt-1 text-gray-200">
          <div>Packets Ingested: <span class="font-bold text-white">{{ resultSummary.packets_generated }}</span></div>
          <div>Epochs Computed: <span class="font-bold text-white">{{ resultSummary.sleep_epochs_generated }}</span></div>
          <div>Alerts Evaluated: <span class="font-bold text-amber-300">{{ resultSummary.alerts_triggered }}</span></div>
        </div>
      </div>

      <!-- Error Card -->
      <div
        v-if="localError"
        class="p-3 rounded-xl bg-red-950/40 border border-red-500/50 text-xs font-mono text-red-300 flex items-center gap-2"
      >
        <AlertTriangle class="w-4 h-4 shrink-0" />
        <span>{{ localError }}</span>
      </div>

      <!-- Form Controls -->
      <form class="space-y-5" @submit.prevent="handleSubmit">
        <!-- Target Astronaut -->
        <div class="space-y-1.5">
          <label class="block text-xs font-mono text-gray-300 uppercase tracking-wider">
            Target Crew Member
          </label>
          <select
            v-model="selectedCrewMemberId"
            data-testid="simulator-astronaut-select"
            class="w-full bg-space-bg border border-space-border rounded-xl px-3.5 py-2.5 text-sm text-white font-mono focus:border-cyan-500 focus:outline-none"
          >
            <option value="" disabled>Select an enrolled astronaut</option>
            <option
              v-for="member in crewMembers"
              :key="member.id"
              :value="member.id"
            >
              {{ member.name }} ({{ member.callsign }}) • {{ member.role.replace('_', ' ') }}
            </option>
          </select>
        </div>

        <!-- Duration Slider -->
        <div class="space-y-2">
          <div class="flex items-center justify-between text-xs font-mono">
            <span class="text-gray-300 uppercase tracking-wider">Simulation Window Duration</span>
            <span class="text-cyan-400 font-bold">{{ durationHours }} Hours ({{ (durationHours / 24).toFixed(1) }} Days)</span>
          </div>
          <input
            v-model.number="durationHours"
            data-testid="duration-slider"
            type="range"
            min="6"
            max="72"
            step="6"
            class="w-full h-2 bg-space-bg rounded-lg appearance-none cursor-pointer accent-cyan-500"
          />
          <div class="flex justify-between text-[10px] font-mono text-gray-500">
            <span>6h (Shift)</span>
            <span>24h (1 Sol)</span>
            <span>48h (2 Sols)</span>
            <span>72h (3 Sols)</span>
          </div>
        </div>

        <!-- Scenario Profiles Radio Grid -->
        <div class="space-y-2">
          <label class="block text-xs font-mono text-gray-300 uppercase tracking-wider">
            Physiological Scenario Profile
          </label>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <label
              v-for="profile in scenarioProfiles"
              :key="profile.id"
              :data-testid="`profile-${profile.id}`"
              class="relative flex flex-col p-3.5 rounded-xl border cursor-pointer transition-all space-y-2"
              :class="
                selectedProfile === profile.id
                  ? 'border-cyan-400 bg-space-surfaceLight/90 ring-1 ring-cyan-400/50'
                  : 'border-space-border bg-space-bg/60 hover:border-space-border/80'
              "
            >
              <div class="flex items-start justify-between gap-2">
                <div class="flex items-center gap-2">
                  <component :is="profile.icon" class="w-4 h-4 text-cyan-400 shrink-0" />
                  <span class="text-xs font-bold text-white">{{ profile.title }}</span>
                </div>
                <input
                  v-model="selectedProfile"
                  type="radio"
                  :value="profile.id"
                  class="accent-cyan-500"
                />
              </div>

              <p class="text-[11px] text-gray-300 leading-snug">
                {{ profile.description }}
              </p>

              <div class="pt-1 border-t border-space-border/50 flex items-center justify-between text-[10px] font-mono">
                <span class="text-gray-400">{{ profile.effects }}</span>
                <span :class="profile.badgeColor" class="px-1.5 py-0.5 rounded border uppercase font-semibold">
                  {{ profile.badge }}
                </span>
              </div>
            </label>
          </div>
        </div>

        <!-- Submit Buttons -->
        <div class="flex items-center justify-end gap-3 pt-4 border-t border-space-border">
          <button
            type="button"
            class="px-4 py-2 text-xs font-mono text-gray-400 hover:text-white rounded-xl hover:bg-space-surfaceLight transition-colors"
            @click="emit('close')"
          >
            Cancel
          </button>

          <button
            type="submit"
            data-testid="simulate-submit-btn"
            :disabled="telemetryStore.isSimulating"
            class="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white font-semibold text-xs transition-all shadow-lg shadow-cyan-600/30 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <Activity v-if="!telemetryStore.isSimulating" class="w-4 h-4" />
            <div
              v-else
              class="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin"
            />
            <span>
              {{ telemetryStore.isSimulating ? "Synthesizing Stream..." : "Inject Telemetry Stream" }}
            </span>
          </button>
        </div>
      </form>
    </div>
  </div>
</template>
