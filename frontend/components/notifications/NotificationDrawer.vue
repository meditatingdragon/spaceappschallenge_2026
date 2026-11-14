<script setup lang="ts">
import { X, Volume2, CheckCircle2, AlertTriangle, ShieldAlert, Info } from "lucide-vue-next";
import { useDashboardStore } from "~/stores/dashboardStore";
import { useVoiceAssistant } from "~/composables/useVoiceAssistant";

const props = defineProps<{
  isOpen: boolean;
}>();

const emit = defineEmits<{
  (e: "close"): void;
}>();

const dashboardStore = useDashboardStore();
const { speakText } = useVoiceAssistant();

const readAloud = (title: string, body: string) => {
  speakText(`Alert notice: ${title}. ${body}`);
};
</script>

<template>
  <div v-if="isOpen" class="fixed inset-0 z-50 overflow-hidden" role="dialog" aria-modal="true">
    <!-- Backdrop -->
    <div
      class="absolute inset-0 bg-black/60 backdrop-blur-sm transition-opacity"
      @click="emit('close')"
    />

    <div class="pointer-events-none fixed inset-y-0 right-0 flex max-w-full pl-10">
      <div class="pointer-events-auto w-screen max-w-md bg-space-surface border-l border-space-border shadow-2xl flex flex-col">
        <!-- Header -->
        <div class="p-4 border-b border-space-border flex items-center justify-between">
          <div class="flex items-center gap-2">
            <h2 class="text-lg font-semibold text-white tracking-wide">
              Flight Advisory & Alerts
            </h2>
            <span
              v-if="dashboardStore.unreadCount > 0"
              class="px-2 py-0.5 text-xs font-mono font-semibold rounded-full bg-status-critical/20 text-red-400 border border-red-500/30"
            >
              {{ dashboardStore.unreadCount }} new
            </span>
          </div>
          <button
            class="p-1 rounded-md text-gray-400 hover:text-white hover:bg-space-surfaceLight transition-colors"
            @click="emit('close')"
          >
            <X class="w-5 h-5" />
          </button>
        </div>

        <!-- Content Tabs / Body -->
        <div class="flex-1 overflow-y-auto p-4 space-y-4">
          <!-- Active Critical Alerts -->
          <div v-if="dashboardStore.activeAlerts.length > 0" class="space-y-3">
            <h3 class="text-xs uppercase font-mono tracking-wider text-red-400 font-semibold flex items-center gap-1.5">
              <ShieldAlert class="w-4 h-4" />
              Active Abnormal Indicators
            </h3>

            <div
              v-for="alert in dashboardStore.activeAlerts"
              :key="alert.id"
              class="p-3.5 rounded-lg border border-red-500/40 bg-red-950/20 space-y-2.5 transition-all"
            >
              <div class="flex items-start justify-between gap-2">
                <span class="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-mono font-semibold bg-red-500/20 text-red-300 border border-red-500/30">
                  {{ alert.severity }} • {{ alert.category }}
                </span>
                <span class="text-[11px] font-mono text-gray-400">
                  {{ new Date(alert.created_at).toLocaleTimeString() }}
                </span>
              </div>

              <p class="text-sm font-medium text-gray-200">
                {{ alert.message }}
              </p>

              <div v-if="alert.recommended_action" class="text-xs text-amber-300 bg-amber-950/30 p-2 rounded border border-amber-500/20">
                <span class="font-semibold">Protocol:</span> {{ alert.recommended_action }}
              </div>

              <div class="flex items-center justify-between pt-1 text-xs">
                <button
                  type="button"
                  class="flex items-center gap-1 text-cyan-400 hover:text-cyan-300 transition-colors"
                  @click="readAloud(alert.severity, alert.message)"
                >
                  <Volume2 class="w-3.5 h-3.5" /> Speak
                </button>

                <button
                  type="button"
                  class="px-2.5 py-1 rounded bg-space-surfaceLight hover:bg-space-border text-gray-200 border border-space-border text-xs font-mono transition-colors"
                  @click="dashboardStore.acknowledgeAlert(alert.id)"
                >
                  Acknowledge
                </button>
              </div>
            </div>
          </div>

          <!-- General Notifications -->
          <div class="space-y-3">
            <h3 class="text-xs uppercase font-mono tracking-wider text-gray-400 font-semibold flex items-center gap-1.5">
              <Info class="w-4 h-4" />
              Telemetry Notifications
            </h3>

            <div v-if="dashboardStore.notifications.length === 0 && dashboardStore.activeAlerts.length === 0" class="text-center py-10 text-gray-500 text-sm">
              <CheckCircle2 class="w-10 h-10 text-emerald-500/50 mx-auto mb-2" />
              All biometric indicators nominal. No active advisories.
            </div>

            <div
              v-for="notif in dashboardStore.notifications"
              :key="notif.id"
              class="p-3 rounded-lg border transition-all"
              :class="notif.is_read ? 'border-space-border/50 bg-space-surface/50 opacity-70' : 'border-cyan-500/30 bg-cyan-950/10'"
            >
              <div class="flex items-start justify-between gap-2">
                <h4 class="text-sm font-semibold text-gray-200">{{ notif.title }}</h4>
                <button
                  v-if="!notif.is_read"
                  class="text-[11px] font-mono text-cyan-400 hover:underline"
                  @click="dashboardStore.markNotificationRead(notif.id)"
                >
                  Mark read
                </button>
              </div>
              <p class="text-xs text-gray-300 mt-1">{{ notif.body }}</p>
              <div class="flex items-center justify-between mt-2 pt-1 border-t border-space-border/40 text-[10px] font-mono text-gray-400">
                <span>Channel: {{ notif.channel }}</span>
                <span>{{ new Date(notif.created_at).toLocaleTimeString() }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
