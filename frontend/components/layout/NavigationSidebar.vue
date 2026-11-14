<script setup lang="ts">
import {
  LayoutDashboard,
  Rocket,
  Users,
  UserCheck,
  HeartPulse,
  Footprints,
  Brain,
  ShieldCheck
} from "lucide-vue-next";
import ScenarioTriggerButton from "~/components/simulation/ScenarioTriggerButton.vue";

const route = useRoute();

const navSections = [
  {
    title: "Mission Telemetry",
    links: [
      { name: "General Dashboard", path: "/dashboard", icon: LayoutDashboard },
      { name: "Missions", path: "/missions", icon: Rocket },
      { name: "Crews", path: "/crews", icon: Users },
      { name: "Astronaut Profiles", path: "/crew-members", icon: UserCheck }
    ]
  },
  {
    title: "Clinical Assessments",
    links: [
      { name: "Daily Health", path: "/assessments/daily", icon: HeartPulse },
      { name: "EVA Readiness", path: "/assessments/eva", icon: ShieldCheck },
      { name: "Fatigue & Performance", path: "/assessments/fatigue", icon: Brain }
    ]
  }
];

const isActive = (path: string) => {
  if (path === "/dashboard") return route.path === "/dashboard" || route.path === "/";
  return route.path.startsWith(path);
};
</script>

<template>
  <aside class="w-64 bg-space-surface border-r border-space-border flex flex-col shrink-0 min-h-[calc(100vh-4rem)]">
    <div class="flex-1 py-4 px-3 space-y-6 overflow-y-auto">
      <div v-for="section in navSections" :key="section.title" class="space-y-1.5">
        <h3 class="px-3 text-[11px] font-mono uppercase tracking-wider text-gray-500 font-semibold">
          {{ section.title }}
        </h3>

        <div class="space-y-1">
          <NuxtLink
            v-for="link in section.links"
            :key="link.path"
            :to="link.path"
            class="flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-all group"
            :class="
              isActive(link.path)
                ? 'bg-cyan-500/10 text-cyan-300 border border-cyan-500/30 shadow-sm shadow-cyan-500/10'
                : 'text-gray-400 hover:text-gray-100 hover:bg-space-surfaceLight'
            "
          >
            <component
              :is="link.icon"
              class="w-4 h-4 shrink-0 transition-transform group-hover:scale-110"
              :class="isActive(link.path) ? 'text-cyan-400' : 'text-gray-400'"
            />
            <span>{{ link.name }}</span>
          </NuxtLink>
        </div>
      </div>

      <!-- Simulation Lab Section -->
      <div class="space-y-1.5 pt-2 border-t border-space-border/60">
        <h3 class="px-3 text-[11px] font-mono uppercase tracking-wider text-gray-500 font-semibold">
          Simulation Engine
        </h3>
        <div class="px-1">
          <ScenarioTriggerButton variant="sidebar" />
        </div>
      </div>
    </div>

    <!-- Telemetry Link & Status Footer -->
    <div class="p-3 border-t border-space-border bg-space-surface/50">
      <div class="p-2.5 rounded-lg bg-space-surfaceLight/50 border border-space-border text-xs space-y-1.5">
        <div class="flex items-center justify-between text-gray-400 font-mono text-[10px]">
          <span>LINK STATUS:</span>
          <span class="text-emerald-400 font-semibold flex items-center gap-1">
            <span class="h-1.5 w-1.5 rounded-full bg-emerald-400 animate-pulse" />
            SYNCHRONIZED
          </span>
        </div>
        <div class="text-[10px] font-mono text-gray-500">
          Uplink 128 kbps • DSN Goldstone
        </div>
      </div>
    </div>
  </aside>
</template>
