import { describe, it, expect, vi } from "vitest";
import { mount } from "@vue/test-utils";
import ReactionTimeTester from "~/components/assessment/ReactionTimeTester.vue";

describe("ReactionTimeTester.vue", () => {
  it("renders idle state initially", () => {
    const wrapper = mount(ReactionTimeTester, {
      props: {
        modelValue: null
      }
    });

    expect(wrapper.text()).toContain("Cognitive Reaction Latency Test");
    expect(wrapper.text()).toContain("Begin Reaction Test");
  });

  it("transitions to WAITING when test starts and detects false start if tapped too early", async () => {
    vi.useFakeTimers();
    const wrapper = mount(ReactionTimeTester, {
      props: {
        modelValue: null
      }
    });

    const startBtn = wrapper.find("button");
    await startBtn.trigger("click");

    expect(wrapper.text()).toContain("WAIT FOR GREEN...");

    // Click during wait -> false start!
    const tapScreen = wrapper.find(".cursor-wait");
    await tapScreen.trigger("click");

    expect(wrapper.text()).toContain("False Start! Tapped too early.");
    vi.useRealTimers();
  });

  it("shows invalid timeout warning and retake button when reaction time exceeds 2000 ms", async () => {
    const wrapper = mount(ReactionTimeTester, {
      props: {
        modelValue: 8418
      }
    });

    // Should indicate the value is out of bounds
    expect(wrapper.text()).toContain("Invalid: > 2,000 ms");
    expect(wrapper.text()).toContain("8418 ms");
  });

  it("allows resetting out-of-bounds value to benchmark 250 ms", async () => {
    const wrapper = mount(ReactionTimeTester, {
      props: {
        modelValue: 3500
      }
    });

    const resetBtn = wrapper.findAll("button").find(b => b.text().includes("Reset to 250 ms"));
    expect(resetBtn).toBeDefined();
    await resetBtn!.trigger("click");

    expect(wrapper.emitted("update:modelValue")).toBeTruthy();
    expect(wrapper.emitted("update:modelValue")![0]).toEqual([250]);
  });
});
