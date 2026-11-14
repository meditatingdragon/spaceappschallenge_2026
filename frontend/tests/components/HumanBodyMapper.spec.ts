import { describe, it, expect } from "vitest";
import { mount } from "@vue/test-utils";
import HumanBodyMapper from "~/components/assessment/HumanBodyMapper.vue";

describe("HumanBodyMapper.vue (FE-014)", () => {
  it("renders all 5 anatomical regions in vector SVG", () => {
    const wrapper = mount(HumanBodyMapper, {
      props: {
        modelValue: []
      }
    });

    expect(wrapper.find("[data-testid='region-head_ocular']").exists()).toBe(true);
    expect(wrapper.find("[data-testid='region-cardiopulmonary']").exists()).toBe(true);
    expect(wrapper.find("[data-testid='region-spine_core']").exists()).toBe(true);
    expect(wrapper.find("[data-testid='region-upper_extremity']").exists()).toBe(true);
    expect(wrapper.find("[data-testid='region-lower_extremity']").exists()).toBe(true);
  });

  it("selects region when clicked and displays spaceflight hazards", async () => {
    const wrapper = mount(HumanBodyMapper, {
      props: {
        modelValue: []
      }
    });

    const chestRegion = wrapper.find("[data-testid='region-cardiopulmonary']");
    await chestRegion.trigger("click");

    expect(wrapper.emitted("selectRegion")).toBeTruthy();
    expect(wrapper.emitted("selectRegion")![0]).toEqual(["cardiopulmonary"]);

    expect(wrapper.text()).toContain("Chest, Heart & Pulmonary");
    expect(wrapper.text()).toContain("HRP: HOSTILE_CLOSED_ENVIRONMENT");
    expect(wrapper.text()).toContain("Cabin ppCO2 accumulation");
  });

  it("toggles symptoms on checkbox click and emits update:modelValue", async () => {
    const wrapper = mount(HumanBodyMapper, {
      props: {
        modelValue: []
      }
    });

    // Default region is head_ocular
    expect(wrapper.text()).toContain("Head, Eyes & Sinuses");

    // Click the SANS symptom row
    const symptomRow = wrapper.findAll(".cursor-pointer").find((el) =>
      el.text().includes("Ocular Pressure / Head Fullness (SANS)")
    );
    expect(symptomRow).toBeDefined();

    await symptomRow!.trigger("click");

    expect(wrapper.emitted("update:modelValue")).toBeTruthy();
    expect(wrapper.emitted("update:modelValue")![0]).toEqual([["SANS_OCULAR_PRESSURE"]]);
  });

  it("applies flagged styling when region ID is present in flaggedRegions prop", () => {
    const wrapper = mount(HumanBodyMapper, {
      props: {
        modelValue: [],
        flaggedRegions: ["spine_core"]
      }
    });

    const spineGroup = wrapper.find("[data-testid='region-spine_core']");
    expect(spineGroup.classes()).toContain("animate-pulse");
    expect(spineGroup.classes()).toContain("stroke-red-400");
  });
});
