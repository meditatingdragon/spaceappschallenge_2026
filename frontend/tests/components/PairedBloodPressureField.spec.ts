import { describe, it, expect } from "vitest";
import { mount } from "@vue/test-utils";
import PairedBloodPressureField from "~/components/assessment/PairedBloodPressureField.vue";

describe("PairedBloodPressureField.vue (FE-017, FE-018, FE-019)", () => {
  it("renders systolic and diastolic values and unit correctly", () => {
    const wrapper = mount(PairedBloodPressureField, {
      props: {
        systolicValue: 120,
        diastolicValue: 80,
        baselineSystolic: 120,
        baselineDiastolic: 80
      }
    });

    const inputs = wrapper.findAll("input[type='number']");
    expect(inputs).toHaveLength(2);
    expect((inputs[0].element as HTMLInputElement).value).toBe("120");
    expect((inputs[1].element as HTMLInputElement).value).toBe("80");
    expect(wrapper.text()).toContain("mmHg");
    expect(wrapper.text()).toContain("Base: 120/80");
  });

  it("emits update events when typing in systolic or diastolic inputs", async () => {
    const wrapper = mount(PairedBloodPressureField, {
      props: {
        systolicValue: 120,
        diastolicValue: 80
      }
    });

    const inputs = wrapper.findAll("input[type='number']");

    await inputs[0].setValue("125");
    expect(wrapper.emitted("update:systolicValue")?.[0]).toEqual([125]);

    await inputs[1].setValue("85");
    expect(wrapper.emitted("update:diastolicValue")?.[0]).toEqual([85]);
  });

  it("displays coherence warning when systolic <= diastolic", async () => {
    const wrapper = mount(PairedBloodPressureField, {
      props: {
        systolicValue: 80,
        diastolicValue: 80
      }
    });

    expect(wrapper.text()).toContain("Systolic must exceed diastolic");

    // Also when inverted
    await wrapper.setProps({
      systolicValue: 75,
      diastolicValue: 90
    });
    expect(wrapper.text()).toContain("Systolic must exceed diastolic");

    // Nominal
    await wrapper.setProps({
      systolicValue: 120,
      diastolicValue: 80
    });
    expect(wrapper.text()).not.toContain("Systolic must exceed diastolic");
  });

  it("emits openGuidance with 'blood_pressure' when guidance button is clicked", async () => {
    const wrapper = mount(PairedBloodPressureField, {
      props: {
        systolicValue: 120,
        diastolicValue: 80,
        guidanceType: "blood_pressure"
      }
    });

    const guidanceBtn = wrapper.find("button[title*='Blood Pressure measurement protocol']");
    expect(guidanceBtn.exists()).toBe(true);

    await guidanceBtn.trigger("click");
    expect(wrapper.emitted("openGuidance")?.[0]).toEqual(["blood_pressure"]);
  });

  it("shows out of range alert when systolic is outside clinical parameters", () => {
    const wrapper = mount(PairedBloodPressureField, {
      props: {
        systolicValue: 240,
        diastolicValue: 80
      }
    });

    expect(wrapper.text()).toContain("Systolic outside normal parameters");
  });

  it("shows out of range alert when diastolic is outside clinical parameters", () => {
    const wrapper = mount(PairedBloodPressureField, {
      props: {
        systolicValue: 120,
        diastolicValue: 35
      }
    });

    expect(wrapper.text()).toContain("Diastolic outside normal parameters");
  });

  it("renders reactive delta badge when values differ from baseline", () => {
    const wrapper = mount(PairedBloodPressureField, {
      props: {
        systolicValue: 125,
        diastolicValue: 82,
        baselineSystolic: 120,
        baselineDiastolic: 80
      }
    });

    expect(wrapper.text()).toContain("+5/+2");
  });
});
