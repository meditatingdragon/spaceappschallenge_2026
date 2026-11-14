<script setup lang="ts">
import { AlertCircle, ArrowRight, X, Volume2 } from "lucide-vue-next";
import type { ProactivePrompt } from "~/types/assistant";
import { useVoiceAssistant } from "~/composables/useVoiceAssistant";

const props = defineProps<{
  prompt: ProactivePrompt | null;
}>();

const emit = defineEmits<{
  (e: "dismiss"): void;
}>();

const router = useRouter();
const { speakText } = useVoiceAssistant();

const handleAction = () => {
  if (props.prompt?.target_route) {
    router.push(props.prompt.target_route);
    emit("dismiss");
  }
};

const handleSpeak = () => {
  if (props.prompt?.message) {
    speakText(props.prompt.message);
  }
};
</script>

<template>
  <div
    v-if="prompt"
    class="fixed bottom-24 right-6 z-50 max-w-sm w-full bg-space-surface border border-cyan-500/50 shadow-2xl shadow-cyan-500/20 rounded-xl p-4 transition-all duration-300 animate-slide-up"
  >
    <div class="flex items-start justify-between gap-3">
      <div class="p-2 rounded-lg bg-cyan-500/10 text-cyan-400 border border-cyan-500/20 shrink-0">
        <AlertCircle class="w-5 h-5" />
      </div>
      <div class="flex-1 space-y-1">
        <div class="flex items-center justify-between">
          <span class="text-xs font-mono font-semibold uppercase tracking-wider text-cyan-400">
            AI Assistant Prompt
          </span>
          <button
            class="text-gray-400 hover:text-white p-0.5 rounded transition-colors"
            @click="emit('dismiss')"
          >
            <X class="w-4 h-4" />
          </button>
        </div>
        <p class="text-sm font-medium text-gray-200">
          {{ prompt.message }}
        </p>
      </div>
    </div>

    <div class="mt-3 pt-3 border-t border-space-border/50 flex items-center justify-between gap-2">
      <button
        type="button"
        class="flex items-center gap-1 text-xs text-gray-400 hover:text-cyan-300 transition-colors"
        @click="handleSpeak"
      >
        <Volume2 class="w-3.5 h-3.5" /> Read Aloud
      </button>

      <button
        type="button"
        class="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-lg bg-cyan-500 hover:bg-cyan-400 text-gray-900 transition-colors shadow"
        @click="handleAction"
      >
        <span>Complete Check</span>
        <ArrowRight class="w-3.5 h-3.5" />
      </button>
    </div>
  </div>
</template>
