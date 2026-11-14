import { describe, it, expect, vi } from "vitest";
import { mount } from "@vue/test-utils";
import StepCountdownTimer from "~/components/assessment/StepCountdownTimer.vue";

describe("StepCountdownTimer.vue (FE-015)", () => {
  it("renders formatted time correctly", () => {
    const wrapper = mount(StepCountdownTimer, {
      props: {
        durationSeconds: 180
      }
    });

    expect(wrapper.text()).toContain("03:00");
    expect(wrapper.text()).toContain("Start");
  });

  it("counts down when started and emits complete at zero", async () => {
    vi.useFakeTimers();

    const wrapper = mount(StepCountdownTimer, {
      props: {
        durationSeconds: 3,
        autoStart: true
      }
    });

    expect(wrapper.text()).toContain("00:03");

    // Advance 1 second
    vi.advanceTimersByTime(1000);
    await wrapper.vm.$nextTick();
    expect(wrapper.text()).toContain("00:02");

    // Advance 2 more seconds -> completes
    vi.advanceTimersByTime(2000);
    await wrapper.vm.$nextTick();
    expect(wrapper.text()).toContain("00:00");
    expect(wrapper.emitted("complete")).toBeTruthy();
    expect(wrapper.text()).toContain("Completed");

    vi.useRealTimers();
  });

  it("pauses and resumes countdown", async () => {
    vi.useFakeTimers();

    const wrapper = mount(StepCountdownTimer, {
      props: {
        durationSeconds: 10,
        autoStart: true
      }
    });

    vi.advanceTimersByTime(2000);
    await wrapper.vm.$nextTick();
    expect(wrapper.text()).toContain("00:08");

    // Pause
    const pauseBtn = wrapper.findAll("button").find((b) => b.text().includes("Pause"));
    await pauseBtn?.trigger("click");

    vi.advanceTimersByTime(3000);
    await wrapper.vm.$nextTick();
    // Should still be at 00:08
    expect(wrapper.text()).toContain("00:08");

    // Resume
    const resumeBtn = wrapper.findAll("button").find((b) => b.text().includes("Resume"));
    await resumeBtn?.trigger("click");

    vi.advanceTimersByTime(2000);
    await wrapper.vm.$nextTick();
    expect(wrapper.text()).toContain("00:06");

    vi.useRealTimers();
  });
});
