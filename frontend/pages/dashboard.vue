<script setup lang="ts">
import {
  LayoutDashboard,
  HeartPulse,
  ShieldCheck,
  Brain,
  RefreshCw,
  AlertTriangle,
  Radio,
  Wind,
  Activity,
  Moon,
  Plus,
  ChevronDown,
  BarChart3,
  Users
} from "lucide-vue-next";
import { useRosterStore } from "~/stores/rosterStore";
import { useDashboardStore } from "~/stores/dashboardStore";
import { useScenarioStore } from "~/stores/scenarioStore";
import { useTelemetryStore } from "~/stores/telemetryStore";
import DashboardMetricSummary from "~/components/dashboard/DashboardMetricSummary.vue";
import CrewRosterGrid from "~/components/dashboard/CrewRosterGrid.vue";
import VitalTrendChart from "~/components/dashboard/VitalTrendChart.vue";
import SleepEpochGauge from "~/components/dashboard/SleepEpochGauge.vue";
import TelemetryStreamSimulatorModal from "~/components/simulation/TelemetryStreamSimulatorModal.vue";
import type { CrewMember } from "~/types/roster";
import type { SimulationResultResponse } from "~/types/telemetryStream";

const rosterStore = useRosterStore();
const dashboardStore = useDashboardStore();
const scenarioStore = useScenarioStore();
const telemetryStore = useTelemetryStore();

const isSimulatorModalOpen = ref(false);
const selectedAstronautId = ref<string | null>(null);
const isAssessmentMenuOpen = ref(false);
const assessmentMenuRef = ref<HTMLElement | null>(null);

const handleDocumentClick = (event: MouseEvent) => {
  if (
    assessmentMenuRef.value &&
    !assessmentMenuRef.value.contains(event.target as Node)
  ) {
    isAssessmentMenuOpen.value = false;
  }
};

onMounted(async () => {
  if (import.meta.client) {
    document.addEventListener("click", handleDocumentClick);
  }
  await Promise.allSettled([
    rosterStore.fetchMissions(),
    rosterStore.fetchMembers()
  ]);

  if (rosterStore.activeMission) {
    await dashboardStore.loadDashboardData(rosterStore.activeMission.id);
  }

  // Default selection to first astronaut in telemetry roster if not already set
  if (!selectedAstronautId.value && dashboardStore.telemetrySummaries.length > 0) {
    selectedAstronautId.value = dashboardStore.telemetrySummaries[0].crew_member_id;
  }
});

onUnmounted(() => {
  if (import.meta.client) {
    document.removeEventListener("click", handleDocumentClick);
  }
});

// Watch mission change to refresh
watch(
  () => rosterStore.activeMission?.id,
  async (newMissionId) => {
    if (newMissionId) {
      await dashboardStore.loadDashboardData(newMissionId);
      if (dashboardStore.telemetrySummaries.length > 0) {
        selectedAstronautId.value = dashboardStore.telemetrySummaries[0].crew_member_id;
      }
    }
  }
);

// Fetch actigraphy and sleep summary when selected astronaut changes
watch(
  selectedAstronautId,
  async (memberId) => {
    if (memberId) {
      await Promise.allSettled([
        telemetryStore.fetchActigraphy(memberId),
        telemetryStore.fetchSleepSummary(memberId)
      ]);
    }
  },
  { immediate: true }
);

const refreshData = async () => {
  if (rosterStore.activeMission) {
    await dashboardStore.loadDashboardData(rosterStore.activeMission.id);
    if (selectedAstronautId.value) {
      await Promise.allSettled([
        telemetryStore.fetchActigraphy(selectedAstronautId.value),
        telemetryStore.fetchSleepSummary(selectedAstronautId.value)
      ]);
    }
  }
};

const onSelectAstronaut = (astronautId: string | null) => {
  selectedAstronautId.value = astronautId;
};

const onTelemetrySimulated = async (result: SimulationResultResponse) => {
  await refreshData();
  if (result.crew_member_id) {
    selectedAstronautId.value = result.crew_member_id;
    await Promise.allSettled([
      telemetryStore.fetchActigraphy(result.crew_member_id),
      telemetryStore.fetchSleepSummary(result.crew_member_id)
    ]);
  }
};

// Available crew members for the simulator modal
const allCrewMembers = computed<CrewMember[]>(() => {
  if (rosterStore.members.length > 0) {
    return rosterStore.members;
  }
  // Construct fallback list from telemetry summaries
  return dashboardStore.telemetrySummaries.map((s) => ({
    id: s.crew_member_id,
    crew_id: null,
    name: s.name,
    callsign: s.callsign,
    role: s.role as any,
    baselines: {
      resting_heart_rate: s.latest_hr || 68,
      blood_pressure_systolic: s.latest_systolic_bp || 120,
      blood_pressure_diastolic: s.latest_diastolic_bp || 80,
      target_sleep_hours: 8.0
    },
    created_at: new Date().toISOString()
  }));
});

// Astronaut options for chart filtering
const astronautOptions = computed(() => {
  return dashboardStore.telemetrySummaries.map((s) => ({
    id: s.crew_member_id,
    name: s.name,
    callsign: s.callsign
  }));
});

// Selected astronaut details for Sleep Epoch Gauge
const selectedAstronautSummary = computed(() => {
  if (!selectedAstronautId.value) return null;
  return dashboardStore.telemetrySummaries.find(
    (s) => s.crew_member_id === selectedAstronautId.value
  );
});

const selectedAstronautSleepSummary = computed(() => {
  if (!selectedAstronautId.value) return null;
  return telemetryStore.sleepSummaryByMember[selectedAstronautId.value] || null;
});

const selectedAstronautTelemetry = computed(() => {
  if (!selectedAstronautId.value) return [];
  return telemetryStore.telemetryByMember[selectedAstronautId.value] || [];
});

const sleepHoursMap = computed<Record<string, number>>(() => {
  const map: Record<string, number> = {};
  for (const [id, summary] of Object.entries(telemetryStore.sleepSummaryByMember)) {
    if (summary?.total_sleep_hours !== undefined) {
      map[id] = summary.total_sleep_hours;
    }
  }
  return map;
});
</script>

<template>
  <div class="space-y-6">
    <!-- Top Header: Title, Live Telemetry Context & Streamlined Actions -->
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-space-border">
      <div class="space-y-1">
        <h1 class="text-2xl font-bold tracking-tight text-white flex items-center gap-2.5">
          <LayoutDashboard class="w-6 h-6 text-cyan-400" />
          General Health & Biometrics Dashboard
        </h1>
        <div class="flex items-center gap-2 text-xs font-mono text-gray-400">
          <span class="inline-flex items-center gap-1.5 text-emerald-400">
            <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
            Live Telemetry Feed
          </span>
          <span>•</span>
          <span>ARCHeR Actigraphy Monitoring</span>
          <span v-if="rosterStore.activeMission" class="hidden sm:inline">•</span>
          <span v-if="rosterStore.activeMission" class="hidden sm:inline text-cyan-300 font-semibold">{{ rosterStore.activeMission.name }}</span>
        </div>
      </div>

      <!-- Action Group: Utility Controls & Primary Assessment Dropdown -->
      <div class="flex items-center gap-2.5 self-start md:self-auto">
        <!-- Refresh button -->
        <button
          type="button"
          class="p-2 text-gray-400 hover:text-white rounded-xl bg-space-surface border border-space-border hover:bg-space-surfaceLight transition-colors"
          title="Refresh Telemetry"
          @click="refreshData"
        >
          <RefreshCw class="w-4 h-4" :class="{ 'animate-spin': dashboardStore.isLoading || telemetryStore.isLoading }" />
        </button>

        <!-- EPIC-006: Wearable Actigraphy Simulator Trigger Button (Subtle Utility Style) -->
        <button
          type="button"
          data-testid="simulate-telemetry-trigger-btn"
          class="inline-flex items-center gap-2 px-3 py-2 text-xs font-medium rounded-xl bg-space-surface hover:bg-space-surfaceLight text-cyan-300 border border-cyan-500/30 hover:border-cyan-500/60 shadow-sm transition-all"
          title="Simulate Continuous Actigraphy Stream"
          @click="isSimulatorModalOpen = true"
        >
          <Radio class="w-3.5 h-3.5 text-cyan-400" />
          <span class="hidden sm:inline">Simulate Actigraphy</span>
          <span class="sm:hidden">Simulate</span>
        </button>

        <!-- Consolidated Assessment Dropdown Menu -->
        <div class="relative" ref="assessmentMenuRef">
          <button
            type="button"
            class="inline-flex items-center gap-2 px-3.5 py-2 text-xs font-semibold rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white shadow-lg shadow-cyan-600/25 transition-all"
            @click="isAssessmentMenuOpen = !isAssessmentMenuOpen"
          >
            <Plus class="w-3.5 h-3.5" />
            <span>Log Assessment</span>
            <ChevronDown class="w-3 h-3 text-cyan-200 transition-transform" :class="{ 'rotate-180': isAssessmentMenuOpen }" />
          </button>

          <!-- Dropdown Popover -->
          <Transition
            enter-active-class="transition duration-100 ease-out"
            enter-from-class="transform scale-95 opacity-0"
            enter-to-class="transform scale-100 opacity-100"
            leave-active-class="transition duration-75 ease-in"
            leave-from-class="transform scale-100 opacity-100"
            leave-to-class="transform scale-95 opacity-0"
          >
            <div
              v-if="isAssessmentMenuOpen"
              class="absolute right-0 mt-2 w-56 rounded-xl bg-space-surface/95 backdrop-blur-md border border-space-border shadow-2xl py-1.5 z-50 divide-y divide-space-border/50"
            >
              <div class="px-3 py-1.5 text-[10px] font-mono uppercase tracking-wider text-gray-400">
                Clinical Assessments
              </div>
              <div class="py-1">
                <NuxtLink
                  to="/assessments/daily"
                  class="flex items-center gap-2.5 px-3 py-2 text-xs text-gray-200 hover:text-white hover:bg-cyan-950/40 transition-colors"
                  @click="isAssessmentMenuOpen = false"
                >
                  <div class="p-1 rounded bg-cyan-500/10 text-cyan-400">
                    <HeartPulse class="w-4 h-4" />
                  </div>
                  <div>
                    <div class="font-medium">Daily Health Check</div>
                    <div class="text-[10px] text-gray-400">Vitals & symptom logs</div>
                  </div>
                </NuxtLink>

                <NuxtLink
                  to="/assessments/eva"
                  class="flex items-center gap-2.5 px-3 py-2 text-xs text-gray-200 hover:text-white hover:bg-emerald-950/40 transition-colors"
                  @click="isAssessmentMenuOpen = false"
                >
                  <div class="p-1 rounded bg-emerald-500/10 text-emerald-400">
                    <ShieldCheck class="w-4 h-4" />
                  </div>
                  <div>
                    <div class="font-medium">EVA Clearance Audit</div>
                    <div class="text-[10px] text-gray-400">Spacewalk readiness</div>
                  </div>
                </NuxtLink>

                <NuxtLink
                  to="/assessments/fatigue"
                  class="flex items-center gap-2.5 px-3 py-2 text-xs text-gray-200 hover:text-white hover:bg-purple-950/40 transition-colors"
                  @click="isAssessmentMenuOpen = false"
                >
                  <div class="p-1 rounded bg-purple-500/10 text-purple-400">
                    <Brain class="w-4 h-4" />
                  </div>
                  <div>
                    <div class="font-medium">Fatigue & Performance</div>
                    <div class="text-[10px] text-gray-400">Cognitive & sleep debt</div>
                  </div>
                </NuxtLink>
              </div>
            </div>
          </Transition>
        </div>
      </div>
    </div>

    <!-- Active Critical Abnormal Indicator Alert Banner -->
    <div
      v-if="dashboardStore.activeAlerts.length > 0"
      class="p-4 rounded-2xl bg-red-950/30 border border-red-500/50 shadow-xl flex items-start justify-between gap-4 animate-pulse"
    >
      <div class="flex items-start gap-3">
        <div class="p-2 rounded-xl bg-red-500/20 text-red-400 border border-red-500/30 shrink-0">
          <AlertTriangle class="w-5 h-5" />
        </div>
        <div class="space-y-1">
          <h3 class="text-sm font-bold text-red-200 uppercase tracking-wide font-mono">
            {{ dashboardStore.activeAlerts[0].severity }} Biometric Alert: {{ dashboardStore.activeAlerts[0].category }}
          </h3>
          <p class="text-xs text-gray-200">
            {{ dashboardStore.activeAlerts[0].message }}
          </p>
          <p v-if="dashboardStore.activeAlerts[0].recommended_action" class="text-xs font-mono text-amber-300">
            Immediate Protocol: {{ dashboardStore.activeAlerts[0].recommended_action }}
          </p>
        </div>
      </div>

      <button
        type="button"
        class="px-3 py-1.5 rounded-lg bg-red-600 hover:bg-red-500 text-white text-xs font-mono font-semibold transition-colors shrink-0"
        @click="dashboardStore.acknowledgeAlert(dashboardStore.activeAlerts[0].id)"
      >
        Acknowledge
      </button>
    </div>

    <!-- ECLSS Hypercapnia Cross-Correlation Visual Banner (SIM-ECLSS-HYPERCAPNIA-003) -->
    <div
      v-if="scenarioStore.activeScenarioId === 'SIM-ECLSS-HYPERCAPNIA-003'"
      class="p-4 rounded-2xl bg-amber-950/40 border border-amber-500/60 shadow-xl flex items-start justify-between gap-4"
    >
      <div class="flex items-start gap-3">
        <div class="p-2 rounded-xl bg-amber-500/20 text-amber-400 border border-amber-500/40 shrink-0">
          <Wind class="w-5 h-5" />
        </div>
        <div class="space-y-1">
          <div class="flex items-center gap-2 flex-wrap">
            <h3 class="text-sm font-bold text-amber-200 uppercase tracking-wide font-mono">
              ECLSS Habitat Alert: Elevated ppCO2 Cross-Correlation
            </h3>
            <span class="text-[11px] font-mono px-2 py-0.5 rounded bg-red-950/80 text-red-300 border border-red-500/50">
              ppCO2: 4.6 mmHg (Threshold: 3.0 mmHg)
            </span>
          </div>
          <p class="text-xs text-gray-200 leading-relaxed">
            Atmospheric telemetry confirms elevated partial pressure of CO2 in Node 2 / Crew Quarters. Correlating multi-astronaut symptoms: Elena Vance & Alex Mercer presenting with concurrent persistent headaches and cognitive fatigue.
          </p>
          <p class="text-xs font-mono text-cyan-300">
            Recommended Action: Inspect CDRA bed cycling, scrub loop delta-P, and administer supplemental O2 therapy.
          </p>
        </div>
      </div>
      <NuxtLink
        to="/missions"
        class="px-3 py-1.5 rounded-lg bg-amber-600 hover:bg-amber-500 text-white text-xs font-mono font-semibold transition-colors shrink-0 whitespace-nowrap"
      >
        View ECLSS Telemetry
      </NuxtLink>
    </div>

    <!-- KPI Metric Summary -->
    <DashboardMetricSummary :summaries="dashboardStore.telemetrySummaries" />

    <!-- Section 1: Monitored Astronauts Telemetry Cards Grouped by Crew (Cohort Overview & Master Triage) -->
    <div class="space-y-4">
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-1 border-b border-space-border/60">
        <div>
          <h2 class="text-lg font-bold text-white flex items-center gap-2">
            <Users class="w-5 h-5 text-cyan-400" />
            Astronaut Health Telemetry Cards
          </h2>
          <p class="text-xs text-gray-400 font-mono">
            Roster status cards for active crews on {{ rosterStore.activeMission?.name || 'Current Mission' }} • Click card to focus diagnostic telemetry below
          </p>
        </div>
        <div class="flex items-center gap-2">
          <span class="text-xs font-mono px-2.5 py-1 rounded-lg bg-space-surface border border-space-border text-gray-300">
            Active Roster: <span class="text-cyan-400 font-bold">{{ dashboardStore.telemetrySummaries.length }}</span> Astronauts
          </span>
        </div>
      </div>

      <CrewRosterGrid
        v-if="dashboardStore.telemetrySummaries.length > 0"
        :summaries="dashboardStore.telemetrySummaries"
        :selected-member-id="selectedAstronautId"
        :sync-status-map="telemetryStore.syncStatusByMember"
        :sleep-hours-map="sleepHoursMap"
        @select="onSelectAstronaut"
      />

      <!-- Fallback empty/sample display if no backend telemetry exists yet -->
      <div
        v-else-if="!dashboardStore.isLoading"
        class="text-center py-12 bg-space-surface/40 border border-dashed border-space-border rounded-2xl p-6"
      >
        <HeartPulse class="w-12 h-12 text-gray-600 mx-auto mb-3" />
        <h4 class="text-base font-semibold text-gray-300">No Telemetry Stream Active</h4>
        <p class="text-xs text-gray-500 max-w-sm mx-auto mt-1 mb-4">
          Enroll astronauts and submit a Daily Health or EVA check to initialize live biometrics.
        </p>
        <NuxtLink
          to="/crew-members"
          class="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white transition-all shadow"
        >
          <span>View Astronaut Profiles</span>
        </NuxtLink>
      </div>
    </div>

    <!-- Section 2: Longitudinal Telemetry & Biometric Diagnostic Inspector (Details-on-Demand) -->
    <div class="space-y-4 pt-4 border-t border-space-border/50">
      <!-- Contextual Diagnostic Inspector Header -->
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-4 rounded-2xl bg-space-surface/90 border border-cyan-500/30 shadow-lg">
        <div class="flex items-center gap-3.5">
          <div class="w-11 h-11 rounded-xl bg-gradient-to-tr from-cyan-600 to-blue-500 flex items-center justify-center font-bold text-white text-base shadow-md shrink-0">
            {{ selectedAstronautSummary?.callsign?.substring(0, 2).toUpperCase() || 'ALL' }}
          </div>
          <div>
            <div class="flex items-center gap-2 flex-wrap">
              <span class="text-[11px] font-mono uppercase tracking-wider text-cyan-400 font-semibold">
                Diagnostic Telemetry Inspector
              </span>
              <span
                v-if="selectedAstronautSummary"
                class="text-xs px-2 py-0.5 rounded-full font-mono font-medium"
                :class="selectedAstronautSummary.alert_status === 'ALERT' ? 'bg-red-500/20 text-red-300 border border-red-500/30' : 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30'"
              >
                {{ selectedAstronautSummary.alert_status }}
              </span>
              <span
                v-if="selectedAstronautSummary"
                class="text-xs px-2 py-0.5 rounded-full font-mono bg-space-bg border border-space-border text-gray-300"
              >
                EVA: {{ selectedAstronautSummary.eva_status.replace('_', ' ') }}
              </span>
            </div>
            <h3 class="text-base font-bold text-white flex items-center gap-2 flex-wrap">
              <span>{{ selectedAstronautSummary ? selectedAstronautSummary.name : 'All Mission Astronauts' }}</span>
              <span v-if="selectedAstronautSummary?.callsign" class="text-xs text-cyan-300 font-mono">
                ({{ selectedAstronautSummary.callsign }})
              </span>
              <span v-if="selectedAstronautSummary?.role" class="text-xs text-gray-400 font-mono font-normal">
                • {{ selectedAstronautSummary.role }}
              </span>
            </h3>
          </div>
        </div>

        <div v-if="selectedAstronautSummary" class="flex items-center gap-3 text-xs font-mono text-gray-300 bg-space-bg/80 px-3.5 py-2 rounded-xl border border-space-border">
          <div>
            <span class="text-gray-500 text-[10px] block uppercase">Resting HR</span>
            <span class="font-bold text-white">{{ selectedAstronautSummary.latest_hr || '--' }} bpm</span>
          </div>
          <div class="w-px h-6 bg-space-border/80"></div>
          <div>
            <span class="text-gray-500 text-[10px] block uppercase">Blood Pressure</span>
            <span class="font-bold text-white">
              {{ selectedAstronautSummary.latest_systolic_bp && selectedAstronautSummary.latest_diastolic_bp ? `${selectedAstronautSummary.latest_systolic_bp}/${selectedAstronautSummary.latest_diastolic_bp}` : '--' }}
            </span>
          </div>
          <div class="w-px h-6 bg-space-border/80"></div>
          <div>
            <span class="text-gray-500 text-[10px] block uppercase">Sleep</span>
            <span class="font-bold text-white">
              {{ selectedAstronautSleepSummary?.total_sleep_hours ? `${selectedAstronautSleepSummary.total_sleep_hours.toFixed(1)} hrs` : (selectedAstronautSummary.latest_sleep_hours ? `${selectedAstronautSummary.latest_sleep_hours.toFixed(1)} hrs` : '--') }}
            </span>
          </div>
          <div class="w-px h-6 bg-space-border/80"></div>
          <div>
            <span class="text-gray-500 text-[10px] block uppercase">Fatigue Readiness</span>
            <span class="font-bold text-emerald-400">{{ selectedAstronautSummary.fatigue_readiness_score }}/100</span>
          </div>
        </div>
      </div>

      <!-- Longitudinal Telemetry Trend Charts with Actigraphy Overlays -->
      <VitalTrendChart
        :data="dashboardStore.trendHistory"
        :actigraphy-packets="selectedAstronautTelemetry"
        :astronauts="astronautOptions"
        :selected-astronaut-id="selectedAstronautId"
        @select-astronaut="onSelectAstronaut"
      />

      <!-- Dedicated Sleep Epoch Visualization for Selected Astronaut -->
      <SleepEpochGauge
        v-if="selectedAstronautSleepSummary"
        :summary="selectedAstronautSleepSummary"
        :callsign="selectedAstronautSummary?.callsign"
        :astronaut-name="selectedAstronautSummary?.name"
        :target-sleep-hours="8.0"
      />
    </div>

    <!-- Telemetry Stream Simulator Modal -->
    <TelemetryStreamSimulatorModal
      :is-open="isSimulatorModalOpen"
      :crew-members="allCrewMembers"
      :mission-id="rosterStore.activeMission?.id || ''"
      @close="isSimulatorModalOpen = false"
      @simulated="onTelemetrySimulated"
    />
  </div>
</template>
