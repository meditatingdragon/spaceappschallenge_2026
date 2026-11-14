import { describe, it, expect } from "vitest";
import { mount } from "@vue/test-utils";
import MissionProfileOverview from "~/components/mission/MissionProfileOverview.vue";
import type { MissionProfileResponse, ScheduleEventResponse, MissionTaskResponse } from "~/types/missionProfile";

describe("MissionProfileOverview Component", () => {
  it("renders graceful fallback when profile is null", () => {
    const wrapper = mount(MissionProfileOverview, {
      props: {
        profile: null
      }
    });

    expect(wrapper.find('[data-testid="no-profile-fallback"]').exists()).toBe(true);
    expect(wrapper.find('[data-testid="space-environment-card"]').exists()).toBe(false);
  });

  it("renders space environment and ECLSS status when profile is provided", () => {
    const mockProfile: MissionProfileResponse = {
      id: "prof-01",
      mission_id: "m-01",
      eclss_description: "Exploration ECLSS",
      mission_locations: ["LUNAR_SURFACE"],
      cabin_nominal_pressure_kpa: 101.3,
      o2_percentage: 21.0,
      co2_partial_pressure_mmhg: 2.5,
      cabin_temperature_celsius: 21.0,
      relative_humidity_percentage: 45.0,
      duration_hours: 336,
      duration_days: 14,
      space_environment: {
        id: "env-01",
        profile_id: "prof-01",
        created_at: "2026-11-14T00:00:00Z",
        surface_location_name: "Shackleton Crater",
        surface_location_lat: -89.9,
        surface_location_lon: 0.0,
        surface_temperature_kelvin: 220.0,
        temperature_gradient_k_per_hr: 5.0,
        micrometeoroid_flux: 0.05,
        dust_particulate_index: 45.0,
        cosmic_radiation_gcr_msv_day: 1.2,
        gravity_profile_g: 0.166
      },
      created_at: "2026-11-14T00:00:00Z",
      updated_at: "2026-11-14T00:00:00Z"
    };

    const mockEvents: ScheduleEventResponse[] = [
      {
        id: "evt-1",
        mission_id: "m-01",
        event_id: "EVT-01",
        title: "Lunar EVA 1",
        event_type: "EVA",
        severity_risk_level: "HAZARDOUS",
        scheduled_met_hours: 48,
        estimated_duration_hours: 6,
        requires_pre_objective_screening: true,
        pre_screening_lead_time_hours: 24
      }
    ];

    const wrapper = mount(MissionProfileOverview, {
      props: {
        profile: mockProfile,
        scheduleEvents: mockEvents,
        tasks: []
      }
    });

    expect(wrapper.find('[data-testid="space-environment-card"]').exists()).toBe(true);
    expect(wrapper.find('[data-testid="gravity-badge"]').text()).toContain("0.166g (Lunar Gravity)");
    expect(wrapper.find('[data-testid="eclss-status-card"]').exists()).toBe(true);
    expect(wrapper.find('[data-testid="co2-status-pill"]').text()).toContain("CO₂ Nominal");

    const scheduleItems = wrapper.findAll('[data-testid="overview-schedule-item"]');
    expect(scheduleItems.length).toBe(1);
    expect(scheduleItems[0].text()).toContain("Lunar EVA 1");
    expect(scheduleItems[0].text()).toContain("Pre-Screening Due");
  });
});
