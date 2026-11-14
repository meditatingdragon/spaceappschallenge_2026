<script setup lang="ts">
import {
  Rocket,
  Users,
  Clock,
  Radio,
  ArrowLeft,
  Plus,
  ShieldCheck,
  UserCheck
} from "lucide-vue-next";
import { useRosterStore } from "~/stores/rosterStore";
import { useMissionProfile } from "~/composables/useMissionProfile";
import CrewCard from "~/components/crew/CrewCard.vue";
import CreateCrewModal from "~/components/crew/CreateCrewModal.vue";
import MissionProfileOverview from "~/components/mission/MissionProfileOverview.vue";
import PreScreeningAlertBanner from "~/components/mission/PreScreeningAlertBanner.vue";

const route = useRoute();
const missionId = computed(() => route.params.id as string);
const rosterStore = useRosterStore();
const { profile, scheduleEvents, tasks, formattedDuration, hasProfile, fetchProfile } = useMissionProfile(missionId);

const isCreateCrewModalOpen = ref(false);

onMounted(async () => {
  await Promise.all([
    rosterStore.fetchMissionById(missionId.value),
    rosterStore.fetchCrews(missionId.value),
    rosterStore.fetchMembers(),
    fetchProfile()
  ]);
});

const mission = computed(() => rosterStore.activeMission);

const assignedCrews = computed(() => {
  return rosterStore.crews.filter((c) => c.mission_id === missionId.value);
});
</script>

<template>
  <div class="space-y-6">
    <!-- Back breadcrumb -->
    <div class="flex items-center gap-2 text-xs font-mono text-gray-400">
      <NuxtLink to="/missions" class="hover:text-cyan-400 flex items-center gap-1 transition-colors">
        <ArrowLeft class="w-3.5 h-3.5" /> Missions
      </NuxtLink>
      <span>/</span>
      <span class="text-gray-200">{{ mission?.name || 'Mission Detail' }}</span>
    </div>

    <!-- Pre-Screening Medical Clearance Alert Banner -->
    <PreScreeningAlertBanner
      :mission-id="missionId"
      :schedule-events="scheduleEvents"
    />

    <!-- Mission Hero Header -->
    <div v-if="mission" class="p-6 bg-gradient-to-r from-space-surface via-space-surface to-space-surfaceLight border border-space-border rounded-2xl shadow-xl flex flex-col md:flex-row md:items-center justify-between gap-6">
      <div class="space-y-2">
        <div class="flex items-center gap-3">
          <div class="p-2.5 rounded-xl bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
            <Rocket class="w-7 h-7" />
          </div>
          <div>
            <h1 class="text-2xl font-bold text-white tracking-tight">
              {{ mission.name }}
            </h1>
            <span class="text-xs font-mono text-cyan-400">
              Phase: {{ mission.phase }} • Status: {{ mission.status }}
            </span>
          </div>
        </div>
      </div>

      <!-- Quick Metrics -->
      <div class="grid grid-cols-3 gap-3 font-mono text-xs text-center">
        <div class="p-3 rounded-xl bg-space-bg/80 border border-space-border/60">
          <Clock class="w-4 h-4 text-cyan-400 mx-auto mb-1" />
          <div class="text-[10px] text-gray-400">Duration</div>
          <div class="font-bold text-white">{{ formattedDuration || `${mission.duration_days}d` }}</div>
          <div v-if="profile?.duration_hours" class="text-[9px] text-gray-500">({{ profile.duration_hours }}h total)</div>
        </div>
        <div class="p-3 rounded-xl bg-space-bg/80 border border-space-border/60">
          <Radio class="w-4 h-4 text-amber-400 mx-auto mb-1" />
          <div class="text-[10px] text-gray-400">Comm Delay</div>
          <div class="font-bold text-white">{{ mission.comm_delay_sec }}s</div>
        </div>
        <div class="p-3 rounded-xl bg-space-bg/80 border border-space-border/60">
          <Users class="w-4 h-4 text-emerald-400 mx-auto mb-1" />
          <div class="text-[10px] text-gray-400">Assigned Crews</div>
          <div class="font-bold text-white">{{ assignedCrews.length }}</div>
        </div>
      </div>
    </div>

    <!-- Mission Profile Operational Overview -->
    <MissionProfileOverview
      :profile="profile"
      :schedule-events="scheduleEvents"
      :tasks="tasks"
      :formatted-duration="formattedDuration"
    />

    <!-- Assigned Crews Section -->
    <div class="space-y-4">
      <div class="flex items-center justify-between">
        <div>
          <h2 class="text-lg font-bold text-white flex items-center gap-2">
            <ShieldCheck class="w-5 h-5 text-cyan-400" />
            Assigned Mission Crews
          </h2>
          <p class="text-xs text-gray-400 font-mono">
            Crews operationalized under {{ mission?.name }}
          </p>
        </div>

        <button
          type="button"
          class="inline-flex items-center gap-2 px-3 py-1.5 text-xs font-semibold rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white transition-all shadow-md"
          @click="isCreateCrewModalOpen = true"
        >
          <Plus class="w-3.5 h-3.5" />
          <span>Assign Crew</span>
        </button>
      </div>

      <!-- Crews Grid -->
      <div v-if="assignedCrews.length > 0" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        <CrewCard
          v-for="crew in assignedCrews"
          :key="crew.id"
          :crew="crew"
        />
      </div>

      <div
        v-else
        class="text-center py-12 bg-space-surface/40 border border-dashed border-space-border rounded-xl p-6"
      >
        <Users class="w-10 h-10 text-gray-600 mx-auto mb-2" />
        <h4 class="text-sm font-semibold text-gray-300">No Crews Assigned to this Mission</h4>
        <p class="text-xs text-gray-500 max-w-sm mx-auto mt-1 mb-4">
          Assign an expedition crew to deploy astronaut personnel under this mission campaign.
        </p>
        <button
          type="button"
          class="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white transition-all"
          @click="isCreateCrewModalOpen = true"
        >
          <Plus class="w-3.5 h-3.5" />
          <span>Assign Crew to Mission</span>
        </button>
      </div>
    </div>

    <!-- Modal for Creating/Assigning Crew -->
    <CreateCrewModal
      :is-open="isCreateCrewModalOpen"
      @close="isCreateCrewModalOpen = false"
      @created="rosterStore.fetchCrews(missionId)"
    />
  </div>
</template>
