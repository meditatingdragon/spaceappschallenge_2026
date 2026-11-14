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
});
