import { describe, it, expect } from "vitest";
import { mount } from "@vue/test-utils";
import ApplicationFooter from "~/components/layout/ApplicationFooter.vue";

describe("ApplicationFooter.vue", () => {
  it("renders the footer container", () => {
    const wrapper = mount(ApplicationFooter);
    expect(wrapper.find("[data-testid='application-footer']").exists()).toBe(true);
  });

  it("displays the attribution to SI tools and Google Antigravity", () => {
    const wrapper = mount(ApplicationFooter);
    expect(wrapper.text()).toContain(
      "This application was built with SI tools (Google Antigravity)."
    );
  });

  it("displays the A.S.T.R.A. system branding and challenge reference", () => {
    const wrapper = mount(ApplicationFooter);
    expect(wrapper.text()).toContain("A.S.T.R.A.");
    expect(wrapper.text()).toContain("NASA Space Apps Challenge 2026");
  });
});
