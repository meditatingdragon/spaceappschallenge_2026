import { describe, it, expect } from "vitest";
import { mount } from "@vue/test-utils";
import MeasurementGuideModal from "~/components/assessment/MeasurementGuideModal.vue";

describe("MeasurementGuideModal.vue (FE-015)", () => {
  it("does not render when isOpen is false", () => {
    const wrapper = mount(MeasurementGuideModal, {
      props: {
        isOpen: false,
        vitalType: "tonometry_iop"
      }
    });

    expect(wrapper.find("[role='dialog']").exists()).toBe(false);
  });

  it("renders step 1 and equipment checklist for tonometry_iop", () => {
    const wrapper = mount(MeasurementGuideModal, {
      props: {
        isOpen: true,
        vitalType: "tonometry_iop"
      }
    });

    expect(wrapper.find("[role='dialog']").exists()).toBe(true);
    expect(wrapper.text()).toContain("Rebound Tonometry (Intraocular Pressure)");
    expect(wrapper.text()).toContain("HRP: SANS_NEURO_OCULAR");
    expect(wrapper.text()).toContain("Sterile Probe Loading");
    expect(wrapper.text()).toContain("Required Kit & Tools:");
    expect(wrapper.text()).toContain("Handheld Rebound Tonometer");
  });

  it("advances to next step on Next Step button click", async () => {
    const wrapper = mount(MeasurementGuideModal, {
      props: {
        isOpen: true,
        vitalType: "tonometry_iop"
      }
    });

    expect(wrapper.text()).toContain("Step 1 of 5");
    expect(wrapper.text()).toContain("Sterile Probe Loading");

    const nextBtn = wrapper.findAll("button").find((b) => b.text().includes("Next Step"));
    expect(nextBtn).toBeDefined();
    await nextBtn!.trigger("click");

    expect(wrapper.text()).toContain("Step 2 of 5");
    expect(wrapper.text()).toContain("Astronaut Seated Stabilization");
  });

  it("emits close when X button is clicked", async () => {
    const wrapper = mount(MeasurementGuideModal, {
      props: {
        isOpen: true,
        vitalType: "tonometry_iop"
      }
    });

    const closeBtn = wrapper.find("button[aria-label='Close guidance modal']");
    await closeBtn.trigger("click");

    expect(wrapper.emitted("close")).toBeTruthy();
  });
});
