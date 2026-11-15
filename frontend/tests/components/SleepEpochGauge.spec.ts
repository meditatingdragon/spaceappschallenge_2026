import { describe, it, expect } from "vitest";
import { mount } from "@vue/test-utils";
import SleepEpochGauge from "~/components/dashboard/SleepEpochGauge.vue";
import type { SleepEpochSummary } from "~/types/telemetryStream";

describe("SleepEpochGauge.vue", () => {
  const baseSummary: SleepEpochSummary = {
    id: "epoch-001",
    crew_member_id: "cm-001",
    mission_id: "m-001",
    sleep_window_start_met: 16.0,
    sleep_window_end_met: 24.0,
    total_sleep_hours: 8.0,
    nrem_hours: 4.8,
    rem_hours: 2.0,
    efficiency_percentage: 85.0,
    latency_to_sleep_min: 15,
    total_micro_arousals: 4,
    circadian_phase_shift_hours: 0.1,
    created_at: "2026-11-14T20:00:00Z"
  };

  it("calculates correct percentage widths for NREM and REM segments", () => {
    const wrapper = mount(SleepEpochGauge, {
      props: {
        summary: baseSummary,
        targetSleepHours: 8.0,
        callsign: "Valkyrie"
      }
    });

    // 4.8 / 8.0 = 60%, 2.0 / 8.0 = 25%
    const nremSegment = wrapper.find("[data-testid='nrem-segment']");
    const remSegment = wrapper.find("[data-testid='rem-segment']");

    expect(nremSegment.exists()).toBe(true);
    expect(remSegment.exists()).toBe(true);

    expect(nremSegment.attributes("style")).toContain("width: 60%;");
    expect(remSegment.attributes("style")).toContain("width: 25%;");
  });

  it("renders micro-arousal chip with green nominal styling when count <= 5", () => {
    const wrapper = mount(SleepEpochGauge, {
      props: {
        summary: {
          ...baseSummary,
          total_micro_arousals: 4
        }
      }
    });

    const chip = wrapper.find("[data-testid='micro-arousal-chip']");
    expect(chip.classes()).toContain("text-emerald-400");
    expect(chip.text()).toContain("4 Arousals");
    expect(chip.text()).toContain("Nominal sleep stability");
  });

  it("renders micro-arousal chip with amber styling when count is between 6 and 8", () => {
    const wrapper = mount(SleepEpochGauge, {
      props: {
        summary: {
          ...baseSummary,
          total_micro_arousals: 7
        }
      }
    });

    const chip = wrapper.find("[data-testid='micro-arousal-chip']");
    expect(chip.classes()).toContain("text-amber-400");
    expect(chip.text()).toContain("7 Arousals");
    expect(chip.text()).toContain("Moderate restlessness");
  });

  it("renders micro-arousal chip with red escalation styling when count > 8", () => {
    const wrapper = mount(SleepEpochGauge, {
      props: {
        summary: {
          ...baseSummary,
          total_micro_arousals: 12
        }
      }
    });

    const chip = wrapper.find("[data-testid='micro-arousal-chip']");
    expect(chip.classes()).toContain("text-red-400");
    expect(chip.text()).toContain("12 Arousals");
    expect(chip.text()).toContain("High fragmentation / EVA risk");
  });

  it("calculates sleep debt accurately against target sleep baseline", () => {
    const wrapper = mount(SleepEpochGauge, {
      props: {
        summary: {
          ...baseSummary,
          total_sleep_hours: 5.2
        },
        targetSleepHours: 8.0
      }
    });

    const debtText = wrapper.find("[data-testid='sleep-debt-text']");
    // 8.0 - 5.2 = 2.8h debt
    expect(debtText.text()).toContain("-2.8h Debt");
    expect(debtText.classes()).toContain("text-red-400");
  });

  it("displays met baseline when total sleep meets or exceeds target", () => {
    const wrapper = mount(SleepEpochGauge, {
      props: {
        summary: {
          ...baseSummary,
          total_sleep_hours: 8.5
        },
        targetSleepHours: 8.0
      }
    });

    const debtText = wrapper.find("[data-testid='sleep-debt-text']");
    expect(debtText.text()).toContain("Met Baseline (+0.5h)");
    expect(debtText.classes()).toContain("text-emerald-400");
  });
});
