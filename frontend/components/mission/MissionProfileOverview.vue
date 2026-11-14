<script setup lang="ts">
import {
  Compass,
  Thermometer,
  ShieldAlert,
  Orbit,
  Wind,
  Gauge,
  Droplets,
  CalendarDays,
  ListTodo,
  Clock,
  HeartPulse,
  ChevronDown,
  ChevronUp,
  MapPin,
  AlertTriangle,
  Info
} from "lucide-vue-next";
import type {
  MissionProfileResponse,
  ScheduleEventResponse,
  MissionTaskResponse
} from "~/types/missionProfile";

interface Props {
  profile: MissionProfileResponse | null;
  scheduleEvents?: ScheduleEventResponse[];
  tasks?: MissionTaskResponse[];
  formattedDuration?: string;
}

const props = withDefaults(defineProps<Props>(), {
  profile: null,
  scheduleEvents: () => [],
  tasks: () => [],
  formattedDuration: ""
});

const isTasksOpen = ref(true);
const isScheduleOpen = ref(true);

// Environment Celsius conversion
const tempCelsius = computed(() => {
  const k = props.profile?.space_environment?.surface_temperature_kelvin;
  if (!k || isNaN(k)) return "--";
  const c = k - 273.15;
  return `${c >= 0 ? "+" : ""}${c.toFixed(1)}°C`;
});

// Gravity label
const gravityLabel = computed(() => {
  const g = props.profile?.space_environment?.gravity_profile_g;
  if (g === undefined || g === null) return "--";
  if (Math.abs(g - 0.0) < 0.01) return "0.0g (Microgravity)";
  if (Math.abs(g - 0.166) < 0.02) return "0.166g (Lunar Gravity)";
  if (Math.abs(g - 0.38) < 0.02) return "0.380g (Martian Gravity)";
  if (Math.abs(g - 1.0) < 0.01) return "1.0g (Earth Standard)";
  return `${g.toFixed(3)}g (Custom)`;
});

// CO2 Status
const co2Badge = computed(() => {
  const co2 = props.profile?.co2_partial_pressure_mmhg ?? 0;
  if (co2 <= 3.0) {
    return { label: "Nominal", color: "text-emerald-400 bg-emerald-500/10 border-emerald-500/30" };
  } else if (co2 <= 5.0) {
    return { label: "Elevated", color: "text-amber-400 bg-amber-500/10 border-amber-500/30" };
  }
  return { label: "Critical", color: "text-rose-400 bg-rose-500/10 border-rose-500/30" };
});

const getPriorityColor = (priority: string) => {
  switch (priority) {
    case "CRITICAL":
      return "text-rose-400 bg-rose-500/10 border-rose-500/30";
    case "HIGH":
      return "text-amber-400 bg-amber-500/10 border-amber-500/30";
    case "MEDIUM":
      return "text-cyan-400 bg-cyan-500/10 border-cyan-500/30";
    case "LOW":
    default:
      return "text-gray-400 bg-gray-500/10 border-gray-500/30";
  }
};
</script>

<template>
  <div data-testid="mission-profile-overview" class="space-y-6">
    <!-- Fallback when mission has no profile configured -->
    <div
      v-if="!profile"
      data-testid="no-profile-fallback"
      class="p-6 rounded-2xl bg-space-surface/40 border border-dashed border-space-border text-center space-y-2"
    >
      <Info class="w-8 h-8 text-gray-500 mx-auto" />
      <h3 class="text-sm font-semibold text-gray-300">No Mission Profile Configured</h3>
      <p class="text-xs font-mono text-gray-500 max-w-md mx-auto">
        This mission was established with legacy parameters and does not contain detailed physical space environment or ECLSS telemetry profiles.
      </p>
    </div>

    <!-- Active Profile Content -->
    <template v-else>
      <!-- Telemetry Highlights Grid -->
      <div class="grid grid-cols-1 md:grid-cols-2 gap-5">
        <!-- Card 1: Space Environment Physics -->
        <div
          data-testid="space-environment-card"
          class="p-5 rounded-2xl bg-space-surface border border-space-border space-y-4"
        >
          <div class="flex items-center justify-between border-b border-space-border/60 pb-3">
            <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold flex items-center gap-2">
              <Compass class="w-4 h-4" />
              Physical Space Environment
            </h3>
            <span
              v-if="profile.space_environment"
              data-testid="gravity-badge"
              class="px-2.5 py-0.5 rounded text-[11px] font-mono bg-cyan-950/60 border border-cyan-800 text-cyan-300 font-bold"
            >
              {{ gravityLabel }}
            </span>
          </div>

          <div v-if="profile.space_environment" class="space-y-3">
            <div>
              <div class="text-[10px] font-mono text-gray-400">Target Location</div>
              <div class="text-sm font-semibold text-white flex items-center gap-1.5">
                <MapPin class="w-3.5 h-3.5 text-cyan-400" />
                {{ profile.space_environment.surface_location_name }}
              </div>
              <div
                v-if="profile.space_environment.surface_location_lat !== null && profile.space_environment.surface_location_lat !== undefined"
                class="text-[11px] font-mono text-gray-400 mt-0.5"
              >
                Coordinates: {{ profile.space_environment.surface_location_lat }}°N, {{ profile.space_environment.surface_location_lon }}°E
              </div>
            </div>

            <div class="grid grid-cols-2 sm:grid-cols-3 gap-3 pt-2 border-t border-space-border/40 font-mono text-xs">
              <div class="p-2.5 rounded-xl bg-space-bg border border-space-border/60">
                <div class="text-[10px] text-gray-400 flex items-center gap-1">
                  <Thermometer class="w-3 h-3 text-cyan-400" /> Temperature
                </div>
                <div class="font-bold text-white mt-1">
                  {{ profile.space_environment.surface_temperature_kelvin }} K
                </div>
                <div class="text-[10px] text-cyan-400">{{ tempCelsius }}</div>
              </div>

              <div class="p-2.5 rounded-xl bg-space-bg border border-space-border/60">
                <div class="text-[10px] text-gray-400 flex items-center gap-1">
                  <ShieldAlert class="w-3 h-3 text-amber-400" /> Cosmic GCR
                </div>
                <div class="font-bold text-white mt-1">
                  {{ profile.space_environment.cosmic_radiation_gcr_msv_day }}
                </div>
                <div class="text-[10px] text-gray-500">mSv/day</div>
              </div>

              <div class="p-2.5 rounded-xl bg-space-bg border border-space-border/60">
                <div class="text-[10px] text-gray-400 flex items-center gap-1">
                  <Orbit class="w-3 h-3 text-purple-400" /> Dust Index
                </div>
                <div class="font-bold text-white mt-1">
                  {{ profile.space_environment.dust_particulate_index }}
                </div>
                <div class="text-[10px] text-gray-500">/ 100</div>
              </div>
            </div>
          </div>
        </div>

        <!-- Card 2: ECLSS Life Support Systems -->
        <div
          data-testid="eclss-status-card"
          class="p-5 rounded-2xl bg-space-surface border border-space-border space-y-4"
        >
          <div class="flex items-center justify-between border-b border-space-border/60 pb-3">
            <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold flex items-center gap-2">
              <Wind class="w-4 h-4" />
              ECLSS Habitat Environment
            </h3>
            <span
              data-testid="co2-status-pill"
              class="px-2.5 py-0.5 rounded text-[11px] font-mono border font-semibold"
              :class="co2Badge.color"
            >
              CO₂ {{ co2Badge.label }}
            </span>
          </div>

          <div class="space-y-3">
            <!-- Locations Pills -->
            <div>
              <div class="text-[10px] font-mono text-gray-400 mb-1">Operational Habitats</div>
              <div class="flex flex-wrap gap-1.5">
                <span
                  v-for="loc in profile.mission_locations"
                  :key="loc"
                  class="px-2 py-0.5 rounded text-[10px] font-mono bg-cyan-950/40 text-cyan-300 border border-cyan-800"
                >
                  {{ loc }}
                </span>
              </div>
            </div>

            <!-- ECLSS Atmospheric Metrics -->
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 pt-2 border-t border-space-border/40 font-mono text-xs">
              <div class="p-2 rounded-xl bg-space-bg border border-space-border/60 text-center">
                <div class="text-[10px] text-gray-400">Pressure</div>
                <div class="font-bold text-white mt-0.5">{{ profile.cabin_nominal_pressure_kpa }}</div>
                <div class="text-[9px] text-gray-500">kPa</div>
              </div>

              <div class="p-2 rounded-xl bg-space-bg border border-space-border/60 text-center">
                <div class="text-[10px] text-gray-400">Oxygen (O₂)</div>
                <div class="font-bold text-white mt-0.5">{{ profile.o2_percentage }}%</div>
                <div class="text-[9px] text-cyan-400">Nominal</div>
              </div>

              <div class="p-2 rounded-xl bg-space-bg border border-space-border/60 text-center">
                <div class="text-[10px] text-gray-400">CO₂ PP</div>
                <div class="font-bold text-white mt-0.5">{{ profile.co2_partial_pressure_mmhg }}</div>
                <div class="text-[9px] text-gray-500">mmHg</div>
              </div>

              <div class="p-2 rounded-xl bg-space-bg border border-space-border/60 text-center">
                <div class="text-[10px] text-gray-400">Cabin Temp</div>
                <div class="font-bold text-white mt-0.5">{{ profile.cabin_temperature_celsius }}°C</div>
                <div class="text-[9px] text-gray-500">{{ profile.relative_humidity_percentage }}% RH</div>
              </div>
            </div>

            <p class="text-xs text-gray-400 font-mono pt-1">
              {{ profile.eclss_description }}
            </p>
          </div>
        </div>
      </div>

      <!-- Schedule Timeline Accordion -->
      <div
        data-testid="schedule-timeline-section"
        class="rounded-2xl bg-space-surface border border-space-border overflow-hidden"
      >
        <button
          type="button"
          class="w-full p-4 flex items-center justify-between text-left hover:bg-space-surfaceLight/30 transition-colors"
          @click="isScheduleOpen = !isScheduleOpen"
        >
          <div class="flex items-center gap-2.5">
            <CalendarDays class="w-4 h-4 text-cyan-400" />
            <h3 class="text-xs font-mono uppercase tracking-wider text-white font-semibold">
              Mission Operational Schedule & MET Timeline ({{ scheduleEvents.length }})
            </h3>
          </div>
          <component :is="isScheduleOpen ? ChevronUp : ChevronDown" class="w-4 h-4 text-gray-400" />
        </button>

        <div v-if="isScheduleOpen" class="p-4 pt-0 space-y-3 border-t border-space-border/40">
          <div v-if="scheduleEvents.length > 0" class="space-y-2 mt-3">
            <div
              v-for="evt in scheduleEvents"
              :key="evt.event_id || evt.id"
              data-testid="overview-schedule-item"
              class="p-3 rounded-xl bg-space-bg border border-space-border flex flex-col sm:flex-row sm:items-center justify-between gap-2"
            >
              <div class="space-y-1">
                <div class="flex flex-wrap items-center gap-2">
                  <span class="px-2 py-0.5 rounded text-[11px] font-mono font-bold bg-cyan-950/60 border border-cyan-800 text-cyan-300">
                    MET +{{ evt.scheduled_met_hours }}h
                  </span>
                  <span class="px-2 py-0.5 rounded text-[10px] font-mono border text-gray-300 border-space-border">
                    {{ evt.event_type }}
                  </span>
                  <span class="text-sm font-semibold text-white">
                    {{ evt.title }}
                  </span>
                </div>
                <p v-if="evt.description" class="text-xs text-gray-400 font-mono">
                  {{ evt.description }}
                </p>
              </div>

              <div class="flex items-center gap-2 text-[11px] font-mono shrink-0">
                <span class="text-gray-400">{{ evt.estimated_duration_hours }}h</span>
                <span
                  v-if="evt.requires_pre_objective_screening"
                  class="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-mono bg-rose-950/40 border border-rose-800 text-rose-300"
                >
                  <HeartPulse class="w-3 h-3 text-rose-400" />
                  Pre-Screening Due
                </span>
              </div>
            </div>
          </div>

          <p v-else class="text-xs font-mono text-gray-500 py-4 text-center mt-3">
            No schedule events recorded for this mission profile.
          </p>
        </div>
      </div>

      <!-- Objectives & Tasks Accordion -->
      <div
        data-testid="tasks-accordion-section"
        class="rounded-2xl bg-space-surface border border-space-border overflow-hidden"
      >
        <button
          type="button"
          class="w-full p-4 flex items-center justify-between text-left hover:bg-space-surfaceLight/30 transition-colors"
          @click="isTasksOpen = !isTasksOpen"
        >
          <div class="flex items-center gap-2.5">
            <ListTodo class="w-4 h-4 text-cyan-400" />
            <h3 class="text-xs font-mono uppercase tracking-wider text-white font-semibold">
              Operational Tasks & Flight Objectives ({{ tasks.length }})
            </h3>
          </div>
          <component :is="isTasksOpen ? ChevronUp : ChevronDown" class="w-4 h-4 text-gray-400" />
        </button>

        <div v-if="isTasksOpen" class="p-4 pt-0 space-y-3 border-t border-space-border/40">
          <div v-if="tasks.length > 0" class="space-y-2 mt-3">
            <div
              v-for="task in tasks"
              :key="task.task_id || task.id"
              data-testid="overview-task-item"
              class="p-3 rounded-xl bg-space-bg border border-space-border flex flex-col sm:flex-row sm:items-center justify-between gap-2"
            >
              <div class="space-y-1">
                <div class="flex items-center gap-2">
                  <span class="text-xs font-mono text-gray-400">
                    {{ task.task_id }}
                  </span>
                  <span
                    class="px-2 py-0.5 rounded text-[10px] font-mono border"
                    :class="getPriorityColor(task.priority)"
                  >
                    {{ task.priority }}
                  </span>
                  <span class="text-sm font-semibold text-white">
                    {{ task.title }}
                  </span>
                </div>
                <p v-if="task.description" class="text-xs text-gray-400 font-mono">
                  {{ task.description }}
                </p>
              </div>

              <div class="flex items-center gap-3 text-[11px] font-mono text-gray-400 shrink-0">
                <span class="text-cyan-400">{{ task.estimated_duration_hours }}h</span>
                <span>Roles: {{ task.assigned_roles?.join(', ') || 'All Crew' }}</span>
              </div>
            </div>
          </div>

          <p v-else class="text-xs font-mono text-gray-500 py-4 text-center mt-3">
            No specific tasks logged for this mission profile.
          </p>
        </div>
      </div>
    </template>
  </div>
</template>
