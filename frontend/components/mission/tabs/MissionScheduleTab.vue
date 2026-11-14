<script setup lang="ts">
import {
  CalendarDays,
  Plus,
  Trash2,
  Clock,
  HeartPulse,
  AlertTriangle,
  Activity,
  Layers
} from "lucide-vue-next";
import { useMissionCreationStore } from "~/stores/missionCreation";
import type {
  ScheduleEventForm,
  ScheduleEventType,
  ScheduleEventRiskLevel
} from "~/types/missionProfile";

const store = useMissionCreationStore();

const eventTypes: { label: string; value: ScheduleEventType }[] = [
  { label: "Extravehicular Activity (EVA)", value: "EVA" },
  { label: "Docking & Ingress", value: "DOCKING" },
  { label: "Orbital Maneuver / Burn", value: "ORBITAL_MANEUVER" },
  { label: "Habitation Maintenance", value: "HABITATION_MAINTENANCE" },
  { label: "Research Experiment", value: "RESEARCH_EXPERIMENT" },
  { label: "Crew Rest Cycle", value: "CREW_REST_CYCLE" }
];

const riskLevels: ScheduleEventRiskLevel[] = ["ROUTINE", "ELEVATED", "HAZARDOUS"];

const newEvent = reactive<ScheduleEventForm>({
  event_id: `EVT-${String(store.draft.schedule_events.length + 1).padStart(2, "0")}`,
  title: "",
  description: "",
  event_type: "EVA",
  severity_risk_level: "ELEVATED",
  scheduled_met_hours: 48,
  estimated_duration_hours: 6.0,
  requires_pre_objective_screening: true,
  pre_screening_lead_time_hours: 24.0
});

const isAdding = ref(false);

// Sorted chronological events
const sortedEvents = computed(() => {
  return [...store.draft.schedule_events].sort(
    (a, b) => Number(a.scheduled_met_hours) - Number(b.scheduled_met_hours)
  );
});

const isMetOutOfRange = computed(() => {
  const missionHours = Number(store.draft.duration_hours) || 0;
  return Number(newEvent.scheduled_met_hours) > missionHours;
});

const calculatedScreeningMET = computed(() => {
  const met = Number(newEvent.scheduled_met_hours) || 0;
  const lead = Number(newEvent.pre_screening_lead_time_hours) || 0;
  return Math.max(0, met - lead);
});

const addEvent = () => {
  if (!newEvent.title.trim()) return;

  store.draft.schedule_events.push({
    event_id: newEvent.event_id.trim() || `EVT-${String(store.draft.schedule_events.length + 1).padStart(2, "0")}`,
    title: newEvent.title.trim(),
    description: newEvent.description?.trim() || undefined,
    event_type: newEvent.event_type,
    severity_risk_level: newEvent.severity_risk_level,
    scheduled_met_hours: Number(newEvent.scheduled_met_hours) || 0,
    estimated_duration_hours: Number(newEvent.estimated_duration_hours) || 1,
    requires_pre_objective_screening: Boolean(newEvent.requires_pre_objective_screening),
    pre_screening_lead_time_hours: Number(newEvent.pre_screening_lead_time_hours) || 24.0
  });

  // Sort in place
  store.draft.schedule_events.sort(
    (a, b) => Number(a.scheduled_met_hours) - Number(b.scheduled_met_hours)
  );

  // Reset form
  newEvent.event_id = `EVT-${String(store.draft.schedule_events.length + 1).padStart(2, "0")}`;
  newEvent.title = "";
  newEvent.description = "";
  newEvent.event_type = "EVA";
  newEvent.severity_risk_level = "ELEVATED";
  newEvent.scheduled_met_hours = 48;
  newEvent.estimated_duration_hours = 6.0;
  newEvent.requires_pre_objective_screening = true;
  newEvent.pre_screening_lead_time_hours = 24.0;
  isAdding.value = false;
};

const removeEvent = (eventId: string) => {
  const idx = store.draft.schedule_events.findIndex((e) => e.event_id === eventId);
  if (idx > -1) {
    store.draft.schedule_events.splice(idx, 1);
  }
};

const getEventTypeBadgeColor = (type: ScheduleEventType) => {
  switch (type) {
    case "EVA":
      return "text-cyan-400 bg-cyan-950/40 border-cyan-800";
    case "DOCKING":
      return "text-purple-400 bg-purple-950/40 border-purple-800";
    case "ORBITAL_MANEUVER":
      return "text-rose-400 bg-rose-950/40 border-rose-800";
    case "HABITATION_MAINTENANCE":
      return "text-blue-400 bg-blue-950/40 border-blue-800";
    case "RESEARCH_EXPERIMENT":
      return "text-emerald-400 bg-emerald-950/40 border-emerald-800";
    case "CREW_REST_CYCLE":
    default:
      return "text-gray-400 bg-gray-900 border-gray-700";
  }
};

const getRiskColor = (risk: ScheduleEventRiskLevel) => {
  switch (risk) {
    case "HAZARDOUS":
      return "text-rose-400 bg-rose-500/10 border-rose-500/30";
    case "ELEVATED":
      return "text-amber-400 bg-amber-500/10 border-amber-500/30";
    case "ROUTINE":
    default:
      return "text-emerald-400 bg-emerald-500/10 border-emerald-500/30";
  }
};
</script>

<template>
  <div class="space-y-6">
    <!-- Header & Action -->
    <div class="flex items-center justify-between">
      <div>
        <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold flex items-center gap-2">
          <CalendarDays class="w-4 h-4" />
          Mission Schedule & MET Timeline ({{ store.draft.schedule_events.length }})
        </h3>
        <p class="text-[11px] font-mono text-gray-400">
          Chronological flight milestones mapped against Mission Elapsed Time (MET)
        </p>
      </div>

      <button
        type="button"
        data-testid="add-event-trigger-btn"
        class="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white transition-all shadow-md font-mono"
        @click="isAdding = !isAdding"
      >
        <Plus class="w-3.5 h-3.5" />
        <span>{{ isAdding ? 'Cancel' : 'New Event' }}</span>
      </button>
    </div>

    <!-- Inline Add Event Card -->
    <div
      v-if="isAdding"
      data-testid="add-event-panel"
      class="p-4 rounded-xl bg-space-surfaceLight/80 border border-cyan-800/50 space-y-4"
    >
      <h4 class="text-xs font-mono font-bold text-white uppercase tracking-wider">
        Add Timeline Event
      </h4>

      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div>
          <label class="block text-xs font-mono text-gray-400 mb-1">
            Event ID
          </label>
          <input
            v-model="newEvent.event_id"
            data-testid="event-id-input"
            type="text"
            class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
          />
        </div>

        <div>
          <label class="block text-xs font-mono text-gray-400 mb-1">
            Event Type <span class="text-rose-400">*</span>
          </label>
          <select
            v-model="newEvent.event_type"
            data-testid="event-type-select"
            class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white focus:outline-none focus:border-cyan-500"
          >
            <option v-for="t in eventTypes" :key="t.value" :value="t.value">
              {{ t.label }}
            </option>
          </select>
        </div>

        <div>
          <label class="block text-xs font-mono text-gray-400 mb-1">
            Risk Classification
          </label>
          <select
            v-model="newEvent.severity_risk_level"
            data-testid="event-risk-select"
            class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white focus:outline-none focus:border-cyan-500"
          >
            <option v-for="r in riskLevels" :key="r" :value="r">
              {{ r }}
            </option>
          </select>
        </div>
      </div>

      <div>
        <label class="block text-xs font-mono text-gray-400 mb-1">
          Event Title <span class="text-rose-400">*</span>
        </label>
        <input
          v-model="newEvent.title"
          data-testid="event-title-input"
          type="text"
          placeholder="e.g. EVA-1 Lunar Geologic Survey"
          class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
        />
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <!-- Scheduled MET Hours -->
        <div>
          <div class="flex items-center justify-between mb-1">
            <label class="block text-xs font-mono text-gray-400">
              Scheduled MET (Hours) <span class="text-rose-400">*</span>
            </label>
            <span class="text-[10px] font-mono text-gray-500">
              Max: {{ store.draft.duration_hours }}h
            </span>
          </div>
          <div class="relative">
            <input
              v-model.number="newEvent.scheduled_met_hours"
              data-testid="event-met-input"
              type="number"
              min="0"
              :max="store.draft.duration_hours"
              class="w-full px-3 py-2 bg-space-bg border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none"
              :class="isMetOutOfRange ? 'border-rose-500 focus:border-rose-500' : 'border-space-border focus:border-cyan-500'"
            />
            <span class="absolute right-3 top-2 text-xs font-mono text-gray-500">MET +hrs</span>
          </div>
          <p
            v-if="isMetOutOfRange"
            data-testid="met-error-msg"
            class="text-[10px] text-rose-400 font-mono mt-1 flex items-center gap-1"
          >
            <AlertTriangle class="w-3 h-3" />
            Scheduled MET ({{ newEvent.scheduled_met_hours }}h) cannot exceed mission duration ({{ store.draft.duration_hours }}h).
          </p>
        </div>

        <!-- Duration Hours -->
        <div>
          <label class="block text-xs font-mono text-gray-400 mb-1">
            Duration (Hours)
          </label>
          <div class="relative">
            <input
              v-model.number="newEvent.estimated_duration_hours"
              data-testid="event-duration-input"
              type="number"
              step="0.5"
              min="0.5"
              class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
            />
            <span class="absolute right-3 top-2 text-xs font-mono text-gray-500">hrs</span>
          </div>
        </div>
      </div>

      <!-- Health Screening Integration Box -->
      <div class="p-3.5 rounded-xl bg-space-bg border border-space-border space-y-3">
        <div class="flex items-center justify-between">
          <label class="text-xs font-mono font-semibold text-white flex items-center gap-2 cursor-pointer">
            <input
              v-model="newEvent.requires_pre_objective_screening"
              data-testid="screening-toggle"
              type="checkbox"
              class="rounded bg-space-surface border-space-border text-cyan-500 focus:ring-cyan-500 h-4 w-4"
            />
            <HeartPulse class="w-4 h-4 text-rose-400" />
            <span>Requires Pre-Objective Health Screening Clearance</span>
          </label>
        </div>

        <div v-if="newEvent.requires_pre_objective_screening" class="space-y-3 pt-2 border-t border-space-border">
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label class="block text-xs font-mono text-gray-400 mb-1">
                Screening Lead-Time (Hours prior)
              </label>
              <div class="relative">
                <input
                  v-model.number="newEvent.pre_screening_lead_time_hours"
                  data-testid="screening-lead-time-input"
                  type="number"
                  min="1"
                  max="72"
                  class="w-full px-3 py-2 bg-space-surface border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
                />
                <span class="absolute right-3 top-2 text-xs font-mono text-gray-500">hours before</span>
              </div>
            </div>

            <!-- Quick Lead Time Chips -->
            <div class="flex items-end gap-1.5 pb-1">
              <button
                v-for="lead in [6, 12, 24, 48]"
                :key="lead"
                type="button"
                data-testid="lead-time-chip"
                class="px-2.5 py-1.5 rounded text-[11px] font-mono border transition-all"
                :class="
                  newEvent.pre_screening_lead_time_hours === lead
                    ? 'bg-cyan-500/20 border-cyan-400 text-cyan-300 font-bold'
                    : 'bg-space-surface border-space-border text-gray-400 hover:text-white'
                "
                @click="newEvent.pre_screening_lead_time_hours = lead"
              >
                {{ lead }}h
              </button>
            </div>
          </div>

          <div class="p-2.5 rounded-lg bg-cyan-950/30 border border-cyan-800/40 text-cyan-300 text-[11px] font-mono flex items-start gap-2">
            <HeartPulse class="w-3.5 h-3.5 text-rose-400 shrink-0 mt-0.5" />
            <span>
              Assigned crew will receive health clearance check notifications starting at <strong>MET +{{ calculatedScreeningMET }}h</strong> ({{ newEvent.pre_screening_lead_time_hours }}h prior to {{ newEvent.title || 'event' }}).
            </span>
          </div>
        </div>
      </div>

      <div class="flex justify-end gap-2 pt-2 border-t border-space-border">
        <button
          type="button"
          class="px-3 py-1.5 text-xs font-mono text-gray-400 hover:text-white"
          @click="isAdding = false"
        >
          Cancel
        </button>
        <button
          type="button"
          data-testid="event-confirm-add-btn"
          class="px-4 py-1.5 text-xs font-mono font-semibold bg-cyan-600 hover:bg-cyan-500 text-white rounded-lg transition-colors disabled:opacity-50"
          :disabled="!newEvent.title.trim() || isMetOutOfRange"
          @click="addEvent"
        >
          Add to Timeline
        </button>
      </div>
    </div>

    <!-- Chronological Timeline Items -->
    <div v-if="sortedEvents.length > 0" class="space-y-3">
      <div
        v-for="evt in sortedEvents"
        :key="evt.event_id"
        data-testid="schedule-event-item"
        class="p-4 rounded-xl bg-space-surface border border-space-border flex flex-col md:flex-row md:items-center justify-between gap-3 hover:border-space-border/80 transition-colors"
      >
        <div class="space-y-1.5">
          <div class="flex flex-wrap items-center gap-2">
            <span class="px-2 py-0.5 rounded text-xs font-mono font-bold bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
              MET +{{ evt.scheduled_met_hours }}h
            </span>
            <span
              class="px-2 py-0.5 rounded text-[10px] font-mono border"
              :class="getEventTypeBadgeColor(evt.event_type)"
            >
              {{ evt.event_type }}
            </span>
            <span
              class="px-2 py-0.5 rounded text-[10px] font-mono border"
              :class="getRiskColor(evt.severity_risk_level)"
            >
              {{ evt.severity_risk_level }}
            </span>
            <span class="text-sm font-semibold text-white">
              {{ evt.title }}
            </span>
          </div>

          <p v-if="evt.description" class="text-xs text-gray-400 font-mono">
            {{ evt.description }}
          </p>

          <div class="flex flex-wrap items-center gap-2 text-[11px] font-mono text-gray-400">
            <span class="flex items-center gap-1 text-cyan-400">
              <Clock class="w-3 h-3" /> {{ evt.estimated_duration_hours }}h duration
            </span>

            <span
              v-if="evt.requires_pre_objective_screening"
              class="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-mono bg-rose-950/40 border border-rose-800 text-rose-300"
            >
              <HeartPulse class="w-3 h-3 text-rose-400" />
              Medical Screening Required (Lead: {{ evt.pre_screening_lead_time_hours }}h)
            </span>
          </div>
        </div>

        <!-- Delete Control -->
        <button
          type="button"
          data-testid="delete-event-btn"
          class="p-1.5 rounded-lg border border-rose-900/50 bg-rose-950/20 text-rose-400 hover:bg-rose-900/40 shrink-0 self-end md:self-center"
          title="Delete Event"
          @click="removeEvent(evt.event_id)"
        >
          <Trash2 class="w-3.5 h-3.5" />
        </button>
      </div>
    </div>

    <!-- Empty State -->
    <div
      v-else-if="!isAdding"
      class="text-center py-10 rounded-xl bg-space-surface/50 border border-dashed border-space-border p-6"
    >
      <CalendarDays class="w-10 h-10 text-gray-600 mx-auto mb-2" />
      <h4 class="text-xs font-mono font-semibold text-gray-300">No Schedule Events Configured</h4>
      <p class="text-[11px] font-mono text-gray-500 max-w-sm mx-auto mt-1 mb-3">
        Map EVAs, maneuvers, dockings, and experiments to automated pre-objective health screenings.
      </p>
      <button
        type="button"
        class="inline-flex items-center gap-1 px-3 py-1.5 text-xs font-mono font-semibold rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white transition-all"
        @click="isAdding = true"
      >
        <Plus class="w-3.5 h-3.5" />
        <span>Add First Event</span>
      </button>
    </div>
  </div>
</template>
