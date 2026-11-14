<script setup lang="ts">
import { Users, Plus, RefreshCw } from "lucide-vue-next";
import { useRosterStore } from "~/stores/rosterStore";
import CrewCard from "~/components/crew/CrewCard.vue";
import CreateCrewModal from "~/components/crew/CreateCrewModal.vue";

const rosterStore = useRosterStore();
const isCreateCrewModalOpen = ref(false);

onMounted(async () => {
  await Promise.all([
    rosterStore.fetchMissions(),
    rosterStore.fetchCrews(),
    rosterStore.fetchMembers()
  ]);
});
</script>

<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-space-border">
      <div>
        <h1 class="text-2xl font-bold tracking-tight text-white flex items-center gap-2.5">
          <Users class="w-6 h-6 text-cyan-400" />
          Flight Crews Roster
        </h1>
        <p class="text-xs font-mono text-gray-400 mt-1">
          Spaceflight crews, mission assignments, and operational rosters
        </p>
      </div>

      <div class="flex items-center gap-3">
        <button
          type="button"
          class="p-2 text-gray-400 hover:text-white rounded-lg hover:bg-space-surfaceLight transition-colors"
          title="Refresh Crews"
          @click="rosterStore.fetchCrews()"
        >
          <RefreshCw class="w-4 h-4" :class="{ 'animate-spin': rosterStore.isLoading }" />
        </button>

        <button
          type="button"
          class="inline-flex items-center gap-2 px-3.5 py-2 text-xs font-semibold rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white shadow-lg shadow-cyan-600/20 transition-all"
          @click="isCreateCrewModalOpen = true"
        >
          <Plus class="w-4 h-4" />
          <span>New Crew</span>
        </button>
      </div>
    </div>

    <!-- Crews Grid -->
    <div v-if="rosterStore.crews.length > 0" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
      <CrewCard
        v-for="crew in rosterStore.crews"
        :key="crew.id"
        :crew="crew"
      />
    </div>

    <!-- Empty State -->
    <div
      v-else-if="!rosterStore.isLoading"
      class="text-center py-16 bg-space-surface/50 border border-dashed border-space-border rounded-2xl p-8"
    >
      <Users class="w-12 h-12 text-gray-600 mx-auto mb-3" />
      <h3 class="text-base font-semibold text-gray-300">No Crews Registered</h3>
      <p class="text-xs text-gray-500 max-w-sm mx-auto mt-1 mb-5">
        Create an operational flight crew and associate it with a spaceflight mission.
      </p>
      <button
        type="button"
        class="inline-flex items-center gap-2 px-4 py-2 text-xs font-semibold rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white transition-all shadow-md"
        @click="isCreateCrewModalOpen = true"
      >
        <Plus class="w-4 h-4" />
        <span>Register First Crew</span>
      </button>
    </div>

    <!-- Loading Skeleton -->
    <div v-else class="grid grid-cols-1 md:grid-cols-3 gap-5">
      <div v-for="i in 3" :key="i" class="h-48 rounded-xl bg-space-surface/60 border border-space-border animate-pulse" />
    </div>

    <!-- Create Crew Modal -->
    <CreateCrewModal
      :is-open="isCreateCrewModalOpen"
      @close="isCreateCrewModalOpen = false"
      @created="rosterStore.fetchCrews()"
    />
  </div>
</template>
