<script setup lang="ts">
import { X, Rocket } from "lucide-vue-next";
import type { MissionCreate, MissionPhase } from "~/types/roster";
import { useRosterStore } from "~/stores/rosterStore";

defineProps<{
  isOpen: boolean;
}>();

const emit = defineEmits<{
  (e: "close"): void;
  (e: "created"): void;
}>();

const rosterStore = useRosterStore();

const form = reactive<MissionCreate>({
  name: "",
  phase: "LEO_STATION",
  duration_days: 180,
  comm_delay_sec: 2,
  status: "ACTIVE"
});

const isSubmitting = ref(false);
const errorMessage = ref<string | null>(null);

const phases: MissionPhase[] = [
  "LEO_STATION",
  "LUNAR_ORBIT",
  "LUNAR_SURFACE",
  "MARS_TRANSIT",
  "MARS_SURFACE"
];

const handleSubmit = async () => {
  if (!form.name.trim()) {
    errorMessage.value = "Mission name is required.";
    return;
  }

  isSubmitting.value = true;
  errorMessage.value = null;

  try {
    await rosterStore.createMission({ ...form });
    emit("created");
    emit("close");
  } catch (err: any) {
    errorMessage.value = err.message || "Failed to create mission";
  } finally {
    isSubmitting.value = false;
  }
};
</script>

<template>
  <div v-if="isOpen" class="fixed inset-0 z-50 overflow-y-auto" role="dialog" aria-modal="true">
    <div class="min-h-screen px-4 text-center flex items-center justify-center">
      <!-- Backdrop -->
      <div class="fixed inset-0 bg-black/70 backdrop-blur-sm transition-opacity" @click="emit('close')" />

      <!-- Modal Card -->
      <div class="inline-block w-full max-w-md p-6 my-8 text-left align-middle transition-all transform bg-space-surface border border-space-border rounded-2xl shadow-2xl relative z-10">
        <div class="flex items-center justify-between pb-4 border-b border-space-border">
          <div class="flex items-center gap-2">
            <div class="p-1.5 rounded-lg bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
              <Rocket class="w-4 h-4" />
            </div>
            <h3 class="text-base font-semibold text-white">Create New Mission</h3>
          </div>
          <button class="text-gray-400 hover:text-white transition-colors" @click="emit('close')">
            <X class="w-5 h-5" />
          </button>
        </div>

        <form class="space-y-4 mt-4" @submit.prevent="handleSubmit">
          <div v-if="errorMessage" class="p-3 rounded-lg bg-red-950/40 border border-red-500/30 text-xs text-red-300">
            {{ errorMessage }}
          </div>

          <div>
            <label class="block text-xs font-mono text-gray-300 mb-1">Mission Name *</label>
            <input
              v-model="form.name"
              type="text"
              placeholder="e.g. Artemis VII"
              required
              class="w-full bg-space-bg border border-space-border rounded-lg px-3 py-2 text-sm text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
            />
          </div>

          <div>
            <label class="block text-xs font-mono text-gray-300 mb-1">Mission Phase *</label>
            <select
              v-model="form.phase"
              class="w-full bg-space-bg border border-space-border rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-cyan-500"
            >
              <option v-for="p in phases" :key="p" :value="p">{{ p }}</option>
            </select>
          </div>

          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="block text-xs font-mono text-gray-300 mb-1">Duration (Days)</label>
              <input
                v-model.number="form.duration_days"
                type="number"
                min="1"
                required
                class="w-full bg-space-bg border border-space-border rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-cyan-500"
              />
            </div>
            <div>
              <label class="block text-xs font-mono text-gray-300 mb-1">Comm Delay (Sec)</label>
              <input
                v-model.number="form.comm_delay_sec"
                type="number"
                min="0"
                required
                class="w-full bg-space-bg border border-space-border rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-cyan-500"
              />
            </div>
          </div>

          <div class="pt-4 border-t border-space-border flex items-center justify-end gap-3">
            <button
              type="button"
              class="px-4 py-2 text-xs font-medium text-gray-300 hover:text-white rounded-lg hover:bg-space-surfaceLight transition-colors"
              @click="emit('close')"
            >
              Cancel
            </button>
            <button
              type="submit"
              class="px-4 py-2 text-xs font-semibold rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white transition-colors disabled:opacity-50"
              :disabled="isSubmitting"
            >
              {{ isSubmitting ? "Creating..." : "Establish Mission" }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>
