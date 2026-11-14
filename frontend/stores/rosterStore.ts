import { defineStore } from "pinia";
import type {
  Mission,
  Crew,
  CrewMember,
  MissionCreate,
  CrewCreate,
  CrewMemberCreate
} from "~/types/roster";

export const useRosterStore = defineStore("roster", () => {
  const { fetchApi } = useApiClient();

  const missions = ref<Mission[]>([]);
  const crews = ref<Crew[]>([]);
  const members = ref<CrewMember[]>([]);
  const activeMission = ref<Mission | null>(null);
  const isLoading = ref(false);
  const error = ref<string | null>(null);

  const fetchMissions = async () => {
    isLoading.value = true;
    error.value = null;
    try {
      missions.value = await fetchApi<Mission[]>("/api/missions");
      if (!activeMission.value && missions.value.length > 0) {
        activeMission.value = missions.value[0];
      }
    } catch (err: any) {
      error.value = err.message || "Failed to load missions";
    } finally {
      isLoading.value = false;
    }
  };

  const fetchMissionById = async (id: string) => {
    isLoading.value = true;
    error.value = null;
    try {
      const mission = await fetchApi<Mission>(`/api/missions/${id}`);
      activeMission.value = mission;
      return mission;
    } catch (err: any) {
      error.value = err.message || `Failed to load mission ${id}`;
      throw err;
    } finally {
      isLoading.value = false;
    }
  };

  const fetchCrews = async (missionId?: string) => {
    isLoading.value = true;
    error.value = null;
    try {
      const url = missionId ? `/api/crews?mission_id=${missionId}` : "/api/crews";
      crews.value = await fetchApi<Crew[]>(url);
    } catch (err: any) {
      error.value = err.message || "Failed to load crews";
    } finally {
      isLoading.value = false;
    }
  };

  const fetchMembers = async (crewId?: string) => {
    isLoading.value = true;
    error.value = null;
    try {
      const url = crewId ? `/api/crew-members?crew_id=${crewId}` : "/api/crew-members";
      members.value = await fetchApi<CrewMember[]>(url);
    } catch (err: any) {
      error.value = err.message || "Failed to load crew members";
    } finally {
      isLoading.value = false;
    }
  };

  const createMission = async (payload: MissionCreate) => {
    isLoading.value = true;
    error.value = null;
    try {
      const newMission = await fetchApi<Mission>("/api/missions", {
        method: "POST",
        body: payload
      });
      missions.value.unshift(newMission);
      if (!activeMission.value) {
        activeMission.value = newMission;
      }
      return newMission;
    } catch (err: any) {
      error.value = err.message || "Failed to create mission";
      throw err;
    } finally {
      isLoading.value = false;
    }
  };

  const createCrew = async (payload: CrewCreate) => {
    isLoading.value = true;
    error.value = null;
    try {
      const newCrew = await fetchApi<Crew>("/api/crews", {
        method: "POST",
        body: payload
      });
      crews.value.unshift(newCrew);
      return newCrew;
    } catch (err: any) {
      error.value = err.message || "Failed to create crew";
      throw err;
    } finally {
      isLoading.value = false;
    }
  };

  const assignCrewToMission = async (crewId: string, missionId: string) => {
    isLoading.value = true;
    error.value = null;
    try {
      const updatedCrew = await fetchApi<Crew>(`/api/crews/${crewId}/mission/${missionId}`, {
        method: "PUT"
      });
      const idx = crews.value.findIndex(c => c.id === crewId);
      if (idx !== -1) {
        crews.value[idx] = updatedCrew;
      }
      return updatedCrew;
    } catch (err: any) {
      error.value = err.message || "Failed to assign crew to mission";
      throw err;
    } finally {
      isLoading.value = false;
    }
  };

  const createCrewMember = async (payload: CrewMemberCreate) => {
    isLoading.value = true;
    error.value = null;
    try {
      const newMember = await fetchApi<CrewMember>("/api/crew-members", {
        method: "POST",
        body: payload
      });
      members.value.unshift(newMember);
      return newMember;
    } catch (err: any) {
      error.value = err.message || "Failed to create crew member";
      throw err;
    } finally {
      isLoading.value = false;
    }
  };

  const assignMemberToCrew = async (memberId: string, crewId: string) => {
    isLoading.value = true;
    error.value = null;
    try {
      const updatedMember = await fetchApi<CrewMember>(`/api/crew-members/${memberId}/crew/${crewId}`, {
        method: "PUT"
      });
      const idx = members.value.findIndex(m => m.id === memberId);
      if (idx !== -1) {
        members.value[idx] = updatedMember;
      }
      return updatedMember;
    } catch (err: any) {
      error.value = err.message || "Failed to assign crew member to crew";
      throw err;
    } finally {
      isLoading.value = false;
    }
  };

  return {
    missions,
    crews,
    members,
    activeMission,
    isLoading,
    error,
    fetchMissions,
    fetchMissionById,
    fetchCrews,
    fetchMembers,
    createMission,
    createCrew,
    assignCrewToMission,
    createCrewMember,
    assignMemberToCrew
  };
});
