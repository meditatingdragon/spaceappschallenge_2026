<script setup lang="ts">
import {
  HeartPulse,
  ArrowRight,
  AlertTriangle,
  Clock,
  ShieldCheck
} from "lucide-vue-next";
import type { ScheduleEventResponse } from "~/types/missionProfile";
import { useDashboardStore } from "~/stores/dashboardStore";

interface Props {
  missionId?: string;
  scheduleEvents?: ScheduleEventResponse[];
}

const props = withDefaults(defineProps<Props>(), {
  missionId: undefined,
  scheduleEvents: () => []
});

const router = useRouter();
const dashboardStore = useDashboardStore();

// Events requiring pre-objective medical screening
const dueEvents = computed(() => {
  return props.scheduleEvents.filter((e) => e.requires_pre_objective_screening);
});

// Any active screening notifications from backend notification engine
const screeningNotifications = computed(() => {
  return dashboardStore.notifications.filter(
    (n) =>
      n.title.toLowerCase().includes("pre-objective screening") ||
      n.body.toLowerCase().includes("health screening required") ||
      n.body.toLowerCase().includes("screening")
  );
});

const activeScreeningEvent = computed(() => {
  return dueEvents.value[0] || null;
});

const isVisible = computed(() => {
  return dueEvents.value.length > 0 || screeningNotifications.value.length > 0;
});

const ctaRoute = computed(() => {
  if (activeScreeningEvent.value?.event_type === "EVA") {
    return "/assessments/eva";
  }
  return "/assessments/daily";
});

const ctaText = computed(() => {
  if (activeScreeningEvent.value?.event_type === "EVA") {
    return "Start EVA Readiness Assessment";
  }
  return "Complete Pre-Screening Assessment";
});

const navigateToAssessment = () => {
  router.push(ctaRoute.value);
};
</script>

<template>
  <div
    v-if="isVisible"
    data-testid="pre-screening-alert-banner"
    class="p-4 rounded-2xl bg-gradient-to-r from-rose-950/70 via-space-surface to-space-surface border border-rose-500/40 shadow-xl flex flex-col md:flex-row md:items-center justify-between gap-4"
  >
    <div class="flex items-start gap-3">
      <div class="p-2.5 rounded-xl bg-rose-500/10 text-rose-400 border border-rose-500/30 shrink-0 mt-0.5">
        <HeartPulse class="w-6 h-6 animate-pulse" />
      </div>

      <div class="space-y-1">
        <div class="flex items-center gap-2">
          <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold uppercase tracking-wider bg-rose-500/20 text-rose-300 border border-rose-500/40">
            Medical Clearance Required
          </span>
          <span
            v-if="activeScreeningEvent"
            class="text-xs font-mono text-cyan-400"
          >
            MET +{{ activeScreeningEvent.scheduled_met_hours }}h
          </span>
        </div>

        <h3 class="text-sm font-semibold text-white">
          <template v-if="activeScreeningEvent">
            {{ activeScreeningEvent.title }}: Pre-Objective Health Screening Due
          </template>
          <template v-else-if="screeningNotifications.length > 0">
            {{ screeningNotifications[0].title }}
          </template>
        </h3>

        <p class="text-xs font-mono text-gray-300">
          <template v-if="activeScreeningEvent">
            Mandatory medical readiness verification required within {{ activeScreeningEvent.pre_screening_lead_time_hours }} hours of scheduled operation.
          </template>
          <template v-else-if="screeningNotifications.length > 0">
            {{ screeningNotifications[0].body }}
          </template>
        </p>
      </div>
    </div>

    <!-- CTA Deep-Link Button -->
    <div class="flex items-center gap-3 shrink-0 self-end md:self-center">
      <button
        type="button"
        data-testid="screening-cta-btn"
        class="inline-flex items-center gap-2 px-4 py-2 text-xs font-mono font-bold rounded-xl bg-rose-600 hover:bg-rose-500 text-white shadow-lg shadow-rose-600/30 transition-all cursor-pointer"
        @click="navigateToAssessment"
      >
        <span>{{ ctaText }}</span>
        <ArrowRight class="w-4 h-4" />
      </button>
    </div>
  </div>
</template>
