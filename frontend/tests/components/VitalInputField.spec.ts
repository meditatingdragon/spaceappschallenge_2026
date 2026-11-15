import { describe, it, expect } from "vitest";
import { mount } from "@vue/test-utils";
import VitalInputField from "~/components/assessment/VitalInputField.vue";

describe("VitalInputField.vue (FE-018, FE-019)", () => {
  it("renders label, unit, helper text, and baseline correctly", () => {
    const wrapper = mount(VitalInputField, {
      props: {
        modelValue: 68,
        label: "Resting Heart Rate",
        unit: "bpm",
        baseline: 65,
        helperText: "Optical bio-harness"
      }
    });

    expect(wrapper.text()).toContain("Resting Heart Rate");
    expect(wrapper.text()).toContain("bpm");
    expect(wrapper.text()).toContain("Base: 65 bpm");
    expect(wrapper.text()).toContain("Optical bio-harness");
  });

  it("renders nominal delta badge in emerald when within tolerance", () => {
    const wrapper = mount(VitalInputField, {
      props: {
        modelValue: 68,
        label: "Resting Heart Rate",
        unit: "bpm",
        baseline: 65,
        step: 1
      }
    });

    const badge = wrapper.find("span.bg-emerald-950\\/80");
    expect(badge.exists()).toBe(true);
    expect(badge.text()).toBe("+3");
  });

  it("renders divergent delta badge in amber when outside tolerance", () => {
    const wrapper = mount(VitalInputField, {
      props: {
        modelValue: 95,
        label: "Resting Heart Rate",
        unit: "bpm",
        baseline: 65,
        step: 1
      }
    });

    const badge = wrapper.find("span.bg-amber-950\\/80");
    expect(badge.exists()).toBe(true);
    expect(badge.text()).toBe("+30");
  });

  it("emits openGuidance when guidance icon button is clicked", async () => {
    const wrapper = mount(VitalInputField, {
      props: {
        modelValue: 68,
        label: "Resting Heart Rate",
        unit: "bpm",
        guidanceType: "heart_rate"
      }
    });

    const guidanceBtn = wrapper.find("button[title*='measurement protocol']");
    expect(guidanceBtn.exists()).toBe(true);

    await guidanceBtn.trigger("click");
    expect(wrapper.emitted("openGuidance")?.[0]).toEqual(["heart_rate"]);
  });

  it("increments and decrements numeric value via steppers", async () => {
    const wrapper = mount(VitalInputField, {
      props: {
        modelValue: 68,
        label: "Resting Heart Rate",
        unit: "bpm",
        min: 40,
        max: 180,
        step: 1
      }
    });

    const decBtn = wrapper.find("button[aria-label='Decrease value']");
    const incBtn = wrapper.find("button[aria-label='Increase value']");

    await decBtn.trigger("click");
    expect(wrapper.emitted("update:modelValue")?.[0]).toEqual([67]);

    await incBtn.trigger("click");
    expect(wrapper.emitted("update:modelValue")?.[1]).toEqual([69]);
  });

  it("respects fractional steps for core body temperature", async () => {
    const wrapper = mount(VitalInputField, {
      props: {
        modelValue: 36.8,
        label: "Core Body Temp",
        unit: "°C",
        min: 35.0,
        max: 42.0,
        step: 0.1
      }
    });

    const incBtn = wrapper.find("button[aria-label='Increase value']");
    await incBtn.trigger("click");
    expect(wrapper.emitted("update:modelValue")?.[0]).toEqual([36.9]);
  });

  it("disables stepper buttons at min and max bounds", () => {
    const wrapper = mount(VitalInputField, {
      props: {
        modelValue: 40,
        label: "Resting Heart Rate",
        unit: "bpm",
        min: 40,
        max: 180
      }
    });

    const decBtn = wrapper.find("button[aria-label='Decrease value']");
    expect(decBtn.attributes("disabled")).toBeDefined();

    const incBtn = wrapper.find("button[aria-label='Increase value']");
    expect(incBtn.attributes("disabled")).toBeUndefined();
  });

  it("displays out of range alert when value exceeds max", () => {
    const wrapper = mount(VitalInputField, {
      props: {
        modelValue: 195,
        label: "Resting Heart Rate",
        unit: "bpm",
        min: 40,
        max: 180
      }
    });

    expect(wrapper.text()).toContain("Value outside normal clinical parameters");
  });
});
