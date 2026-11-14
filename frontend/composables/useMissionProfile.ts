import type { Ref } from "vue";
import type {
  MissionProfileResponse,
  ScheduleEventResponse,
  MissionTaskResponse
} from "~/types/missionProfile";

export const useMissionProfile = (missionId: Ref<string> | string) => {
  const { fetchApi } = useApiClient();

  const profile = ref<MissionProfileResponse | null>(null);
  const scheduleEvents = ref<ScheduleEventResponse[]>([]);
  const tasks = ref<MissionTaskResponse[]>([]);
  const pending = ref(false);
  const error = ref<string | null>(null);

  const id = computed(() => (typeof missionId === "string" ? missionId : missionId.value));

  const hasProfile = computed(() => Boolean(profile.value && !error.value));

  const formattedDuration = computed(() => {
    if (!profile.value || typeof profile.value.duration_hours !== "number") return "";
    const hours = profile.value.duration_hours;
    const d = Math.floor(hours / 24);
    const h = hours % 24;
    return h > 0 ? `${d} days, ${h} hours` : `${d} days`;
  });

  const fetchProfile = async () => {
    const currentId = id.value;
    if (!currentId) return;

    pending.value = true;
    error.value = null;

    try {
      const [profileRes, eventsRes, tasksRes] = await Promise.allSettled([
        fetchApi<MissionProfileResponse>(`/api/missions/${currentId}/profile`),
        fetchApi<ScheduleEventResponse[]>(`/api/missions/${currentId}/schedule-events`),
        fetchApi<MissionTaskResponse[]>(`/api/missions/${currentId}/tasks`)
      ]);

      if (profileRes.status === "fulfilled") {
        profile.value = profileRes.value;
      } else {
        // 404 or legacy mission without profile
        profile.value = null;
      }

      if (eventsRes.status === "fulfilled") {
        scheduleEvents.value = eventsRes.value || [];
      } else {
        scheduleEvents.value = [];
      }

      if (tasksRes.status === "fulfilled") {
        tasks.value = tasksRes.value || [];
      } else {
        tasks.value = [];
      }
    } catch (err: any) {
      error.value = err?.message || "Failed to load mission profile";
      profile.value = null;
    } finally {
      pending.value = false;
    }
  };

  return {
    profile,
    scheduleEvents,
    tasks,
    pending,
    error,
    formattedDuration,
    hasProfile,
    fetchProfile,
    refresh: fetchProfile
  };
};
