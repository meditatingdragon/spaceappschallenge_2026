import { describe, it, expect, vi, beforeEach } from "vitest";
import { mount } from "@vue/test-utils";
import { setActivePinia, createPinia } from "pinia";
import PreScreeningAlertBanner from "~/components/mission/PreScreeningAlertBanner.vue";
import type { ScheduleEventResponse } from "~/types/missionProfile";

describe("PreScreeningAlertBanner Component", () => {
  const mockRouter = {
    push: vi.fn()
  };

  beforeEach(() => {
    setActivePinia(createPinia());
    (globalThis as any).useRouter = () => mockRouter;
  });

  it("does not render when there are no events or notifications requiring screening", () => {
    const wrapper = mount(PreScreeningAlertBanner, {
      props: {
        missionId: "test-mission-1",
        scheduleEvents: [
          {
            event_id: "EVT-01",
            title: "Routine Maintenance",
            event_type: "HABITATION_MAINTENANCE",
            severity_risk_level: "ROUTINE",
            scheduled_met_hours: 24,
            estimated_duration_hours: 2,
            requires_pre_objective_screening: false,
            pre_screening_lead_time_hours: 12
          } as ScheduleEventResponse
        ]
      }
    });

    expect(wrapper.find('[data-testid="pre-screening-alert-banner"]').exists()).toBe(false);
  });

  it("renders banner and navigates to EVA assessment when screening is due for EVA event", async () => {
    const wrapper = mount(PreScreeningAlertBanner, {
      props: {
        missionId: "test-mission-1",
        scheduleEvents: [
          {
            event_id: "EVT-EVA-1",
            title: "EVA-1 Lunar Geologic Sortie",
            event_type: "EVA",
            severity_risk_level: "HAZARDOUS",
            scheduled_met_hours: 48,
            estimated_duration_hours: 6,
            requires_pre_objective_screening: true,
            pre_screening_lead_time_hours: 24
          } as ScheduleEventResponse
        ]
      }
    });

    const banner = wrapper.find('[data-testid="pre-screening-alert-banner"]');
    expect(banner.exists()).toBe(true);
    expect(banner.text()).toContain("EVA-1 Lunar Geologic Sortie: Pre-Objective Health Screening Due");
    expect(banner.text()).toContain("MET +48h");

    const ctaBtn = wrapper.find('[data-testid="screening-cta-btn"]');
    expect(ctaBtn.text()).toContain("Start EVA Readiness Assessment");

    await ctaBtn.trigger("click");
    expect(mockRouter.push).toHaveBeenCalledWith("/assessments/eva");
  });
});
