<script setup lang="ts">
import TelemetryHeader from "~/components/layout/TelemetryHeader.vue";
import NavigationSidebar from "~/components/layout/NavigationSidebar.vue";
import ApplicationFooter from "~/components/layout/ApplicationFooter.vue";
import NotificationDrawer from "~/components/notifications/NotificationDrawer.vue";
import VoiceAssistantWidget from "~/components/assistant/VoiceAssistantWidget.vue";
import ActiveScenarioBanner from "~/components/simulation/ActiveScenarioBanner.vue";
import ScenarioSelectorModal from "~/components/simulation/ScenarioSelectorModal.vue";
import { useRosterStore } from "~/stores/rosterStore";
import { useDashboardStore } from "~/stores/dashboardStore";

const isDrawerOpen = ref(false);
const rosterStore = useRosterStore();
const dashboardStore = useDashboardStore();

onMounted(async () => {
  await rosterStore.fetchMissions();
  if (rosterStore.activeMission) {
    await dashboardStore.loadDashboardData(rosterStore.activeMission.id);
  }
});
</script>

<template>
  <div class="min-h-screen bg-space-bg text-gray-100 flex flex-col font-sans">
    <!-- Top Telemetry Header -->
    <TelemetryHeader @toggle-drawer="isDrawerOpen = !isDrawerOpen" />

    <!-- Active Simulation Telemetry Warning Banner -->
    <ActiveScenarioBanner />

    <!-- Main Workspace -->
    <div class="flex-1 flex overflow-hidden">
      <!-- Sidebar Navigation -->
      <NavigationSidebar class="hidden md:flex" />

      <!-- Page Content Viewport -->
      <main class="flex-1 overflow-y-auto p-4 md:p-6 lg:p-8">
        <slot />
      </main>
    </div>

    <!-- Bottom Application Footer -->
    <ApplicationFooter />

    <!-- Notification Drawer Slide-over -->
    <NotificationDrawer
      :is-open="isDrawerOpen"
      @close="isDrawerOpen = false"
    />

    <!-- Spaceflight Simulation Lab Modal -->
    <ScenarioSelectorModal />

    <!-- Siri-like Conversational Voice Assistant -->
    <VoiceAssistantWidget />
  </div>
</template>
