<script setup lang="ts">
import {
  X,
  Rocket,
  Compass,
  Clock,
  ListTodo,
  CalendarDays,
  Wind,
  AlertCircle,
  Check,
  ChevronLeft,
  ChevronRight,
  Loader2
} from "lucide-vue-next";
import { useMissionCreationStore } from "~/stores/missionCreation";
import SpaceEnvironmentTab from "./tabs/SpaceEnvironmentTab.vue";
import DurationTab from "./tabs/DurationTab.vue";
import MissionTasksTab from "./tabs/MissionTasksTab.vue";
import MissionScheduleTab from "./tabs/MissionScheduleTab.vue";
import ECLSSConfigurationTab from "./tabs/ECLSSConfigurationTab.vue";

const props = defineProps<{
  isOpen: boolean;
}>();

const emit = defineEmits<{
  (e: "close"): void;
  (e: "created", mission: any): void;
}>();

const router = useRouter();
const store = useMissionCreationStore();
const generalError = ref<string | null>(null);

const tabs = [
  { index: 0, title: "Space Environment", icon: Compass },
  { index: 1, title: "Mission Duration", icon: Clock },
  { index: 2, title: "Mission Tasks", icon: ListTodo },
  { index: 3, title: "Mission Schedule", icon: CalendarDays },
  { index: 4, title: "ECLSS Environment", icon: Wind }
];

const goToTab = (idx: number) => {
  store.validateTab(store.currentTab);
  store.currentTab = idx;
};

const nextTab = () => {
  store.validateTab(store.currentTab);
  if (store.currentTab < tabs.length - 1) {
    store.currentTab++;
  }
};

const prevTab = () => {
  if (store.currentTab > 0) {
    store.currentTab--;
  }
};

const handleSubmit = async () => {
  generalError.value = null;
  try {
    const createdMission = await store.submitMission();
    emit("created", createdMission);
    emit("close");
    store.resetDraft();
    if (createdMission?.id) {
      router.push(`/missions/${createdMission.id}`);
    }
  } catch (err: any) {
    generalError.value = err.message || "Failed to create mission profile.";
  }
};

const handleClose = () => {
  emit("close");
};
</script>

<template>
  <div
    v-if="isOpen"
    data-testid="create-mission-wizard-modal"
    class="fixed inset-0 z-50 overflow-y-auto"
    role="dialog"
    aria-modal="true"
  >
    <div class="min-h-screen px-4 text-center flex items-center justify-center py-6">
      <!-- Backdrop -->
      <div
        class="fixed inset-0 bg-black/80 backdrop-blur-md transition-opacity"
        @click="handleClose"
      />

      <!-- Modal Container -->
      <div
        class="inline-block w-full max-w-4xl p-6 my-4 text-left align-middle transition-all transform bg-space-surface border border-space-border rounded-2xl shadow-2xl relative z-10 max-h-[90vh] flex flex-col"
      >
        <!-- Wizard Header -->
        <div class="flex items-center justify-between pb-4 border-b border-space-border shrink-0">
          <div class="flex items-center gap-3">
            <div class="p-2 rounded-xl bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
              <Rocket class="w-5 h-5" />
            </div>
            <div>
              <h2 class="text-lg font-bold text-white tracking-tight">
                Establish Spaceflight Mission Profile
              </h2>
              <p class="text-xs font-mono text-gray-400">
                Multi-phase operational environment, duration calculus, tasks & life support configuration
              </p>
            </div>
          </div>

          <button
            type="button"
            data-testid="close-wizard-btn"
            class="p-1.5 text-gray-400 hover:text-white rounded-lg hover:bg-space-surfaceLight transition-colors"
            @click="handleClose"
          >
            <X class="w-5 h-5" />
          </button>
        </div>

        <!-- Tab Step Indicators Bar -->
        <div class="py-3 border-b border-space-border shrink-0 overflow-x-auto">
          <nav class="flex items-center gap-2 min-w-max">
            <button
              v-for="tab in tabs"
              :key="tab.index"
              type="button"
              :data-testid="`wizard-tab-step-${tab.index}`"
              class="flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-mono transition-all border"
              :class="[
                store.currentTab === tab.index
                  ? 'bg-cyan-500/20 border-cyan-400 text-cyan-300 font-bold shadow-sm'
                  : 'bg-space-bg border-space-border text-gray-400 hover:text-gray-200',
                store.errors[`tab_${tab.index}`]?.length
                  ? 'border-rose-500/60 text-rose-300'
                  : ''
              ]"
              @click="goToTab(tab.index)"
            >
              <component :is="tab.icon" class="w-3.5 h-3.5 shrink-0" />
              <span>{{ tab.index + 1 }}. {{ tab.title }}</span>

              <!-- Tab Error Indicator -->
              <span
                v-if="store.errors[`tab_${tab.index}`]?.length"
                class="w-2 h-2 rounded-full bg-rose-500 animate-pulse"
                title="Validation errors"
              />
            </button>
          </nav>
        </div>

        <!-- General Error Banner -->
        <div
          v-if="generalError"
          data-testid="wizard-general-error"
          class="my-3 p-3 rounded-lg bg-rose-950/40 border border-rose-500/40 text-xs font-mono text-rose-300 flex items-center gap-2 shrink-0"
        >
          <AlertCircle class="w-4 h-4 shrink-0 text-rose-400" />
          <span>{{ generalError }}</span>
        </div>

        <!-- Active Tab Panel Content (Scrollable) -->
        <div class="py-4 overflow-y-auto flex-1 pr-1">
          <SpaceEnvironmentTab v-if="store.currentTab === 0" />
          <DurationTab v-else-if="store.currentTab === 1" />
          <MissionTasksTab v-else-if="store.currentTab === 2" />
          <MissionScheduleTab v-else-if="store.currentTab === 3" />
          <ECLSSConfigurationTab v-else-if="store.currentTab === 4" />
        </div>

        <!-- Wizard Navigation Footer -->
        <div class="flex items-center justify-between pt-4 border-t border-space-border shrink-0">
          <button
            type="button"
            data-testid="wizard-prev-btn"
            :disabled="store.currentTab === 0"
            class="inline-flex items-center gap-1 px-3.5 py-2 text-xs font-mono font-medium rounded-lg border border-space-border bg-space-bg text-gray-300 hover:text-white disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
            @click="prevTab"
          >
            <ChevronLeft class="w-4 h-4" />
            <span>Previous</span>
          </button>

          <div class="flex items-center gap-2">
            <button
              v-if="store.currentTab < tabs.length - 1"
              type="button"
              data-testid="wizard-next-btn"
              class="inline-flex items-center gap-1 px-4 py-2 text-xs font-mono font-semibold rounded-lg bg-space-surfaceLight hover:bg-space-surfaceLight/80 text-white border border-space-border transition-colors"
              @click="nextTab"
            >
              <span>Next</span>
              <ChevronRight class="w-4 h-4" />
            </button>

            <button
              type="button"
              data-testid="wizard-submit-btn"
              :disabled="store.isSubmitting"
              class="inline-flex items-center gap-2 px-5 py-2 text-xs font-mono font-bold rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white shadow-lg shadow-cyan-600/20 disabled:opacity-50 transition-all"
              @click="handleSubmit"
            >
              <Loader2 v-if="store.isSubmitting" class="w-4 h-4 animate-spin" />
              <Rocket v-else class="w-4 h-4" />
              <span>{{ store.isSubmitting ? 'Creating Profile...' : 'Create Mission Profile' }}</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
