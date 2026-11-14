<script setup lang="ts">
import {
  Wind,
  Gauge,
  Thermometer,
  Droplets,
  AlertTriangle,
  CheckCircle2,
  MapPin,
  FileText
} from "lucide-vue-next";
import { useMissionCreationStore } from "~/stores/missionCreation";
import type { ECLSSProfileForm } from "~/types/missionProfile";

const store = useMissionCreationStore();

if (!store.draft.eclss) {
  store.draft.eclss = {
    eclss_description: "Standard Exploration Atmosphere with Sabatier CO2 scrubbers.",
    mission_locations: ["LUNAR_SURFACE"],
    cabin_nominal_pressure_kpa: 101.3,
    o2_percentage: 21.0,
    co2_partial_pressure_mmhg: 2.5,
    cabin_temperature_celsius: 21.0,
    relative_humidity_percentage: 45.0
  };
}

const eclss = computed(() => store.draft.eclss!);

const availableLocations = [
  { label: "Lunar Surface", value: "LUNAR_SURFACE" },
  { label: "Lunar Orbit", value: "LUNAR_ORBIT" },
  { label: "Space Station", value: "SPACE_STATION" },
  { label: "Deep Space Transit", value: "DEEP_SPACE_TRANSIT" },
  { label: "Mars Surface", value: "MARS_SURFACE" }
];

const toggleLocation = (locVal: string) => {
  const list = eclss.value.mission_locations;
  const idx = list.indexOf(locVal);
  if (idx > -1) {
    if (list.length > 1) {
      list.splice(idx, 1);
    }
  } else {
    list.push(locVal);
  }
};

// CO2 Hazard helper
const co2Status = computed(() => {
  const co2 = Number(eclss.value.co2_partial_pressure_mmhg) || 0;
  if (co2 <= 3.0) {
    return {
      status: "NOMINAL",
      color: "text-emerald-400 bg-emerald-500/10 border-emerald-500/30",
      message: "Nominal cabin atmospheric CO2 level (<= 3.0 mmHg). Low hypercapnia risk."
    };
  } else if (co2 <= 5.0) {
    return {
      status: "ELEVATED",
      color: "text-amber-400 bg-amber-500/10 border-amber-500/30",
      message: "Elevated ambient CO2 (3.0 - 5.0 mmHg). Increased risk of mild headache and elevated intracranial pressure."
    };
  } else {
    return {
      status: "CRITICAL HAZARD",
      color: "text-rose-400 bg-rose-500/10 border-rose-500/30",
      message: "Severe hypercapnic condition (> 5.0 mmHg). Cognitive impairment, visual disturbances, and acute operational risk."
    };
  }
});

// O2 Status helper
const o2Status = computed(() => {
  const o2 = Number(eclss.value.o2_percentage) || 0;
  if (o2 < 19.5) {
    return { status: "HYPOXIC", color: "text-rose-400 border-rose-500/30" };
  } else if (o2 > 24.0) {
    return { status: "HYPEROXIC / FLAMMABILITY", color: "text-amber-400 border-amber-500/30" };
  }
  return { status: "NOMINAL", color: "text-emerald-400 border-emerald-500/30" };
});
</script>

<template>
  <div class="space-y-6">
    <!-- Section 1: Habitat Locations -->
    <div class="p-4 rounded-xl bg-space-surface border border-space-border space-y-4">
      <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold flex items-center gap-2">
        <MapPin class="w-4 h-4" />
        ECLSS Operational Locations
      </h3>
      <p class="text-[11px] font-mono text-gray-400">
        Select all operational habitats and transit compartments managed by this life support configuration:
      </p>

      <div class="flex flex-wrap gap-2">
        <button
          v-for="loc in availableLocations"
          :key="loc.value"
          type="button"
          data-testid="location-badge"
          class="px-3 py-1.5 rounded-lg text-xs font-mono border transition-all"
          :class="
            eclss.mission_locations.includes(loc.value)
              ? 'bg-cyan-500/20 border-cyan-400 text-cyan-300 font-bold'
              : 'bg-space-bg border-space-border text-gray-400 hover:text-white'
          "
          @click="toggleLocation(loc.value)"
        >
          {{ loc.label }}
        </button>
      </div>
    </div>

    <!-- Section 2: Atmospheric Controls -->
    <div class="p-4 rounded-xl bg-space-surface border border-space-border space-y-5">
      <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold flex items-center gap-2">
        <Wind class="w-4 h-4" />
        Atmospheric Composition & Pressurization
      </h3>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-5">
        <!-- Cabin Nominal Pressure -->
        <div>
          <div class="flex items-center justify-between mb-1">
            <label class="block text-xs font-mono text-gray-400 flex items-center gap-1.5">
              <Gauge class="w-3.5 h-3.5 text-cyan-400" />
              Cabin Pressure (kPa)
            </label>
            <span class="text-xs font-mono font-bold text-white">{{ eclss.cabin_nominal_pressure_kpa }} kPa</span>
          </div>
          <input
            v-model.number="eclss.cabin_nominal_pressure_kpa"
            data-testid="eclss-pressure-input"
            type="number"
            step="0.1"
            min="10"
            max="120"
            class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
          />
          <div class="flex justify-between text-[10px] font-mono text-gray-500 mt-1">
            <span>56.5 kPa (Exploration)</span>
            <span>101.3 kPa (Standard 1 atm)</span>
          </div>
        </div>

        <!-- Oxygen Percentage -->
        <div>
          <div class="flex items-center justify-between mb-1">
            <label class="block text-xs font-mono text-gray-400 flex items-center gap-1.5">
              <Wind class="w-3.5 h-3.5 text-cyan-400" />
              Oxygen Concentration (O₂)
            </label>
            <span
              data-testid="o2-status-badge"
              class="px-2 py-0.5 rounded text-[10px] font-mono border"
              :class="o2Status.color"
            >
              {{ eclss.o2_percentage }}% ({{ o2Status.status }})
            </span>
          </div>
          <input
            v-model.number="eclss.o2_percentage"
            data-testid="eclss-o2-slider"
            type="range"
            min="15"
            max="34"
            step="0.5"
            class="w-full accent-cyan-500 bg-space-bg"
          />
          <div class="flex justify-between text-[10px] font-mono text-gray-500 mt-0.5">
            <span>19.5% (Min Safe)</span>
            <span>21.0% (Nominal)</span>
            <span>34.0% (EVA Prep)</span>
          </div>
        </div>

        <!-- CO2 Partial Pressure -->
        <div>
          <div class="flex items-center justify-between mb-1">
            <label class="block text-xs font-mono text-gray-400 flex items-center gap-1.5">
              <AlertTriangle class="w-3.5 h-3.5 text-amber-400" />
              CO₂ Partial Pressure (mmHg)
            </label>
            <span
              data-testid="co2-status-badge"
              class="px-2 py-0.5 rounded text-[10px] font-mono border"
              :class="co2Status.color"
            >
              {{ eclss.co2_partial_pressure_mmhg }} mmHg ({{ co2Status.status }})
            </span>
          </div>
          <input
            v-model.number="eclss.co2_partial_pressure_mmhg"
            data-testid="eclss-co2-input"
            type="number"
            step="0.1"
            min="0"
            max="15"
            class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
          />
          <p
            data-testid="co2-message"
            class="text-[10px] font-mono mt-1.5 p-2 rounded border"
            :class="co2Status.color"
          >
            {{ co2Status.message }}
          </p>
        </div>

        <!-- Cabin Temperature & Humidity -->
        <div class="space-y-4">
          <!-- Temp -->
          <div>
            <div class="flex items-center justify-between mb-1">
              <label class="block text-xs font-mono text-gray-400 flex items-center gap-1.5">
                <Thermometer class="w-3.5 h-3.5 text-cyan-400" />
                Cabin Temperature (°C)
              </label>
              <span class="text-xs font-mono text-white">{{ eclss.cabin_temperature_celsius }}°C</span>
            </div>
            <input
              v-model.number="eclss.cabin_temperature_celsius"
              data-testid="eclss-temp-input"
              type="number"
              step="0.5"
              min="15"
              max="30"
              class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
            />
          </div>

          <!-- Humidity -->
          <div>
            <div class="flex items-center justify-between mb-1">
              <label class="block text-xs font-mono text-gray-400 flex items-center gap-1.5">
                <Droplets class="w-3.5 h-3.5 text-cyan-400" />
                Relative Humidity (%)
              </label>
              <span class="text-xs font-mono text-white">{{ eclss.relative_humidity_percentage }}%</span>
            </div>
            <input
              v-model.number="eclss.relative_humidity_percentage"
              data-testid="eclss-humidity-slider"
              type="range"
              min="20"
              max="70"
              step="1"
              class="w-full accent-cyan-500 bg-space-bg"
            />
          </div>
        </div>
      </div>
    </div>

    <!-- Section 3: Architecture Description -->
    <div class="p-4 rounded-xl bg-space-surface border border-space-border space-y-3">
      <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold flex items-center gap-2">
        <FileText class="w-4 h-4" />
        ECLSS Architecture & Scrubber Configuration
      </h3>

      <div>
        <label class="block text-xs font-mono text-gray-400 mb-1">
          System Description <span class="text-rose-400">*</span>
        </label>
        <textarea
          v-model="eclss.eclss_description"
          data-testid="eclss-description-input"
          rows="3"
          placeholder="e.g. Sabatier reactor with amine scrubbing beds and backup LiOH canisters..."
          class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
        />
        <p v-if="store.errors['tab_4'] && (!eclss.eclss_description || eclss.eclss_description.length < 5)" class="text-[10px] text-rose-400 font-mono mt-1">
          ECLSS description must be at least 5 characters.
        </p>
      </div>
    </div>
  </div>
</template>
