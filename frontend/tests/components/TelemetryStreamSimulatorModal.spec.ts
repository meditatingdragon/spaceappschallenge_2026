import { describe, it, expect, vi, beforeEach } from "vitest";
import { mount } from "@vue/test-utils";
import { setActivePinia, createPinia } from "pinia";
import TelemetryStreamSimulatorModal from "~/components/simulation/TelemetryStreamSimulatorModal.vue";
import { useTelemetryStore } from "~/stores/telemetryStore";
import type { CrewMember } from "~/types/roster";

describe("TelemetryStreamSimulatorModal.vue", () => {
  const mockCrewMembers: CrewMember[] = [
    {
      id: "cm-001",
      crew_id: "crew-001",
      name: "Cmdr. Maya Lin",
      callsign: "Nova",
      role: "COMMANDER",
      baselines: {
        resting_heart_rate: 65,
        blood_pressure_systolic: 118,
        blood_pressure_diastolic: 78,
        target_sleep_hours: 8.0
      },
      created_at: "2026-11-14T00:00:00Z"
    },
    {
      id: "cm-002",
      crew_id: "crew-001",
      name: "Dr. Aris Thorne",
      callsign: "Aegis",
      role: "MISSION_SPECIALIST",
      baselines: {
        resting_heart_rate: 62,
        blood_pressure_systolic: 120,
        blood_pressure_diastolic: 80,
        target_sleep_hours: 8.0
      },
      created_at: "2026-11-14T00:00:00Z"
    }
  ];

  beforeEach(() => {
    setActivePinia(createPinia());
    vi.restoreAllMocks();
  });

  it("does not render modal contents when isOpen is false", () => {
    const wrapper = mount(TelemetryStreamSimulatorModal, {
      props: {
        isOpen: false,
        crewMembers: mockCrewMembers,
        missionId: "m-artemis-003"
      }
    });

    expect(wrapper.find(".fixed").exists()).toBe(false);
  });

  it("renders modal with astronaut dropdown, slider, and scenario profiles when isOpen is true", () => {
    const wrapper = mount(TelemetryStreamSimulatorModal, {
      props: {
        isOpen: true,
        crewMembers: mockCrewMembers,
        missionId: "m-artemis-003"
      }
    });

    expect(wrapper.find(".fixed").exists()).toBe(true);
    expect(wrapper.text()).toContain("NASA ARCHeR Telemetry Stream Simulator");
    expect(wrapper.text()).toContain("Cmdr. Maya Lin");
    expect(wrapper.text()).toContain("Nominal Circadian Rest");
    expect(wrapper.text()).toContain("Acute Sleep Debt & Fatigue");
    expect(wrapper.text()).toContain("Pre-EVA Restless Night");
    expect(wrapper.text()).toContain("CO2-Induced Sleep Arousals");
  });

  it("submits simulation request with selected astronaut and profile", async () => {
    const store = useTelemetryStore();
    const simSpy = vi.spyOn(store, "simulateStream").mockResolvedValue({
      crew_member_id: "cm-001",
      mission_id: "m-artemis-003",
      scenario_profile: "ACUTE_SLEEP_DEBT",
      packets_generated: 1440,
      sleep_epochs_generated: 1,
      alerts_triggered: 1
    });

    const wrapper = mount(TelemetryStreamSimulatorModal, {
      props: {
        isOpen: true,
        crewMembers: mockCrewMembers,
        missionId: "m-artemis-003"
      }
    });

    // Select ACUTE_SLEEP_DEBT profile
    const acuteProfileRadio = wrapper.find("[data-testid='profile-ACUTE_SLEEP_DEBT'] input[type='radio']");
    expect(acuteProfileRadio.exists()).toBe(true);
    await acuteProfileRadio.setValue();

    // Trigger form submit
    await wrapper.find("form").trigger("submit.prevent");

    expect(simSpy).toHaveBeenCalledWith({
      crew_member_id: "cm-001",
      mission_id: "m-artemis-003",
      duration_hours: 24,
      scenario_profile: "ACUTE_SLEEP_DEBT"
    });

    // Verify summary card appears
    expect(wrapper.find("[data-testid='simulation-success-summary']").exists()).toBe(true);
    expect(wrapper.text()).toContain("Telemetry Injection Successful");
    expect(wrapper.emitted("simulated")).toBeTruthy();
  });

  it("emits close event when close button is clicked", async () => {
    const wrapper = mount(TelemetryStreamSimulatorModal, {
      props: {
        isOpen: true,
        crewMembers: mockCrewMembers,
        missionId: "m-artemis-003"
      }
    });

    const closeBtn = wrapper.find("button[type='button']");
    await closeBtn.trigger("click");

    expect(wrapper.emitted("close")).toBeTruthy();
  });
});
