<script setup lang="ts">
import { Bell } from "lucide-vue-next";
import { useDashboardStore } from "~/stores/dashboardStore";

const dashboardStore = useDashboardStore();
const emit = defineEmits<{
  (e: "toggle-drawer"): void;
}>();
</script>

<template>
  <button
    type="button"
    class="relative p-2 text-gray-400 hover:text-white rounded-lg hover:bg-space-surfaceLight transition-colors"
    aria-label="Toggle Notifications"
    @click="emit('toggle-drawer')"
  >
    <Bell class="w-5 h-5" />
    <span
      v-if="dashboardStore.unreadCount > 0"
      class="absolute top-1 right-1 flex h-4 w-4 items-center justify-center rounded-full bg-status-critical text-[10px] font-bold text-white shadow-lg shadow-red-500/50 animate-pulse"
    >
      {{ dashboardStore.unreadCount > 9 ? "9+" : dashboardStore.unreadCount }}
    </span>
  </button>
</template>
