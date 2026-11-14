import { defineStore } from "pinia";
import type {
  MissionCreationPayload,
  MissionDetail,
  SpaceEnvironmentForm,
  ECLSSProfileForm
} from "~/types/missionProfile";

const defaultSpaceEnvironment = (): SpaceEnvironmentForm => ({
  surface_location_lat: -89.9,
  surface_location_lon: 0.0,
  surface_location_name: "Shackleton Crater Rim",
  surface_temperature_kelvin: 220.0,
  temperature_gradient_k_per_hr: 5.0,
  micrometeoroid_flux: 0.05,
  dust_particulate_index: 45.0,
  cosmic_radiation_gcr_msv_day: 1.2,
  gravity_profile_g: 0.166
});

const defaultECLSS = (): ECLSSProfileForm => ({
  eclss_description: "Standard Exploration Atmosphere with Sabatier CO2 scrubbers.",
  mission_locations: ["LUNAR_SURFACE"],
  cabin_nominal_pressure_kpa: 101.3,
  o2_percentage: 21.0,
  co2_partial_pressure_mmhg: 2.5,
  cabin_temperature_celsius: 21.0,
  relative_humidity_percentage: 45.0
});

export const useMissionCreationStore = defineStore("missionCreation", () => {
  const { fetchApi } = useApiClient();

  const currentTab = ref(0);
  const isSubmitting = ref(false);
  const errors = ref<Record<string, string[]>>({});

  const days = ref<number>(14);
  const remainingHours = ref<number>(0);

  const totalDurationHours = computed({
    get: () => (Number(days.value) || 0) * 24 + (Number(remainingHours.value) || 0),
    set: (val: number) => {
      const positiveVal = Math.max(0, Number(val) || 0);
      days.value = Math.floor(positiveVal / 24);
      remainingHours.value = positiveVal % 24;
    }
  });

  const draft = reactive<MissionCreationPayload>({
    name: "",
    phase: "LUNAR_SURFACE",
    duration_hours: 336,
    comm_delay_sec: 0,
    space_environment: defaultSpaceEnvironment(),
    tasks: [],
    schedule_events: [],
    eclss: defaultECLSS()
  });

  watch(
    totalDurationHours,
    (newHours) => {
      draft.duration_hours = newHours;
    },
    { immediate: true, flush: "sync" }
  );

  function setDuration(newDays: number, newHours: number) {
    days.value = Math.max(0, Math.floor(newDays || 0));
    remainingHours.value = Math.max(0, Math.min(23, Math.floor(newHours || 0)));
    draft.duration_hours = totalDurationHours.value;
  }

  function setTotalHours(total: number) {
    totalDurationHours.value = total;
    draft.duration_hours = totalDurationHours.value;
  }

  function resetDraft() {
    currentTab.value = 0;
    errors.value = {};
    days.value = 14;
    remainingHours.value = 0;
    draft.name = "";
    draft.phase = "LUNAR_SURFACE";
    draft.duration_hours = 336;
    draft.comm_delay_sec = 0;
    draft.space_environment = defaultSpaceEnvironment();
    draft.tasks = [];
    draft.schedule_events = [];
    draft.eclss = defaultECLSS();
  }

  function validateTab(tabIndex: number): boolean {
    const tabErrors: string[] = [];

    if (tabIndex === 0) {
      // Space Environment
      if (!draft.space_environment?.surface_location_name?.trim()) {
        tabErrors.push("Surface location name is required.");
      }
      if (
        draft.space_environment &&
        (draft.space_environment.surface_temperature_kelvin <= 0 ||
          isNaN(draft.space_environment.surface_temperature_kelvin))
      ) {
        tabErrors.push("Surface temperature must be greater than 0 Kelvin.");
      }
      if (
        draft.space_environment &&
        (draft.space_environment.dust_particulate_index < 0 ||
          draft.space_environment.dust_particulate_index > 100)
      ) {
        tabErrors.push("Dust particulate index must be between 0 and 100.");
      }
      if (
        draft.space_environment &&
        (draft.space_environment.gravity_profile_g < 0 ||
          draft.space_environment.gravity_profile_g > 2.0)
      ) {
        tabErrors.push("Gravity profile must be between 0.0g and 2.0g.");
      }
    } else if (tabIndex === 1) {
      // Duration & Mission Basics
      if (!draft.name?.trim()) {
        tabErrors.push("Mission name is required.");
      } else if (draft.name.trim().length < 2) {
        tabErrors.push("Mission name must be at least 2 characters.");
      }
      if (draft.duration_hours < 1 || draft.duration_hours > 87600) {
        tabErrors.push("Duration must be between 1 and 87,600 hours.");
      }
      if (draft.comm_delay_sec < 0) {
        tabErrors.push("Communication delay cannot be negative.");
      }
    } else if (tabIndex === 2) {
      // Tasks validation (optional tasks, but if present must be valid)
      for (const [idx, task] of draft.tasks.entries()) {
        if (!task.title?.trim()) {
          tabErrors.push(`Task #${idx + 1}: Title is required.`);
        }
        if (task.estimated_duration_hours <= 0) {
          tabErrors.push(`Task #${idx + 1}: Duration must be greater than 0.`);
        }
      }
    } else if (tabIndex === 3) {
      // Schedule Events validation
      for (const [idx, evt] of draft.schedule_events.entries()) {
        if (!evt.title?.trim()) {
          tabErrors.push(`Event #${idx + 1}: Title is required.`);
        }
        if (evt.scheduled_met_hours > draft.duration_hours) {
          tabErrors.push(
            `Event #${idx + 1} (${evt.title || "Untitled"}): Scheduled MET (${evt.scheduled_met_hours}h) exceeds mission duration (${draft.duration_hours}h).`
          );
        }
        if (evt.estimated_duration_hours <= 0) {
          tabErrors.push(`Event #${idx + 1}: Duration must be greater than 0.`);
        }
      }
    } else if (tabIndex === 4) {
      // ECLSS Configuration
      if (!draft.eclss?.eclss_description?.trim() || draft.eclss.eclss_description.trim().length < 5) {
        tabErrors.push("ECLSS description must be at least 5 characters.");
      }
      if (!draft.eclss?.mission_locations?.length) {
        tabErrors.push("Select at least one mission location for ECLSS deployment.");
      }
      if (draft.eclss && draft.eclss.cabin_nominal_pressure_kpa <= 0) {
        tabErrors.push("Cabin nominal pressure must be greater than 0 kPa.");
      }
      if (draft.eclss && (draft.eclss.o2_percentage < 10 || draft.eclss.o2_percentage > 100)) {
        tabErrors.push("Oxygen percentage must be between 10% and 100%.");
      }
      if (draft.eclss && draft.eclss.co2_partial_pressure_mmhg < 0) {
        tabErrors.push("CO2 partial pressure cannot be negative.");
      }
    }

    if (tabErrors.length > 0) {
      errors.value[`tab_${tabIndex}`] = tabErrors;
      return false;
    } else {
      delete errors.value[`tab_${tabIndex}`];
      return true;
    }
  }

  function validateAllTabs(): boolean {
    errors.value = {};
    let allValid = true;
    let firstInvalidTab = -1;

    for (let i = 0; i < 5; i++) {
      const isValid = validateTab(i);
      if (!isValid) {
        allValid = false;
        if (firstInvalidTab === -1) {
          firstInvalidTab = i;
        }
      }
    }

    if (!allValid && firstInvalidTab !== -1) {
      currentTab.value = firstInvalidTab;
    }

    return allValid;
  }

  async function submitMission(): Promise<MissionDetail> {
    if (!validateAllTabs()) {
      throw new Error("Please correct validation errors before submitting.");
    }

    isSubmitting.value = true;
    try {
      const payload: MissionCreationPayload = {
        name: draft.name.trim(),
        phase: draft.phase,
        duration_hours: Number(draft.duration_hours),
        comm_delay_sec: Number(draft.comm_delay_sec) || 0,
        space_environment: draft.space_environment ? { ...draft.space_environment } : undefined,
        tasks: draft.tasks.map((t, idx) => ({
          ...t,
          order_index: idx,
          estimated_duration_hours: Number(t.estimated_duration_hours)
        })),
        schedule_events: draft.schedule_events.map((e) => ({
          ...e,
          scheduled_met_hours: Number(e.scheduled_met_hours),
          estimated_duration_hours: Number(e.estimated_duration_hours),
          pre_screening_lead_time_hours: Number(e.pre_screening_lead_time_hours)
        })),
        eclss: draft.eclss ? { ...draft.eclss } : undefined
      };

      const result = await fetchApi<MissionDetail>("/api/missions", {
        method: "POST",
        body: payload
      });

      return result;
    } finally {
      isSubmitting.value = false;
    }
  }

  return {
    currentTab,
    isSubmitting,
    errors,
    days,
    remainingHours,
    totalDurationHours,
    draft,
    setDuration,
    setTotalHours,
    resetDraft,
    validateTab,
    validateAllTabs,
    submitMission
  };
});
