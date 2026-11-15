<script setup lang="ts">
import { X, UserCheck } from "lucide-vue-next";
import type { CrewMemberCreate, CrewMemberRole } from "~/types/roster";
import { useRosterStore } from "~/stores/rosterStore";

defineProps<{
  isOpen: boolean;
}>();

const emit = defineEmits<{
  (e: "close"): void;
  (e: "created"): void;
}>();

const rosterStore = useRosterStore();

const form = reactive<CrewMemberCreate>({
  name: "",
  callsign: "",
  role: "MISSION_SPECIALIST",
  crew_id: "",
  baselines: {
    resting_heart_rate: 65,
    blood_pressure_systolic: 120,
    blood_pressure_diastolic: 80,
    target_sleep_hours: 8
  }
});

const roles: CrewMemberRole[] = [
  "COMMANDER",
  "PILOT",
  "FLIGHT_ENGINEER",
  "MISSION_SPECIALIST",
  "PAYLOAD_SPECIALIST"
];

const isSubmitting = ref(false);
const errorMessage = ref<string | null>(null);

const handleSubmit = async () => {
  if (!form.name.trim() || !form.callsign.trim()) {
    errorMessage.value = "Name and callsign are required.";
    return;
  }

  isSubmitting.value = true;
  errorMessage.value = null;

  try {
    const payload: CrewMemberCreate = {
      name: form.name,
      callsign: form.callsign,
      role: form.role,
      crew_id: form.crew_id || null,
      baselines: { ...form.baselines }
    };

    await rosterStore.createCrewMember(payload);
    emit("created");
    emit("close");
  } catch (err: any) {
    errorMessage.value = err.message || "Failed to create astronaut profile";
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
      <div class="inline-block w-full max-w-lg p-6 my-8 text-left align-middle transition-all transform bg-space-surface border border-space-border rounded-2xl shadow-2xl relative z-10">
        <div class="flex items-center justify-between pb-4 border-b border-space-border">
          <div class="flex items-center gap-2">
            <div class="p-1.5 rounded-lg bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
              <UserCheck class="w-4 h-4" />
            </div>
            <h3 class="text-base font-semibold text-white">Enroll Astronaut Profile</h3>
          </div>
          <button class="text-gray-400 hover:text-white transition-colors" @click="emit('close')">
            <X class="w-5 h-5" />
          </button>
        </div>

        <form class="space-y-4 mt-4" @submit.prevent="handleSubmit">
          <div v-if="errorMessage" class="p-3 rounded-lg bg-red-950/40 border border-red-500/30 text-xs text-red-300">
            {{ errorMessage }}
          </div>

          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="block text-xs font-mono text-gray-300 mb-1">Full Name *</label>
              <input
                v-model="form.name"
                type="text"
                placeholder="Dr. Sarah Connor"
                required
                class="w-full bg-space-bg border border-space-border rounded-lg px-3 py-2 text-sm text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
              />
            </div>
            <div>
              <label class="block text-xs font-mono text-gray-300 mb-1">Astronaut Callsign *</label>
              <input
                v-model="form.callsign"
                type="text"
                placeholder="PHOENIX"
                required
                class="w-full bg-space-bg border border-space-border rounded-lg px-3 py-2 text-sm text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
              />
            </div>
          </div>

          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="block text-xs font-mono text-gray-300 mb-1">Operational Role *</label>
              <select
                v-model="form.role"
                class="w-full bg-space-bg border border-space-border rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-cyan-500"
              >
                <option v-for="r in roles" :key="r" :value="r">
                  {{ r.replace('_', ' ') }}
                </option>
              </select>
            </div>

            <div>
              <label class="block text-xs font-mono text-gray-300 mb-1">Parent Crew Affiliation *</label>
              <select
                v-model="form.crew_id"
                class="w-full bg-space-bg border border-space-border rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-cyan-500"
              >
                <option value="">-- Assign to Crew --</option>
                <option
                  v-for="c in rosterStore.crews"
                  :key="c.id"
                  :value="c.id"
                >
                  {{ c.name }} ({{ c.callsign }})
                </option>
              </select>
            </div>
          </div>

          <!-- Baselines section -->
          <div class="p-3 rounded-xl bg-space-bg/60 border border-space-border/60 space-y-3">
            <h4 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold">
              Clinical Baseline Targets
            </h4>
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-2">
              <div>
                <label class="block text-[11px] font-mono text-gray-400 mb-1">Resting HR</label>
                <input
                  v-model.number="form.baselines.resting_heart_rate"
                  type="number"
                  min="40"
                  max="120"
                  class="w-full bg-space-surface border border-space-border rounded px-2.5 py-1.5 text-xs text-white"
                />
              </div>
              <div>
                <label class="block text-[11px] font-mono text-gray-400 mb-1">Systolic BP</label>
                <input
                  v-model.number="form.baselines.blood_pressure_systolic"
                  type="number"
                  min="80"
                  max="160"
                  class="w-full bg-space-surface border border-space-border rounded px-2.5 py-1.5 text-xs text-white"
                />
              </div>
              <div>
                <label class="block text-[11px] font-mono text-gray-400 mb-1">Diastolic BP</label>
                <input
                  v-model.number="form.baselines.blood_pressure_diastolic"
                  type="number"
                  min="50"
                  max="100"
                  class="w-full bg-space-surface border border-space-border rounded px-2.5 py-1.5 text-xs text-white"
                />
              </div>
              <div>
                <label class="block text-[11px] font-mono text-gray-400 mb-1">Sleep (hrs)</label>
                <input
                  v-model.number="form.baselines.target_sleep_hours"
                  type="number"
                  step="0.5"
                  min="5"
                  max="12"
                  class="w-full bg-space-surface border border-space-border rounded px-2.5 py-1.5 text-xs text-white"
                />
              </div>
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
              {{ isSubmitting ? "Enrolling..." : "Enroll Profile" }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>
