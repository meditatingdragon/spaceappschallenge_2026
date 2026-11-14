import { describe, it, expect, beforeEach } from "vitest";
import { mount } from "@vue/test-utils";
import { setActivePinia, createPinia } from "pinia";
import MissionScheduleTab from "~/components/mission/tabs/MissionScheduleTab.vue";
import { useMissionCreationStore } from "~/stores/missionCreation";

describe("MissionScheduleTab Component", () => {
  let store: ReturnType<typeof useMissionCreationStore>;

  beforeEach(() => {
    setActivePinia(createPinia());
    store = useMissionCreationStore();
    store.draft.duration_hours = 100;
  });

  it("toggles pre-screening requirement and persists screening lead time", async () => {
    const wrapper = mount(MissionScheduleTab);

    // Open add panel
    await wrapper.find('[data-testid="add-event-trigger-btn"]').trigger("click");

    const titleInput = wrapper.find<HTMLInputElement>('[data-testid="event-title-input"]');
    await titleInput.setValue("Surface Exploration EVA-1");

    // Select lead time 12h
    const leadChips = wrapper.findAll('[data-testid="lead-time-chip"]');
    const chip12 = leadChips.find((c) => c.text().includes("12h"));
    expect(chip12).toBeDefined();
    await chip12!.trigger("click");

    const confirmBtn = wrapper.find('[data-testid="event-confirm-add-btn"]');
    await confirmBtn.trigger("click");

    expect(store.draft.schedule_events.length).toBe(1);
    expect(store.draft.schedule_events[0].title).toBe("Surface Exploration EVA-1");
    expect(store.draft.schedule_events[0].requires_pre_objective_screening).toBe(true);
    expect(store.draft.schedule_events[0].pre_screening_lead_time_hours).toBe(12);
  });

  it("displays validation warning when scheduled MET exceeds total duration", async () => {
    store.draft.duration_hours = 50;
    const wrapper = mount(MissionScheduleTab);

    await wrapper.find('[data-testid="add-event-trigger-btn"]').trigger("click");

    const metInput = wrapper.find<HTMLInputElement>('[data-testid="event-met-input"]');
    await metInput.setValue(75); // 75 > 50

    expect(wrapper.find('[data-testid="met-error-msg"]').exists()).toBe(true);
    expect(wrapper.find('[data-testid="met-error-msg"]').text()).toContain("cannot exceed mission duration");

    const confirmBtn = wrapper.find<HTMLButtonElement>('[data-testid="event-confirm-add-btn"]');
    expect(confirmBtn.element.disabled).toBe(true);
  });
});
