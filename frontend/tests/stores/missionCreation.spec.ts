import { describe, it, expect, beforeEach, vi } from "vitest";
import { setActivePinia, createPinia } from "pinia";
import { useMissionCreationStore } from "~/stores/missionCreation";

describe("useMissionCreationStore", () => {
  let store: ReturnType<typeof useMissionCreationStore>;

  beforeEach(() => {
    setActivePinia(createPinia());
    store = useMissionCreationStore();
  });

  it("initializes with default duration and draft parameters", () => {
    expect(store.days).toBe(14);
    expect(store.remainingHours).toBe(0);
    expect(store.totalDurationHours).toBe(336);
    expect(store.draft.duration_hours).toBe(336);
    expect(store.draft.space_environment?.surface_location_name).toBe("Shackleton Crater Rim");
  });

  it("calculates total duration hours reactively", () => {
    store.setDuration(21, 12);
    expect(store.days).toBe(21);
    expect(store.remainingHours).toBe(12);
    expect(store.totalDurationHours).toBe(516);
    expect(store.draft.duration_hours).toBe(516);
  });

  it("deconstructs total hours into days and hours", () => {
    store.setTotalHours(72);
    expect(store.days).toBe(3);
    expect(store.remainingHours).toBe(0);
    expect(store.totalDurationHours).toBe(72);
    expect(store.draft.duration_hours).toBe(72);
  });

  it("validates tab 1 (mission name and duration)", () => {
    store.draft.name = "";
    expect(store.validateTab(1)).toBe(false);
    expect(store.errors["tab_1"]).toContain("Mission name is required.");

    store.draft.name = "Artemis Test";
    expect(store.validateTab(1)).toBe(true);
    expect(store.errors["tab_1"]).toBeUndefined();
  });

  it("validates tab 3 (scheduled MET exceeding duration)", () => {
    store.draft.duration_hours = 100;
    store.draft.schedule_events.push({
      event_id: "EVT-01",
      title: "Late EVA",
      event_type: "EVA",
      severity_risk_level: "ROUTINE",
      scheduled_met_hours: 150, // exceeds 100
      estimated_duration_hours: 4,
      requires_pre_objective_screening: true,
      pre_screening_lead_time_hours: 24
    });

    expect(store.validateTab(3)).toBe(false);
    expect(store.errors["tab_3"][0]).toContain("exceeds mission duration");
  });

  it("resets draft state completely", () => {
    store.draft.name = "Custom Mission";
    store.setDuration(30, 5);
    store.resetDraft();

    expect(store.draft.name).toBe("");
    expect(store.days).toBe(14);
    expect(store.remainingHours).toBe(0);
    expect(store.totalDurationHours).toBe(336);
  });
});
