import { describe, it, expect, beforeEach } from "vitest";
import { mount } from "@vue/test-utils";
import { setActivePinia, createPinia } from "pinia";
import ECLSSConfigurationTab from "~/components/mission/tabs/ECLSSConfigurationTab.vue";
import { useMissionCreationStore } from "~/stores/missionCreation";

describe("ECLSSConfigurationTab Component", () => {
  let store: ReturnType<typeof useMissionCreationStore>;

  beforeEach(() => {
    setActivePinia(createPinia());
    store = useMissionCreationStore();
  });

  it("toggles mission locations in the draft", async () => {
    const wrapper = mount(ECLSSConfigurationTab);

    expect(store.draft.eclss?.mission_locations).toContain("LUNAR_SURFACE");

    const badges = wrapper.findAll('[data-testid="location-badge"]');
    const stationBadge = badges.find((b) => b.text().includes("Space Station"));
    expect(stationBadge).toBeDefined();

    await stationBadge!.trigger("click");
    expect(store.draft.eclss?.mission_locations).toContain("SPACE_STATION");

    // Click again to remove
    await stationBadge!.trigger("click");
    expect(store.draft.eclss?.mission_locations).not.toContain("SPACE_STATION");
  });

  it("displays nominal CO2 status for <= 3.0 mmHg and critical for > 5.0 mmHg", async () => {
    const wrapper = mount(ECLSSConfigurationTab);

    const co2Input = wrapper.find<HTMLInputElement>('[data-testid="eclss-co2-input"]');
    expect(co2Input.element.value).toBe("2.5");

    let statusBadge = wrapper.find('[data-testid="co2-status-badge"]');
    expect(statusBadge.text()).toContain("NOMINAL");

    await co2Input.setValue(6.2);
    statusBadge = wrapper.find('[data-testid="co2-status-badge"]');
    expect(statusBadge.text()).toContain("CRITICAL HAZARD");
  });
});
