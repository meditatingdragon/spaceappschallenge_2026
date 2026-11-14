import { describe, it, expect } from "vitest";
import { mount } from "@vue/test-utils";
import TelemetryBadge from "~/components/layout/TelemetryBadge.vue";

describe("TelemetryBadge.vue", () => {
  it("renders nominal status badge with green styling", () => {
    const wrapper = mount(TelemetryBadge, {
      props: {
        status: "NOMINAL",
        pulse: true
      }
    });

    expect(wrapper.text()).toContain("NOMINAL");
    expect(wrapper.classes()).toContain("text-emerald-400");
  });

  it("renders critical status badge with red styling", () => {
    const wrapper = mount(TelemetryBadge, {
      props: {
        status: "CRITICAL",
        pulse: true
      }
    });

    expect(wrapper.text()).toContain("CRITICAL");
    expect(wrapper.classes()).toContain("text-red-400");
  });

  it("renders advisory status badge with amber styling", () => {
    const wrapper = mount(TelemetryBadge, {
      props: {
        status: "ADVISORY",
        pulse: false
      }
    });

    expect(wrapper.text()).toContain("ADVISORY");
    expect(wrapper.classes()).toContain("text-amber-400");
    expect(wrapper.find(".animate-pulse").exists()).toBe(false);
  });
});
