<script setup lang="ts">
import {
  Mic,
  MicOff,
  Send,
  X,
  Sparkles,
  Volume2,
  VolumeX,
  Keyboard,
  Compass,
  Activity,
  RotateCcw,
  ChevronRight,
  LogOut
} from "lucide-vue-next";
import { useVoiceAssistant } from "~/composables/useVoiceAssistant";
import { useRosterStore } from "~/stores/rosterStore";
import { useDashboardStore } from "~/stores/dashboardStore";
import AudioWaveformVisualizer from "./AudioWaveformVisualizer.vue";
import ProactivePromptToast from "./ProactivePromptToast.vue";
import type { ProactivePrompt } from "~/types/assistant";

const voiceAssistant = useVoiceAssistant();
const {
  isListening,
  isSpeaking,
  transcript,
  dialogueHistory,
  isSupported,
  isCoachingActive,
  coachingVitalType,
  coachingCurrentStep,
  coachingTotalSteps,
  coachingStepTitle,
  coachingTimedSeconds,
  nextCoachingStep,
  repeatCoachingStep,
  exitCoaching,
  startListening,
  stopListening,
  speakText,
  stopSpeaking,
  sendQuery
} = voiceAssistant;

const rosterStore = useRosterStore();
const dashboardStore = useDashboardStore();

const isOpen = voiceAssistant.isWidgetOpen;
const inputQuery = ref("");
const transcriptContainer = ref<HTMLDivElement | null>(null);

// Active astronaut label for assistant dialogue context
const activeAstronautLabel = computed(() => {
  const currentSummary = dashboardStore.telemetrySummaries.find(
    (s) => s.crew_member_id === voiceAssistant.activeCrewMemberId.value
  ) || dashboardStore.telemetrySummaries[0];

  if (currentSummary) {
    return `${currentSummary.role} ${currentSummary.callsign}`;
  }
  const member = rosterStore.members.find(
    (m) => m.id === voiceAssistant.activeCrewMemberId.value
  ) || rosterStore.members[0];
  if (member) {
    return `${member.role} ${member.callsign}`;
  }
  return "Crew Member";
});

// Proactive prompt state dynamically loaded
const activeProactivePrompt = ref<ProactivePrompt | null>(null);

onMounted(async () => {
  await voiceAssistant.fetchPrompts();
  if (voiceAssistant.proactivePrompts.value.length > 0) {
    activeProactivePrompt.value = voiceAssistant.proactivePrompts.value[0];
  }
});

const quickChips = [
  "Am I cleared for tomorrow's EVA?",
  "Log my daily vitals",
  "Check my fatigue readiness index",
  "Guide me through IOP tonometry"
];

const toggleListening = () => {
  if (isListening.value) {
    stopListening();
  } else {
    startListening();
  }
};

const handleSend = async () => {
  if (!inputQuery.value.trim()) return;
  const q = inputQuery.value;
  inputQuery.value = "";
  await sendQuery(q);
  scrollToBottom();
};

const handleChipClick = async (chip: string) => {
  await sendQuery(chip);
  scrollToBottom();
};

const scrollToBottom = () => {
  nextTick(() => {
    if (transcriptContainer.value) {
      transcriptContainer.value.scrollTop = transcriptContainer.value.scrollHeight;
    }
  });
};

watch(dialogueHistory, () => {
  scrollToBottom();
}, { deep: true });

// Keyboard shortcut: Ctrl+Space or Cmd+K
onMounted(() => {
  const handleKeydown = (e: KeyboardEvent) => {
    if ((e.metaKey && e.key === "k") || (e.ctrlKey && e.code === "Space")) {
      e.preventDefault();
      isOpen.value = !isOpen.value;
    }
  };
  window.addEventListener("keydown", handleKeydown);
  onUnmounted(() => {
    window.removeEventListener("keydown", handleKeydown);
  });
});
</script>

<template>
  <div>
    <!-- Proactive Prompt Toast -->
    <ProactivePromptToast
      :prompt="activeProactivePrompt"
      @dismiss="activeProactivePrompt = null"
    />

    <!-- Floating Orb Trigger (Bottom Right) -->
    <div class="fixed bottom-12 right-6 z-40">
      <button
        type="button"
        class="relative flex items-center justify-center w-14 h-14 rounded-full bg-gradient-to-tr from-cyan-600 via-blue-600 to-indigo-600 text-white shadow-xl shadow-cyan-500/30 hover:scale-105 active:scale-95 transition-all focus:outline-none group"
        :aria-label="isOpen ? 'Close A.S.T.R.A. Assistant' : 'Open A.S.T.R.A. Voice Assistant'"
        @click="isOpen = !isOpen"
      >
        <!-- Pulsing Ring -->
        <span
          class="absolute -inset-1 rounded-full bg-gradient-to-tr from-cyan-500 to-blue-500 opacity-40 blur group-hover:opacity-75 transition duration-500 animate-pulse"
        />
        <Sparkles v-if="!isOpen" class="w-6 h-6 relative z-10 transition-transform group-hover:rotate-12" />
        <X v-else class="w-6 h-6 relative z-10" />
      </button>
    </div>

    <!-- Assistant Modal / Sliding Panel -->
    <div
      v-if="isOpen"
      class="fixed bottom-28 right-6 z-40 w-full max-w-md bg-space-surface border border-cyan-500/40 rounded-2xl shadow-2xl shadow-cyan-950/80 backdrop-blur-xl flex flex-col max-h-[640px] transition-all overflow-hidden"
    >
      <!-- Assistant Header -->
      <div class="p-4 bg-gradient-to-r from-space-surfaceLight to-space-surface border-b border-space-border flex items-center justify-between">
        <div class="flex items-center gap-2.5">
          <div class="w-7 h-7 rounded-lg bg-cyan-500/20 text-cyan-400 border border-cyan-500/30 flex items-center justify-center">
            <Sparkles class="w-4 h-4" />
          </div>
          <div>
            <h3 class="text-sm font-semibold text-white tracking-wide">
              A.S.T.R.A.
            </h3>
            <p class="text-[11px] font-mono text-cyan-400 truncate max-w-[220px]" title="Autonomous Spaceflight Telehealth & Readiness Assistant">
              {{ activeAstronautLabel }} • Clinical Support
            </p>
          </div>
        </div>

        <div class="flex items-center gap-2">
          <!-- TTS Mute/Stop button -->
          <button
            v-if="isSpeaking"
            class="p-1 text-emerald-400 hover:text-emerald-300 rounded bg-emerald-950/30 border border-emerald-500/30 text-xs flex items-center gap-1"
            title="Stop Speaking"
            @click="stopSpeaking"
          >
            <VolumeX class="w-3.5 h-3.5" />
            <span class="text-[10px] font-mono">Mute</span>
          </button>

          <button
            class="p-1 text-gray-400 hover:text-white rounded-md transition-colors"
            @click="isOpen = false"
          >
            <X class="w-4 h-4" />
          </button>
        </div>
      </div>

      <!-- Clinical Vital Coaching Banner (FE-016) -->
      <div
        v-if="isCoachingActive"
        class="px-4 py-2 bg-emerald-950/40 border-b border-emerald-500/40 space-y-1"
      >
        <div class="flex items-center justify-between">
          <div class="flex items-center gap-2">
            <span class="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse" />
            <span class="text-xs font-mono font-bold text-emerald-300 uppercase tracking-wide">
              Clinical Coaching Mode
            </span>
          </div>
          <span class="text-[10px] font-mono font-bold text-emerald-300 bg-emerald-900/60 px-2 py-0.5 rounded border border-emerald-500/30">
            Step {{ coachingCurrentStep }} of {{ coachingTotalSteps }}
          </span>
        </div>
        <div class="flex items-center justify-between text-[11px] font-mono text-gray-300">
          <span class="truncate max-w-[220px] text-cyan-300 font-medium">
            {{ coachingStepTitle || "Listening for measurements..." }}
          </span>
          <span class="text-[10px] text-gray-400 italic">Say "Next" or readings</span>
        </div>
      </div>

      <!-- Waveform Visualizer -->
      <div class="py-2 bg-space-bg/60 border-b border-space-border/50">
        <AudioWaveformVisualizer
          :is-active="isListening || isSpeaking"
          :mode="isListening ? 'listening' : isSpeaking ? 'speaking' : 'idle'"
        />
        <div class="text-center text-[11px] font-mono text-gray-400">
          <span v-if="isListening" class="text-cyan-400 animate-pulse font-semibold">
            Listening to spoken query...
          </span>
          <span v-else-if="isSpeaking" class="text-emerald-400 font-semibold">
            Synthesizing clinical response...
          </span>
          <span v-else-if="isCoachingActive" class="text-emerald-300 font-semibold">
            Hands-free coaching active • Speak your readings aloud
          </span>
          <span v-else>
            Tap microphone or type query below (Ctrl+Space)
          </span>
        </div>
      </div>

      <!-- Dialogue Transcript History -->
      <div
        ref="transcriptContainer"
        class="flex-1 p-4 overflow-y-auto space-y-3 min-h-[220px] max-h-[300px]"
      >
        <div v-if="dialogueHistory.length === 0" class="text-center py-6 text-gray-500 space-y-2">
          <Compass class="w-8 h-8 text-cyan-500/40 mx-auto" />
          <p class="text-xs">
            Ask about EVA clearance, review fatigue metrics, or log vital statistics hands-free.
          </p>
        </div>

        <div
          v-for="turn in dialogueHistory"
          :key="turn.id"
          class="flex flex-col gap-1"
          :class="turn.role === 'USER' ? 'items-end' : 'items-start'"
        >
          <span class="text-[10px] font-mono text-gray-500 uppercase px-1">
            {{ turn.role === 'USER' ? 'Astronaut' : 'A.S.T.R.A.' }}
          </span>
          <div
            class="max-w-[85%] rounded-2xl px-3.5 py-2 text-xs leading-relaxed shadow-sm"
            :class="
              turn.role === 'USER'
                ? 'bg-cyan-600 text-white rounded-tr-none'
                : 'bg-space-surfaceLight border border-space-border text-gray-200 rounded-tl-none'
            "
          >
            {{ turn.text }}
          </div>
        </div>

        <!-- Live interim transcript -->
        <div v-if="isListening && transcript" class="flex flex-col items-end gap-1">
          <span class="text-[10px] font-mono text-cyan-400">Transcribing...</span>
          <div class="max-w-[85%] rounded-2xl px-3.5 py-2 text-xs bg-cyan-900/50 text-cyan-200 border border-cyan-500/30 rounded-tr-none italic">
            {{ transcript }}
          </div>
        </div>
      </div>

      <!-- Coaching Quick Action Strip if Coaching Active -->
      <div
        v-if="isCoachingActive"
        class="px-3 py-2 bg-emerald-950/30 border-t border-emerald-500/30 flex items-center justify-between gap-2"
      >
        <div class="flex items-center gap-1.5">
          <button
            type="button"
            class="px-2.5 py-1 text-[11px] font-mono rounded-lg bg-emerald-900/40 hover:bg-emerald-800/40 text-emerald-200 border border-emerald-500/40 flex items-center gap-1 transition-colors"
            @click="nextCoachingStep"
          >
            <span>Next Step</span>
            <ChevronRight class="w-3.5 h-3.5" />
          </button>

          <button
            type="button"
            class="px-2.5 py-1 text-[11px] font-mono rounded-lg bg-space-surface hover:bg-space-surfaceLight text-gray-300 border border-space-border flex items-center gap-1 transition-colors"
            @click="repeatCoachingStep"
          >
            <RotateCcw class="w-3 h-3" />
            <span>Repeat</span>
          </button>
        </div>

        <button
          type="button"
          class="px-2 py-1 text-[11px] font-mono text-gray-400 hover:text-red-300 flex items-center gap-1 transition-colors"
          title="Exit Coaching Mode"
          @click="exitCoaching"
        >
          <LogOut class="w-3 h-3" />
          <span>Exit</span>
        </button>
      </div>

      <!-- Generic Quick Action Chips (When not in coaching mode) -->
      <div
        v-else
        class="px-3 py-2 bg-space-surface/80 border-t border-space-border flex gap-1.5 overflow-x-auto text-nowrap scrollbar-none"
      >
        <button
          v-for="(chip, idx) in quickChips"
          :key="idx"
          type="button"
          class="px-2.5 py-1 text-[11px] rounded-full bg-space-surfaceLight hover:bg-cyan-500/20 text-gray-300 hover:text-cyan-300 border border-space-border hover:border-cyan-500/40 transition-colors"
          @click="handleChipClick(chip)"
        >
          {{ chip }}
        </button>
      </div>

      <!-- Input Footer (Voice + Keyboard fallback) -->
      <div class="p-3 bg-space-surface border-t border-space-border flex items-center gap-2">
        <!-- Voice Toggle Button -->
        <button
          type="button"
          class="p-2 rounded-xl transition-all flex items-center justify-center shrink-0"
          :class="
            !isSupported
              ? 'bg-gray-800 text-gray-500 cursor-not-allowed'
              : isListening
              ? 'bg-red-500 text-white animate-pulse shadow-lg shadow-red-500/40'
              : 'bg-space-surfaceLight hover:bg-space-border text-cyan-400 border border-cyan-500/30'
          "
          :disabled="!isSupported"
          :title="isSupported ? (isListening ? 'Stop Listening' : 'Start Voice Input') : 'Web Speech API not supported in this browser'"
          @click="toggleListening"
        >
          <Mic v-if="isSupported && !isListening" class="w-4 h-4" />
          <MicOff v-else-if="isSupported && isListening" class="w-4 h-4" />
          <Keyboard v-else class="w-4 h-4" />
        </button>

        <!-- Text Input Fallback -->
        <input
          v-model="inputQuery"
          type="text"
          placeholder="Speak or type a medical query..."
          class="flex-1 bg-space-bg border border-space-border rounded-xl px-3 py-2 text-xs text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
          @keydown.enter.prevent="handleSend"
        />

        <!-- Send Button -->
        <button
          type="button"
          class="p-2 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white disabled:opacity-40 disabled:cursor-not-allowed transition-colors shrink-0"
          :disabled="!inputQuery.trim()"
          @click="handleSend"
        >
          <Send class="w-4 h-4" />
        </button>
      </div>
    </div>
  </div>
</template>
