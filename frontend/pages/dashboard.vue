<script setup lang="ts">
import {
  LayoutDashboard,
  HeartPulse,
  ShieldCheck,
  Brain,
  RefreshCw,
  AlertTriangle,
  Radio,
  Wind
} from "lucide-vue-next";
import { useRosterStore } from "~/stores/rosterStore";
import { useDashboardStore } from "~/stores/dashboardStore";
import { useScenarioStore } from "~/stores/scenarioStore";
import MissionSelector from "~/components/dashboard/MissionSelector.vue";
import DashboardMetricSummary from "~/components/dashboard/DashboardMetricSummary.vue";
import CrewRosterGrid from "~/components/dashboard/CrewRosterGrid.vue";
import VitalTrendChart from "~/components/dashboard/VitalTrendChart.vue";

const rosterStore = useRosterStore();
const dashboardStore = useDashboardStore();
const scenarioStore = useScenarioStore();

onMounted(async () => {
  await rosterStore.fetchMissions();
  if (rosterStore.activeMission) {
    await dashboardStore.loadDashboardData(rosterStore.activeMission.id);
  }
});

const refreshData = async () => {
  if (rosterStore.activeMission) {
    await dashboardStore.loadDashboardData(rosterStore.activeMission.id);
  }
};
</script>

<template>
  <div class="space-y-6">
    <!-- Top Header: Mission selector & Quick Actions -->
    <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-4 pb-4 border-b border-space-border">
      <div class="space-y-1">
        <h1 class="text-2xl font-bold tracking-tight text-white flex items-center gap-2.5">
          <LayoutDashboard class="w-6 h-6 text-cyan-400" />
          General Health & Biometrics Dashboard
        </h1>
        <p class="text-xs font-mono text-gray-400">
          Real-time astronaut physiological status, EVA clearance telemetry, and risk monitoring
        </p>
      </div>

      <div class="flex flex-wrap items-center gap-3">
        <!-- Target Mission Dropdown -->
        <MissionSelector v-if="rosterStore.missions.length > 0" />

        <!-- Refresh button -->
        <button
          type="button"
          class="p-2 text-gray-400 hover:text-white rounded-xl bg-space-surface border border-space-border hover:bg-space-surfaceLight transition-colors"
          title="Refresh Telemetry"
          @click="refreshData"
        >
          <RefreshCw class="w-4 h-4" :class="{ 'animate-spin': dashboardStore.isLoading }" />
        </button>

        <!-- Quick Action Shortcuts -->
        <NuxtLink
          to="/assessments/daily"
          class="inline-flex items-center gap-1.5 px-3 py-2 text-xs font-semibold rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white shadow-md shadow-cyan-600/20 transition-all"
        >
          <HeartPulse class="w-3.5 h-3.5" />
          <span>Daily Check</span>
        </NuxtLink>

        <NuxtLink
          to="/assessments/eva"
          class="inline-flex items-center gap-1.5 px-3 py-2 text-xs font-semibold rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white shadow-md shadow-emerald-600/20 transition-all"
        >
          <ShieldCheck class="w-3.5 h-3.5" />
          <span>EVA Audit</span>
        </NuxtLink>

        <NuxtLink
          to="/assessments/fatigue"
          class="inline-flex items-center gap-1.5 px-3 py-2 text-xs font-semibold rounded-xl bg-purple-600 hover:bg-purple-500 text-white shadow-md shadow-purple-600/20 transition-all"
        >
          <Brain class="w-3.5 h-3.5" />
          <span>Fatigue Check</span>
        </NuxtLink>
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

    <!-- Longitudinal Telemetry Trend Charts -->
    <VitalTrendChart :data="dashboardStore.trendHistory" />

    <!-- Monitored Astronauts Telemetry Cards Grouped by Crew -->
    <div class="space-y-4">
      <div class="flex items-center justify-between">
        <div>
          <h2 class="text-lg font-bold text-white flex items-center gap-2">
            <Radio class="w-5 h-5 text-cyan-400" />
            Astronaut Health Telemetry Cards
          </h2>
          <p class="text-xs text-gray-400 font-mono">
            Roster status cards for active crews on {{ rosterStore.activeMission?.name || 'Current Mission' }}
          </p>
        </div>
      </div>

      <CrewRosterGrid
        v-if="dashboardStore.telemetrySummaries.length > 0"
        :summaries="dashboardStore.telemetrySummaries"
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
  </div>
</template>
