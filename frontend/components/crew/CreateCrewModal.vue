<script setup lang="ts">
import { X, Users } from "lucide-vue-next";
import type { CrewCreate } from "~/types/roster";
import { useRosterStore } from "~/stores/rosterStore";

defineProps<{
  isOpen: boolean;
}>();

const emit = defineEmits<{
  (e: "close"): void;
  (e: "created"): void;
}>();

const rosterStore = useRosterStore();

const form = reactive<CrewCreate>({
  name: "",
  callsign: "",
  mission_type: "Exploration",
  mission_id: ""
});

const isSubmitting = ref(false);
const errorMessage = ref<string | null>(null);

const handleSubmit = async () => {
  if (!form.name.trim() || !form.callsign.trim()) {
    errorMessage.value = "Crew name and callsign are required.";
    return;
  }

  isSubmitting.value = true;
  errorMessage.value = null;

  try {
    const payload: CrewCreate = {
      name: form.name,
      callsign: form.callsign,
      mission_type: form.mission_type,
      mission_id: form.mission_id || null
    };

    await rosterStore.createCrew(payload);
    emit("created");
    emit("close");
  } catch (err: any) {
    errorMessage.value = err.message || "Failed to create crew";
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
            <div class="p-1.5 rounded-lg bg-blue-500/10 text-blue-400 border border-blue-500/20">
              <Users class="w-4 h-4" />
            </div>
            <h3 class="text-base font-semibold text-white">Create New Crew</h3>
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
            <label class="block text-xs font-mono text-gray-300 mb-1">Parent Mission (Crew belongs to Mission) *</label>
            <select
              v-model="form.mission_id"
              class="w-full bg-space-bg border border-space-border rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-cyan-500"
            >
              <option value="">-- Select Assigned Mission --</option>
              <option
                v-for="m in rosterStore.missions"
                :key="m.id"
                :value="m.id"
              >
                {{ m.name }} ({{ m.phase }})
              </option>
            </select>
          </div>

          <div>
            <label class="block text-xs font-mono text-gray-300 mb-1">Crew Name *</label>
            <input
              v-model="form.name"
              type="text"
              placeholder="e.g. Expedition Prime"
              required
              class="w-full bg-space-bg border border-space-border rounded-lg px-3 py-2 text-sm text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
            />
          </div>

          <div>
            <label class="block text-xs font-mono text-gray-300 mb-1">Crew Callsign *</label>
            <input
              v-model="form.callsign"
              type="text"
              placeholder="e.g. VANGUARD-1"
              required
              class="w-full bg-space-bg border border-space-border rounded-lg px-3 py-2 text-sm text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
            />
          </div>

          <div>
            <label class="block text-xs font-mono text-gray-300 mb-1">Mission Type</label>
            <input
              v-model="form.mission_type"
              type="text"
              placeholder="e.g. Lunar Surface Operations"
              required
              class="w-full bg-space-bg border border-space-border rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-cyan-500"
            />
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
              {{ isSubmitting ? "Registering..." : "Register Crew" }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>
