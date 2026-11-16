import { describe, it, expect } from "vitest";
import { mount } from "@vue/test-utils";
import ReadinessScoreCard from "~/components/assessment/ReadinessScoreCard.vue";
import type { AssessmentResult } from "~/types/assessment";

describe("ReadinessScoreCard.vue", () => {
  it("displays recommendations when astronaut is fatigued / not ready", () => {
    const mockResult: AssessmentResult = {
      id: "eval-fatigue-001",
      crew_member_id: "cm-001",
      mission_id: "m-001",
      assessment_type: "FATIGUE",
      score: 42.0,
      status: "NOT_READY",
      limiting_factors: [
        "Acute cumulative sleep debt (3.5h below target)",
        "Severe subjective fatigue reported (8/10)",
        "Psychomotor vigilance latency degradation (520 ms vs 250 ms benchmark)"
      ],
      hrp_risk_tags: ["CIRCADIAN_DESYNCHRONIZATION", "COGNITIVE_PERFORMANCE"],
      submitted_at: new Date().toISOString(),
      recommendations: [
        "Schedule a priority 90-minute sleep extension or 45-minute tactical recovery nap in Crew Sleep Quarters.",
        "Operational Task Restriction: Stand down from high-consequence flight activities until PVT latency recovers to <350 ms.",
        "Tactical Alertness Management: Administer 100–200 mg tactical caffeine with a strict 6-hour pre-sleep washout window."
      ]
    };

    const wrapper = mount(ReadinessScoreCard, {
      props: {
        result: mockResult
      }
    });

    expect(wrapper.text()).toContain("FATIGUE Clinical Evaluation");
    expect(wrapper.text()).toContain("Readiness Index: 42 / 100");
    expect(wrapper.text()).toContain("Limiting Factors & Contraindications:");
    expect(wrapper.text()).toContain("Acute cumulative sleep debt (3.5h below target)");

    // Recommendations section
    expect(wrapper.text()).toContain("NASA Fatigue Countermeasures & Clinical Recommendations:");
    expect(wrapper.text()).toContain("Action Required");
    expect(wrapper.text()).toContain("Schedule a priority 90-minute sleep extension");
    expect(wrapper.text()).toContain("Operational Task Restriction");
    expect(wrapper.text()).toContain("Tactical Alertness Management");
  });

  it("generates fallback recommendations for fatigue if backend recommendations array is omitted", () => {
    const mockResult: AssessmentResult = {
      id: "eval-fatigue-legacy",
      crew_member_id: "cm-001",
      mission_id: "m-001",
      assessment_type: "FATIGUE",
      score: 58.0,
      status: "CAUTION",
      limiting_factors: [
        "Mild sleep debt (1.8h below target)",
        "Poor subjective sleep restfulness (4/10)"
      ],
      hrp_risk_tags: ["CIRCADIAN_DESYNCHRONIZATION"],
      submitted_at: new Date().toISOString()
    };

    const wrapper = mount(ReadinessScoreCard, {
      props: {
        result: mockResult
      }
    });

    expect(wrapper.text()).toContain("NASA Fatigue Countermeasures & Clinical Recommendations:");
    expect(wrapper.text()).toContain("Action Required");
    expect(wrapper.text()).toContain("Crew Sleep Quarters");
  });

  it("shows nominal clearance message when astronaut is ready", () => {
    const mockResult: AssessmentResult = {
      id: "eval-fatigue-ready",
      crew_member_id: "cm-001",
      mission_id: "m-001",
      assessment_type: "FATIGUE",
      score: 95.0,
      status: "READY",
      limiting_factors: [],
      hrp_risk_tags: [],
      submitted_at: new Date().toISOString()
    };

    const wrapper = mount(ReadinessScoreCard, {
      props: {
        result: mockResult
      }
    });

    expect(wrapper.text()).toContain("No limiting clinical factors identified");
  });
});
