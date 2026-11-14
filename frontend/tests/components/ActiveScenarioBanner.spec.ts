import { describe, it, expect, vi, beforeEach } from "vitest";
import { mount } from "@vue/test-utils";
import { setActivePinia, createPinia } from "pinia";
import ActiveScenarioBanner from "~/components/simulation/ActiveScenarioBanner.vue";
import { useScenarioStore } from "~/stores/scenarioStore";

describe("ActiveScenarioBanner.vue", () => {
  beforeEach(() => {
    setActivePinia(createPinia());
    vi.restoreAllMocks();
  });

  it("does not render when simulation is not active", () => {
    const store = useScenarioStore();
    store.activeScenarioId = null;

    const wrapper = mount(ActiveScenarioBanner);
    expect(wrapper.find(".border-amber-500\\/40").exists()).toBe(false);
    expect(wrapper.text()).toBe("");
  });

  it("renders banner with scenario details when simulation is active", () => {
    const store = useScenarioStore();
    store.scenarios = [
      {
        scenario_id: "SIM-EVA-FATIGUE-001",
        scenario_name: "Pre-EVA Acute Fatigue & Psychomotor Degradation",
        description: "Fatigue emergency.",
        mission_phase: "LUNAR_SURFACE",
        target_hazard: "SLEEP_ALTERATION",
        clinical_category: "FATIGUE",
        severity: "CRITICAL",
        primary_astronaut: "Cmdr. Maya 'Nova' Lin",
        expected_score: 35.5,
        expected_status: "NOT_READY"
      }
    ];
    store.activeScenarioId = "SIM-EVA-FATIGUE-001";

    const wrapper = mount(ActiveScenarioBanner);
    expect(wrapper.text()).toContain("SIMULATION ACTIVE");
    expect(wrapper.text()).toContain("SIM-EVA-FATIGUE-001");
    expect(wrapper.text()).toContain("Pre-EVA Acute Fatigue & Psychomotor Degradation");
    expect(wrapper.text()).toContain("Cmdr. Maya 'Nova' Lin");
  });

  it("triggers resetSimulation when clicking Exit Simulation", async () => {
    const store = useScenarioStore();
    store.activeScenarioId = "SIM-EVA-FATIGUE-001";
    const resetSpy = vi.spyOn(store, "resetSimulation").mockResolvedValue({
      success: true,
      cleared_scenarios_count: 1,
      message: "reset"
    });

    const wrapper = mount(ActiveScenarioBanner);
    const exitButton = wrapper.findAll("button").find((b) => b.text().includes("Exit Simulation"));
    expect(exitButton).toBeDefined();

    await exitButton!.trigger("click");
    expect(resetSpy).toHaveBeenCalled();
  });

  it("triggers openModal when clicking Change Scenario", async () => {
    const store = useScenarioStore();
    store.activeScenarioId = "SIM-EVA-FATIGUE-001";
    const openSpy = vi.spyOn(store, "openModal");

    const wrapper = mount(ActiveScenarioBanner);
    const changeButton = wrapper.findAll("button").find((b) => b.text().includes("Change Scenario"));
    expect(changeButton).toBeDefined();

    await changeButton!.trigger("click");
    expect(openSpy).toHaveBeenCalled();
  });
});
