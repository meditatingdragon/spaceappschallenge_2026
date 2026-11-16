import { describe, it, expect, vi, beforeEach } from "vitest";
import { mount } from "@vue/test-utils";
import { setActivePinia, createPinia } from "pinia";
import TelemetryHeader from "~/components/layout/TelemetryHeader.vue";
import { useRosterStore } from "~/stores/rosterStore";
import type { Mission } from "~/types/roster";

describe("TelemetryHeader.vue - Mission-Anchored MET Clock", () => {
  beforeEach(() => {
    setActivePinia(createPinia());
  });

  const stubOptions = {
    global: {
      stubs: {
        NuxtLink: { template: "<a><slot /></a>" },
        TelemetryBadge: true,
        NotificationBell: true,
        ScenarioTriggerButton: true,
        Orbit: true,
        Clock: true,
        Rocket: true,
        ChevronDown: true
      }
    }
  };

  it("displays A.S.T.R.A. branding and full acronym title", () => {
    const wrapper = mount(TelemetryHeader, stubOptions);
    expect(wrapper.text()).toContain("A.S.T.R.A.");
    expect(wrapper.text()).toContain("Autonomous Spaceflight Telehealth & Readiness Assistant");
  });

  it("displays 'MET T-00:00:00' when active mission is PLANNED or null", () => {
    const rosterStore = useRosterStore();
    rosterStore.activeMission = {
      id: "m-planned-1",
      name: "Planned Lunar Mission",
      phase: "LUNAR_ORBIT",
      duration_days: 7,
      comm_delay_sec: 0,
      status: "PLANNED",
      created_at: new Date().toISOString()
    };

    const wrapper = mount(TelemetryHeader, stubOptions);
    expect(wrapper.text()).toContain("MET T-00:00:00");
  });

  it("displays correctly calculated MET from simulated_met_seconds for active mission", () => {
    const rosterStore = useRosterStore();
    // 5 days, 14 hours, 3 minutes, 10 seconds = 5*86400 + 14*3600 + 3*60 + 10 = 482590
    rosterStore.activeMission = {
      id: "m-active-1",
      name: "Artemis Polar Base",
      phase: "LUNAR_SURFACE",
      duration_days: 14,
      comm_delay_sec: 0,
      status: "ACTIVE",
      simulated_met_seconds: 482590,
      created_at: new Date().toISOString()
    };

    const wrapper = mount(TelemetryHeader, stubOptions);
    expect(wrapper.text()).toContain("MET 05d 14:03:10");
  });

  it("re-anchors MET immediately when active mission changes", async () => {
    const rosterStore = useRosterStore();
    rosterStore.missions = [
      {
        id: "m-1",
        name: "Mission One",
        phase: "LEO_STATION",
        duration_days: 10,
        comm_delay_sec: 0,
        status: "ACTIVE",
        simulated_met_seconds: 86400, // 1 day
        created_at: new Date().toISOString()
      },
      {
        id: "m-2",
        name: "Mission Two",
        phase: "MARS_TRANSIT",
        duration_days: 180,
        comm_delay_sec: 120,
        status: "PLANNED",
        created_at: new Date().toISOString()
      }
    ];
    rosterStore.activeMission = rosterStore.missions[0];

    const wrapper = mount(TelemetryHeader, stubOptions);
    expect(wrapper.text()).toContain("MET 01d 00:00:00");

    // Switch mission
    rosterStore.activeMission = rosterStore.missions[1];
    await wrapper.vm.$nextTick();

    expect(wrapper.text()).toContain("MET T-00:00:00");
  });
});
