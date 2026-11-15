import { describe, it, expect } from "vitest";
import { mount } from "@vue/test-utils";
import VitalTrendChart from "~/components/dashboard/VitalTrendChart.vue";
import type { VitalDataPoint } from "~/types/dashboard";
import type { ActigraphyPacket } from "~/types/telemetryStream";

describe("VitalTrendChart.vue", () => {
  const mockVitalData: VitalDataPoint[] = [
    { date: "Day 1", mission_day: 1, heart_rate: 68, systolic_bp: 118, diastolic_bp: 78, sleep_hours: 8.0, fatigue_score: 90 },
    { date: "Day 2", mission_day: 2, heart_rate: 72, systolic_bp: 122, diastolic_bp: 80, sleep_hours: 7.2, fatigue_score: 85 }
  ];

  const mockPackets: ActigraphyPacket[] = [
    {
      timestamp_met: 0.0,
      recorded_at: "2026-11-14T00:00:00Z",
      sampling_interval_min: 1,
      activity_count: 50,
      estimated_state: "NREM_SLEEP",
      heart_rate_bpm: 54,
      heart_rate_variability_ms: 75,
      skin_temperature_celsius: 35.8,
      micro_arousal_detected: false,
      sync_status: "ONLINE"
    },
    {
      timestamp_met: 1.0,
      recorded_at: "2026-11-14T01:00:00Z",
      sampling_interval_min: 1,
      activity_count: 250,
      estimated_state: "REM_SLEEP",
      heart_rate_bpm: 65,
      heart_rate_variability_ms: 60,
      skin_temperature_celsius: 36.1,
      micro_arousal_detected: false,
      sync_status: "ONLINE"
    },
    {
      timestamp_met: 2.0,
      recorded_at: "2026-11-14T02:00:00Z",
      sampling_interval_min: 1,
      activity_count: 500,
      estimated_state: "AWAKE",
      heart_rate_bpm: 88,
      heart_rate_variability_ms: 40,
      skin_temperature_celsius: 36.8,
      micro_arousal_detected: true,
      sync_status: "ONLINE"
    }
  ];

  it("renders vital trends chart with primary SVG lines", () => {
    const wrapper = mount(VitalTrendChart, {
      props: {
        data: mockVitalData
      }
    });

    expect(wrapper.text()).toContain("Longitudinal Telemetry Trends");
    expect(wrapper.find("svg").exists()).toBe(true);
    expect(wrapper.text()).toContain("Day 1");
    expect(wrapper.text()).toContain("Day 2");
  });

  it("generates shaded epoch background bands for sleep states when actigraphy packets are passed", () => {
    const wrapper = mount(VitalTrendChart, {
      props: {
        data: mockVitalData,
        actigraphyPackets: mockPackets
      }
    });

    const bandsContainer = wrapper.find(".epoch-bands");
    expect(bandsContainer.exists()).toBe(true);

    const rects = bandsContainer.findAll("rect");
    expect(rects.length).toBe(3);

    // First band is NREM (indigo)
    expect(rects[0].attributes("fill")).toBe("rgba(49, 46, 129, 0.35)");
    // Second band is REM (purple)
    expect(rects[1].attributes("fill")).toBe("rgba(88, 28, 135, 0.35)");
    // Third band is AWAKE (transparent)
    expect(rects[2].attributes("fill")).toBe("transparent");
  });

  it("renders secondary y-axis activity counts and polyline path", () => {
    const wrapper = mount(VitalTrendChart, {
      props: {
        data: mockVitalData,
        actigraphyPackets: mockPackets
      }
    });

    expect(wrapper.text()).toContain("500 cpm");
    const actLine = wrapper.find("[data-testid='actigraphy-activity-line']");
    expect(actLine.exists()).toBe(true);

    // Verify points attribute on polyline is populated
    const pointsAttr = actLine.attributes("points");
    expect(pointsAttr).toBeDefined();
    expect(pointsAttr?.length).toBeGreaterThan(0);
  });

  it("renders astronaut filter buttons and emits selection event", async () => {
    const wrapper = mount(VitalTrendChart, {
      props: {
        data: mockVitalData,
        astronauts: [
          { id: "cm-001", name: "Elena Vance", callsign: "Valkyrie" },
          { id: "cm-002", name: "Alex Mercer", callsign: "Apex" }
        ],
        selectedAstronautId: null
      }
    });

    expect(wrapper.text()).toContain("All Mission");
    expect(wrapper.text()).toContain("Valkyrie");
    expect(wrapper.text()).toContain("Apex");

    const valkyrieBtn = wrapper.findAll("button").find(b => b.text().includes("Valkyrie"));
    expect(valkyrieBtn).toBeDefined();
    await valkyrieBtn?.trigger("click");

    expect(wrapper.emitted("select-astronaut")).toBeTruthy();
    expect(wrapper.emitted("select-astronaut")?.[0]).toEqual(["cm-001"]);
  });
});
