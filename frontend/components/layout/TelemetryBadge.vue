<script setup lang="ts">
import type { TelemetryStatus, EVAClearance, SyncStatus } from "~/types/telemetry";

const props = withDefaults(
  defineProps<{
    status: TelemetryStatus | EVAClearance | SyncStatus | string;
    label?: string;
    pulse?: boolean;
    size?: "sm" | "md" | "lg";
  }>(),
  {
    pulse: true,
    size: "md"
  }
);

const badgeClass = computed(() => {
  const s = props.status?.toUpperCase();
  switch (s) {
    case "NOMINAL":
    case "READY":
    case "ONLINE":
      return "bg-emerald-500/10 text-emerald-400 border-emerald-500/30";
    case "ADVISORY":
    case "CAUTION":
    case "SYNCING":
    case "CACHED_SYNC":
      return "bg-amber-500/10 text-amber-400 border-amber-500/30";
    case "ELEVATED":
      return "bg-orange-500/10 text-orange-400 border-orange-500/30";
    case "CRITICAL":
    case "NOT_READY":
    case "CACHED_OFFLINE":
      return "bg-red-500/10 text-red-400 border-red-500/30";
    default:
      return "bg-gray-800 text-gray-300 border-gray-700";
  }
});

const dotClass = computed(() => {
  const s = props.status?.toUpperCase();
  switch (s) {
    case "NOMINAL":
    case "READY":
    case "ONLINE":
      return "bg-emerald-400";
    case "ADVISORY":
    case "CAUTION":
    case "SYNCING":
    case "CACHED_SYNC":
      return "bg-amber-400";
    case "ELEVATED":
      return "bg-orange-400";
    case "CRITICAL":
    case "NOT_READY":
    case "CACHED_OFFLINE":
      return "bg-red-400";
    default:
      return "bg-gray-400";
  }
});

const sizeClass = computed(() => {
  switch (props.size) {
    case "sm":
      return "text-xs px-2 py-0.5";
    case "lg":
      return "text-sm px-3.5 py-1.5 font-semibold";
    default:
      return "text-xs px-2.5 py-1 font-medium";
  }
});
</script>

<template>
  <span
    class="inline-flex items-center gap-1.5 rounded-full border tracking-wide uppercase font-mono shadow-sm"
    :class="[badgeClass, sizeClass]"
  >
    <span
      v-if="pulse"
      class="h-2 w-2 rounded-full animate-pulse"
      :class="dotClass"
    />
    <span>{{ label || status }}</span>
  </span>
</template>
