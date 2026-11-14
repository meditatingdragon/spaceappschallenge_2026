import { describe, it, expect, beforeEach } from "vitest";
import { mount } from "@vue/test-utils";
import { setActivePinia, createPinia } from "pinia";
import SpaceEnvironmentTab from "~/components/mission/tabs/SpaceEnvironmentTab.vue";
import { useMissionCreationStore } from "~/stores/missionCreation";

describe("SpaceEnvironmentTab Component", () => {
  let store: ReturnType<typeof useMissionCreationStore>;

  beforeEach(() => {
    setActivePinia(createPinia());
    store = useMissionCreationStore();
  });

  it("renders with default environmental values and converted Celsius", () => {
    const wrapper = mount(SpaceEnvironmentTab);

    const locationInput = wrapper.find<HTMLInputElement>('[data-testid="env-location-name"]');
    expect(locationInput.element.value).toBe("Shackleton Crater Rim");

    const celsiusBadge = wrapper.find('[data-testid="celsius-badge"]');
    // 220 K - 273.15 = -53.15 -> -53.1°C
    expect(celsiusBadge.text()).toBe("-53.1°C");
  });

  it("updates store when applying a preset", async () => {
    const wrapper = mount(SpaceEnvironmentTab);

    const presetButtons = wrapper.findAll('[data-testid="preset-btn"]');
    // Second preset is "LEO Orbit (Station)"
    const leoBtn = presetButtons.find((btn) => btn.text().includes("LEO Orbit"));
    expect(leoBtn).toBeDefined();

    await leoBtn!.trigger("click");

    expect(store.draft.space_environment?.surface_location_name).toBe("Low Earth Orbit (400km)");
    expect(store.draft.space_environment?.surface_temperature_kelvin).toBe(290);
    expect(store.draft.space_environment?.gravity_profile_g).toBe(0.0);

    const celsiusBadge = wrapper.find('[data-testid="celsius-badge"]');
    // 290 K - 273.15 = 16.85 -> +16.9°C
    expect(celsiusBadge.text()).toBe("+16.9°C");
  });

  it("updates gravity profile when selecting preset gravity chip", async () => {
    const wrapper = mount(SpaceEnvironmentTab);

    const gravityButtons = wrapper.findAll('[data-testid="gravity-preset-btn"]');
    const marsBtn = gravityButtons.find((btn) => btn.text().includes("0.380g Mars"));
    expect(marsBtn).toBeDefined();

    await marsBtn!.trigger("click");
    expect(store.draft.space_environment?.gravity_profile_g).toBe(0.38);
  });
});
