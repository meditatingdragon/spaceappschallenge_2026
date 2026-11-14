import { describe, it, expect, vi, beforeEach } from "vitest";
import { mount } from "@vue/test-utils";
import { setActivePinia, createPinia } from "pinia";
import ScenarioTriggerButton from "~/components/simulation/ScenarioTriggerButton.vue";
import { useScenarioStore } from "~/stores/scenarioStore";

describe("ScenarioTriggerButton.vue", () => {
  beforeEach(() => {
    setActivePinia(createPinia());
    vi.restoreAllMocks();
  });

  it("renders nominal button styling when simulation is inactive", () => {
    const store = useScenarioStore();
    store.activeScenarioId = null;

    const wrapper = mount(ScenarioTriggerButton);
    expect(wrapper.text()).toContain("Simulations");
    expect(wrapper.classes()).toContain("text-cyan-300");
  });

  it("renders active simulation pulse indicator and scenario ID when simulation is active", () => {
    const store = useScenarioStore();
    store.activeScenarioId = "SIM-EVA-FATIGUE-001";

    const wrapper = mount(ScenarioTriggerButton);
    expect(wrapper.text()).toContain("SIM ACTIVE");
    expect(wrapper.text()).toContain("SIM-EVA-FATIGUE-001");
    expect(wrapper.find(".animate-pulse").exists()).toBe(true);
  });

  it("calls openModal when clicked", async () => {
    const store = useScenarioStore();
    const openSpy = vi.spyOn(store, "openModal");

    const wrapper = mount(ScenarioTriggerButton);
    await wrapper.trigger("click");
    expect(openSpy).toHaveBeenCalled();
  });
});
