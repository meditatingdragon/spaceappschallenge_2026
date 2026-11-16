<script setup lang="ts">
import { Orbit, Activity, Clock, Rocket, ChevronDown } from "lucide-vue-next";
import { useRosterStore } from "~/stores/rosterStore";
import { useDashboardStore } from "~/stores/dashboardStore";
import TelemetryBadge from "./TelemetryBadge.vue";
import NotificationBell from "~/components/notifications/NotificationBell.vue";
import ScenarioTriggerButton from "~/components/simulation/ScenarioTriggerButton.vue";

const emit = defineEmits<{
  (e: "toggle-drawer"): void;
}>();

const rosterStore = useRosterStore();
const dashboardStore = useDashboardStore();

// Mission-anchored MET clock (Mission Elapsed Time)
const metSeconds = ref(0);
let timer: any = null;

const syncMissionMET = () => {
  const mission = rosterStore.activeMission;
  if (!mission) {
    metSeconds.value = 0;
    return;
  }

  // 1. If explicit simulated MET is provided (e.g. simulation scenario at Day 5)
  if (mission.simulated_met_seconds !== undefined && mission.simulated_met_seconds !== null) {
    metSeconds.value = mission.simulated_met_seconds;
  }
  // 2. If computed MET is provided by backend
  else if (mission.computed_met_seconds !== undefined && mission.computed_met_seconds !== null) {
    metSeconds.value = mission.computed_met_seconds;
  }
  // 3. If active mission has a real launch_time
  else if (mission.status === "ACTIVE" && mission.launch_time) {
    const elapsed = (Date.now() - new Date(mission.launch_time).getTime()) / 1000;
    metSeconds.value = Math.max(0, Math.floor(elapsed));
  }
  // 4. If completed, freeze at full mission duration
  else if (mission.status === "COMPLETED") {
    metSeconds.value = (mission.duration_days || 1) * 86400;
  }
  // 5. Default baseline for active simulation missions
  else if (mission.status === "ACTIVE") {
    metSeconds.value = 482590; // Default Day 5 baseline
  }
  // 6. If planned
  else {
    metSeconds.value = 0;
  }
};

// Re-anchor clock whenever the active mission changes
watch(
  () => rosterStore.activeMission?.id,
  () => {
    syncMissionMET();
  },
  { immediate: true }
);

// Also sync if activeMission object properties update
watch(
  () => [
    rosterStore.activeMission?.status,
    rosterStore.activeMission?.simulated_met_seconds,
    rosterStore.activeMission?.launch_time
  ],
  () => {
    syncMissionMET();
  }
);

onMounted(() => {
  syncMissionMET();
  timer = setInterval(() => {
    const status = rosterStore.activeMission?.status;
    if (status === "ACTIVE" || (rosterStore.activeMission?.simulated_met_seconds !== undefined && rosterStore.activeMission?.simulated_met_seconds !== null)) {
      metSeconds.value += 1;
    }
  }, 1000);
});

onUnmounted(() => {
  if (timer) clearInterval(timer);
});

const formattedMET = computed(() => {
  const mission = rosterStore.activeMission;
  if (!mission || mission.status === "PLANNED") {
    return "MET T-00:00:00";
  }

  const total = metSeconds.value;
  const days = Math.floor(total / 86400);
  const hours = Math.floor((total % 86400) / 3600);
  const minutes = Math.floor((total % 3600) / 60);
  const seconds = total % 60;
  return `MET ${String(days).padStart(2, "0")}d ${String(hours).padStart(2, "0")}:${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`;
});

const missionHealthStatus = computed(() => {
  if (dashboardStore.activeAlerts.some((a) => a.severity === "CRITICAL")) {
    return "CRITICAL";
  }
  if (dashboardStore.activeAlerts.some((a) => a.severity === "ELEVATED" || a.severity === "ADVISORY")) {
    return "ADVISORY";
  }
  return "NOMINAL";
});

const onMissionChange = async (event: Event) => {
  const target = event.target as HTMLSelectElement;
  const missionId = target.value;
  if (missionId) {
    const found = rosterStore.missions.find((m) => m.id === missionId);
    if (found) {
      rosterStore.activeMission = found;
      await dashboardStore.loadDashboardData(missionId);
    }
  }
};
</script>

<template>
  <header class="h-16 bg-space-surface/90 backdrop-blur border-b border-space-border px-4 lg:px-6 flex items-center justify-between sticky top-0 z-40">
    <!-- Left: Title & Active Mission -->
    <div class="flex items-center gap-4">
      <NuxtLink to="/dashboard" class="flex items-center gap-2.5 group">
        <div class="w-8 h-8 rounded-lg bg-gradient-to-tr from-cyan-600 to-blue-500 flex items-center justify-center shadow-lg shadow-cyan-500/20 group-hover:scale-105 transition-transform">
          <Orbit class="w-5 h-5 text-white" />
        </div>
        <div>
          <div class="flex items-center gap-2">
            <span class="font-bold text-sm tracking-wider uppercase bg-gradient-to-r from-white via-cyan-100 to-cyan-300 bg-clip-text text-transparent">
              A.S.T.R.A.
            </span>
            <span class="hidden sm:inline-block text-[10px] font-mono uppercase px-1.5 py-0.5 rounded bg-space-surfaceLight text-cyan-400 border border-cyan-500/30">
              NASA Space Apps
            </span>
          </div>
          <p class="hidden md:block text-[10px] font-mono text-gray-400 tracking-tight leading-none mt-0.5">
            Autonomous Spaceflight Telehealth & Readiness Assistant
          </p>
        </div>
      </NuxtLink>

      <!-- Mission Switcher dropdown (Command Context) -->
      <div v-if="rosterStore.missions.length > 0" class="hidden md:flex items-center gap-2 pl-4 border-l border-space-border">
        <div class="flex items-center gap-2 bg-space-surfaceLight/90 border border-space-border hover:border-cyan-500/50 rounded-xl px-2.5 py-1 transition-colors">
          <div class="p-1 rounded-md bg-cyan-500/10 text-cyan-400">
            <Rocket class="w-3.5 h-3.5" />
          </div>
          <div class="flex items-center gap-1.5">
            <label for="header-mission-select" class="text-[10px] font-mono uppercase tracking-wider text-gray-400">Mission:</label>
            <select
              id="header-mission-select"
              class="bg-transparent text-xs font-semibold text-gray-100 font-mono focus:outline-none cursor-pointer pr-1"
              :value="rosterStore.activeMission?.id"
              @change="onMissionChange"
            >
              <option
                v-for="m in rosterStore.missions"
                :key="m.id"
                :value="m.id"
                class="bg-space-surface text-gray-100"
              >
                {{ m.name }} ({{ m.phase }})
              </option>
            </select>
          </div>
        </div>
      </div>
    </div>

    <!-- Right: Telemetry status, MET clock, Notification Bell -->
    <div class="flex items-center gap-3 sm:gap-4">
      <!-- Simulation Lab Trigger Button -->
      <ScenarioTriggerButton />

      <!-- Mission Telemetry Badge -->
      <div class="hidden sm:flex items-center gap-2">
        <span class="text-xs font-mono text-gray-400">Telemetry:</span>
        <TelemetryBadge :status="missionHealthStatus" />
      </div>

      <!-- MET Clock -->
      <div
        class="flex items-center gap-1.5 px-2.5 py-1 rounded bg-space-surfaceLight/80 border border-space-border text-xs font-mono shadow-inner"
        :class="rosterStore.activeMission?.status === 'COMPLETED' ? 'text-gray-400' : 'text-cyan-300'"
        :title="`Mission Elapsed Time (${rosterStore.activeMission?.name || 'No Active Mission'})`"
      >
        <Clock class="w-3.5 h-3.5" :class="rosterStore.activeMission?.status === 'COMPLETED' ? 'text-gray-400' : 'text-cyan-400'" />
        <span>{{ formattedMET }}</span>
      </div>

      <!-- Notification Bell -->
      <NotificationBell @toggle-drawer="emit('toggle-drawer')" />
    </div>
  </header>
</template>
