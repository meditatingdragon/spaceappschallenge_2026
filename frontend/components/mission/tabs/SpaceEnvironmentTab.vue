<script setup lang="ts">
import {
  Compass,
  Thermometer,
  ShieldAlert,
  Orbit,
  Sparkles,
  Info
} from "lucide-vue-next";
import { useMissionCreationStore } from "~/stores/missionCreation";
import type { SpaceEnvironmentForm } from "~/types/missionProfile";

const store = useMissionCreationStore();

// Ensure space_environment object is initialized
if (!store.draft.space_environment) {
  store.draft.space_environment = {
    surface_location_lat: -89.9,
    surface_location_lon: 0.0,
    surface_location_name: "Shackleton Crater Rim",
    surface_temperature_kelvin: 220.0,
    temperature_gradient_k_per_hr: 5.0,
    micrometeoroid_flux: 0.05,
    dust_particulate_index: 45.0,
    cosmic_radiation_gcr_msv_day: 1.2,
    gravity_profile_g: 0.166
  };
}

const env = computed(() => store.draft.space_environment!);

// Kelvin to Celsius live conversion helper
const celsiusEquivalent = computed(() => {
  const k = Number(env.value.surface_temperature_kelvin);
  if (isNaN(k) || k <= 0) return "--";
  const c = k - 273.15;
  return `${c >= 0 ? "+" : ""}${c.toFixed(1)}°C`;
});

// Gravity preset chips
const gravityPresets = [
  { label: "0.0g Microgravity", value: 0.0 },
  { label: "0.166g Moon", value: 0.166 },
  { label: "0.380g Mars", value: 0.38 },
  { label: "1.0g Earth", value: 1.0 }
];

const selectGravityPreset = (val: number) => {
  env.value.gravity_profile_g = val;
};

// Location Presets
interface EnvironmentPreset {
  name: string;
  locationName: string;
  lat: number | null;
  lon: number | null;
  tempK: number;
  gradient: number;
  micro: number;
  dust: number;
  gcr: number;
  gravity: number;
}

const presets: EnvironmentPreset[] = [
  {
    name: "Moon South Pole (Shackleton)",
    locationName: "Shackleton Crater Rim",
    lat: -89.9,
    lon: 0.0,
    tempK: 220.0,
    gradient: 5.0,
    micro: 0.05,
    dust: 60.0,
    gcr: 1.2,
    gravity: 0.166
  },
  {
    name: "LEO Orbit (Station)",
    locationName: "Low Earth Orbit (400km)",
    lat: 0.0,
    lon: 0.0,
    tempK: 290.0,
    gradient: 25.0,
    micro: 0.01,
    dust: 0.0,
    gcr: 0.4,
    gravity: 0.0
  },
  {
    name: "Mars Surface (Jezero)",
    locationName: "Jezero Crater Basin",
    lat: 18.38,
    lon: 77.58,
    tempK: 210.0,
    gradient: 8.0,
    micro: 0.02,
    dust: 85.0,
    gcr: 0.7,
    gravity: 0.38
  },
  {
    name: "Deep Space Transit",
    locationName: "Heliocentric Orbit",
    lat: null,
    lon: null,
    tempK: 180.0,
    gradient: 1.0,
    micro: 0.08,
    dust: 0.0,
    gcr: 1.8,
    gravity: 0.0
  }
];

const applyPreset = (preset: EnvironmentPreset) => {
  env.value.surface_location_name = preset.locationName;
  env.value.surface_location_lat = preset.lat;
  env.value.surface_location_lon = preset.lon;
  env.value.surface_temperature_kelvin = preset.tempK;
  env.value.temperature_gradient_k_per_hr = preset.gradient;
  env.value.micrometeoroid_flux = preset.micro;
  env.value.dust_particulate_index = preset.dust;
  env.value.cosmic_radiation_gcr_msv_day = preset.gcr;
  env.value.gravity_profile_g = preset.gravity;
};
</script>

<template>
  <div class="space-y-6">
    <!-- Presets Toolbar -->
    <div class="p-4 rounded-xl bg-space-surfaceLight/50 border border-space-border">
      <div class="flex items-center gap-2 mb-2.5">
        <Sparkles class="w-4 h-4 text-amber-400" />
        <span class="text-xs font-mono font-semibold uppercase tracking-wider text-gray-200">
          Operational Environment Presets
        </span>
      </div>
      <div class="flex flex-wrap gap-2">
        <button
          v-for="p in presets"
          :key="p.name"
          type="button"
          data-testid="preset-btn"
          class="px-2.5 py-1.5 rounded-lg text-xs font-mono border transition-all text-gray-300 border-space-border bg-space-bg hover:border-cyan-500 hover:text-white"
          @click="applyPreset(p)"
        >
          {{ p.name }}
        </button>
      </div>
    </div>

    <!-- Section 1: Coordinates & Location -->
    <div class="p-4 rounded-xl bg-space-surface border border-space-border space-y-4">
      <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold flex items-center gap-2">
        <Compass class="w-4 h-4" />
        Surface Location & Coordinates
      </h3>

      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div>
          <label class="block text-xs font-mono text-gray-400 mb-1">
            Location Name <span class="text-rose-400">*</span>
          </label>
          <input
            v-model="env.surface_location_name"
            data-testid="env-location-name"
            type="text"
            required
            placeholder="e.g. Shackleton Crater Rim"
            class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
          />
        </div>

        <div>
          <label class="block text-xs font-mono text-gray-400 mb-1">
            Latitude (°N/S)
          </label>
          <input
            v-model.number="env.surface_location_lat"
            data-testid="env-location-lat"
            type="number"
            step="0.01"
            min="-90"
            max="90"
            placeholder="-90.0 to +90.0"
            class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
          />
        </div>

        <div>
          <label class="block text-xs font-mono text-gray-400 mb-1">
            Longitude (°E/W)
          </label>
          <input
            v-model.number="env.surface_location_lon"
            data-testid="env-location-lon"
            type="number"
            step="0.01"
            min="-180"
            max="180"
            placeholder="-180.0 to +180.0"
            class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
          />
        </div>
      </div>
    </div>

    <!-- Section 2: Thermal Environment -->
    <div class="p-4 rounded-xl bg-space-surface border border-space-border space-y-4">
      <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold flex items-center gap-2">
        <Thermometer class="w-4 h-4" />
        Thermal Physics
      </h3>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <div class="flex items-center justify-between mb-1">
            <label class="block text-xs font-mono text-gray-400">
              Surface Temperature (Kelvin) <span class="text-rose-400">*</span>
            </label>
            <span
              data-testid="celsius-badge"
              class="px-2 py-0.5 rounded text-[11px] font-mono bg-cyan-950/60 border border-cyan-800 text-cyan-300"
            >
              {{ celsiusEquivalent }}
            </span>
          </div>
          <div class="relative">
            <input
              v-model.number="env.surface_temperature_kelvin"
              data-testid="env-temperature-kelvin"
              type="number"
              step="0.1"
              min="1"
              max="2000"
              class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
            />
            <span class="absolute right-3 top-2 text-xs font-mono text-gray-500">K</span>
          </div>
          <p v-if="env.surface_temperature_kelvin <= 0" class="text-[10px] text-rose-400 font-mono mt-1">
            Temperature must be positive (> 0 Kelvin).
          </p>
        </div>

        <div>
          <label class="block text-xs font-mono text-gray-400 mb-1">
            Thermal Gradient (K/hr)
          </label>
          <div class="relative">
            <input
              v-model.number="env.temperature_gradient_k_per_hr"
              data-testid="env-gradient"
              type="number"
              step="0.1"
              class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
            />
            <span class="absolute right-3 top-2 text-xs font-mono text-gray-500">K/hr</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Section 3: Environmental Hazards & Radiation -->
    <div class="p-4 rounded-xl bg-space-surface border border-space-border space-y-4">
      <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold flex items-center gap-2">
        <ShieldAlert class="w-4 h-4" />
        Planetary Hazards & Radiation Baseline
      </h3>

      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <!-- Micrometeoroid Flux -->
        <div>
          <label class="block text-xs font-mono text-gray-400 mb-1">
            Micrometeoroid Flux Rate
          </label>
          <div class="relative">
            <input
              v-model.number="env.micrometeoroid_flux"
              data-testid="env-micrometeoroid"
              type="number"
              step="0.01"
              min="0"
              class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
            />
            <span class="absolute right-3 top-2 text-xs font-mono text-gray-500">per m²/d</span>
          </div>
        </div>

        <!-- Dust Particulate Index -->
        <div>
          <div class="flex items-center justify-between mb-1">
            <label class="block text-xs font-mono text-gray-400">
              Dust Particulate Index
            </label>
            <span class="text-xs font-mono text-amber-400">{{ env.dust_particulate_index }} / 100</span>
          </div>
          <input
            v-model.number="env.dust_particulate_index"
            data-testid="env-dust-index"
            type="range"
            min="0"
            max="100"
            class="w-full accent-amber-500 bg-space-bg"
          />
          <div class="flex justify-between text-[10px] font-mono text-gray-500 mt-0.5">
            <span>0 (None)</span>
            <span>50 (Moderate)</span>
            <span>100 (Severe)</span>
          </div>
        </div>

        <!-- Cosmic Radiation GCR -->
        <div>
          <label class="block text-xs font-mono text-gray-400 mb-1">
            Cosmic Radiation (GCR)
          </label>
          <div class="relative">
            <input
              v-model.number="env.cosmic_radiation_gcr_msv_day"
              data-testid="env-radiation"
              type="number"
              step="0.1"
              min="0"
              class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
            />
            <span class="absolute right-3 top-2 text-xs font-mono text-gray-500">mSv/d</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Section 4: Gravity Profile -->
    <div class="p-4 rounded-xl bg-space-surface border border-space-border space-y-4">
      <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold flex items-center gap-2">
        <Orbit class="w-4 h-4" />
        Gravity Profile
      </h3>

      <div class="space-y-3">
        <!-- Preset Radio Chips -->
        <div class="flex flex-wrap gap-2">
          <button
            v-for="chip in gravityPresets"
            :key="chip.label"
            type="button"
            data-testid="gravity-preset-btn"
            class="px-3 py-1.5 rounded-lg text-xs font-mono border transition-all"
            :class="
              Math.abs(env.gravity_profile_g - chip.value) < 0.001
                ? 'bg-cyan-500/20 border-cyan-400 text-cyan-300 font-bold'
                : 'bg-space-bg border-space-border text-gray-400 hover:text-white'
            "
            @click="selectGravityPreset(chip.value)"
          >
            {{ chip.label }}
          </button>
        </div>

        <!-- Custom Gravity Input -->
        <div class="max-w-xs">
          <label class="block text-xs font-mono text-gray-400 mb-1">
            Custom Gravity Factor (g)
          </label>
          <div class="relative">
            <input
              v-model.number="env.gravity_profile_g"
              data-testid="env-gravity-input"
              type="number"
              step="0.001"
              min="0"
              max="2.0"
              class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
            />
            <span class="absolute right-3 top-2 text-xs font-mono text-gray-500">g</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
