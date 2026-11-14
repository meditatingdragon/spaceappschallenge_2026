<script setup lang="ts">
import { Orbit, Activity, Clock } from "lucide-vue-next";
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

// MET clock (Mission Elapsed Time)
const metSeconds = ref(482590);
let timer: any = null;

onMounted(() => {
  timer = setInterval(() => {
    metSeconds.value += 1;
  }, 1000);
});

onUnmounted(() => {
  if (timer) clearInterval(timer);
});

const formattedMET = computed(() => {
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
          <span class="font-bold text-sm tracking-wider uppercase bg-gradient-to-r from-white via-cyan-100 to-cyan-300 bg-clip-text text-transparent">
            Aegis Crew Health
          </span>
          <span class="hidden sm:inline-block ml-2 text-[10px] font-mono uppercase px-1.5 py-0.5 rounded bg-space-surfaceLight text-cyan-400 border border-cyan-500/30">
            NASA Space Apps
          </span>
        </div>
      </NuxtLink>

      <!-- Mission Switcher dropdown -->
      <div v-if="rosterStore.missions.length > 0" class="hidden md:flex items-center gap-2 pl-4 border-l border-space-border">
        <label for="header-mission-select" class="text-xs font-mono text-gray-400">Mission:</label>
        <select
          id="header-mission-select"
          class="bg-space-surfaceLight border border-space-border text-xs text-gray-200 rounded px-2.5 py-1 font-mono focus:border-cyan-500 focus:outline-none"
          :value="rosterStore.activeMission?.id"
          @change="onMissionChange"
        >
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
      <div class="flex items-center gap-1.5 px-2.5 py-1 rounded bg-space-surfaceLight/80 border border-space-border text-xs font-mono text-cyan-300 shadow-inner">
        <Clock class="w-3.5 h-3.5 text-cyan-400" />
        <span>{{ formattedMET }}</span>
      </div>

      <!-- Notification Bell -->
      <NotificationBell @toggle-drawer="emit('toggle-drawer')" />
    </div>
  </header>
</template>
