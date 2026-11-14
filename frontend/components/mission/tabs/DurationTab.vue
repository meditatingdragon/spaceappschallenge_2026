<script setup lang="ts">
import { Rocket, Clock, Radio, Calendar } from "lucide-vue-next";
import { useMissionCreationStore } from "~/stores/missionCreation";
import DurationInput from "../DurationInput.vue";

const store = useMissionCreationStore();

const missionPhases = [
  { label: "Low Earth Orbit (LEO)", value: "LEO_STATION" },
  { label: "Lunar Orbit (Gateway)", value: "LUNAR_ORBIT" },
  { label: "Lunar Surface (Artemis)", value: "LUNAR_SURFACE" },
  { label: "Mars Transit", value: "MARS_TRANSIT" },
  { label: "Mars Surface", value: "MARS_SURFACE" }
];
</script>

<template>
  <div class="space-y-6">
    <!-- Mission Basics Group -->
    <div class="p-4 rounded-xl bg-space-surface border border-space-border space-y-4">
      <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold flex items-center gap-2">
        <Rocket class="w-4 h-4" />
        Mission Identification & Target Phase
      </h3>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label class="block text-xs font-mono text-gray-400 mb-1">
            Mission Campaign Name <span class="text-rose-400">*</span>
          </label>
          <input
            v-model="store.draft.name"
            data-testid="mission-name-input"
            type="text"
            required
            placeholder="e.g. Artemis V - Polar Habitat"
            class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
          />
          <p v-if="store.errors['tab_1'] && !store.draft.name" class="text-[10px] text-rose-400 font-mono mt-1">
            Mission name is required.
          </p>
        </div>

        <div>
          <label class="block text-xs font-mono text-gray-400 mb-1">
            Operational Phase <span class="text-rose-400">*</span>
          </label>
          <select
            v-model="store.draft.phase"
            data-testid="mission-phase-select"
            class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white focus:outline-none focus:border-cyan-500"
          >
            <option v-for="p in missionPhases" :key="p.value" :value="p.value">
              {{ p.label }}
            </option>
          </select>
        </div>
      </div>
    </div>

    <!-- Duration Converter Group -->
    <div class="p-4 rounded-xl bg-space-surface border border-space-border space-y-4">
      <div class="flex items-center justify-between">
        <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold flex items-center gap-2">
          <Clock class="w-4 h-4" />
          Mission Duration Configuration
        </h3>
        <span class="text-[11px] font-mono text-gray-400">
          Backend Integer: <strong class="text-cyan-400">{{ store.draft.duration_hours }} hours</strong>
        </span>
      </div>

      <DurationInput
        v-model="store.totalDurationHours"
      />
    </div>

    <!-- Communications Telemetry Delay -->
    <div class="p-4 rounded-xl bg-space-surface border border-space-border space-y-4">
      <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold flex items-center gap-2">
        <Radio class="w-4 h-4" />
        Communications Latency Profile
      </h3>

      <div class="max-w-xs">
        <label class="block text-xs font-mono text-gray-400 mb-1">
          One-Way Light Delay (Seconds)
        </label>
        <div class="relative">
          <input
            v-model.number="store.draft.comm_delay_sec"
            data-testid="comm-delay-input"
            type="number"
            min="0"
            max="1800"
            class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
          />
          <span class="absolute right-3 top-2 text-xs font-mono text-gray-500">sec</span>
        </div>
        <p class="text-[10px] font-mono text-gray-500 mt-1">
          0s for LEO/Lunar; up to 1200s (20 mins) for Mars.
        </p>
      </div>
    </div>
  </div>
</template>
