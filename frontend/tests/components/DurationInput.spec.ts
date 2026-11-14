import { describe, it, expect } from "vitest";
import { mount } from "@vue/test-utils";
import DurationInput from "~/components/mission/DurationInput.vue";

describe("DurationInput Component", () => {
  it("initializes with default days and hours or modelValue", () => {
    const wrapper = mount(DurationInput, {
      props: {
        modelValue: 336 // 14 days * 24
      }
    });

    const daysInput = wrapper.find<HTMLInputElement>('[data-testid="duration-days-input"]');
    const hoursInput = wrapper.find<HTMLInputElement>('[data-testid="duration-hours-input"]');
    const totalInput = wrapper.find<HTMLInputElement>('[data-testid="duration-total-hours-input"]');

    expect(Number(daysInput.element.value)).toBe(14);
    expect(Number(hoursInput.element.value)).toBe(0);
    expect(Number(totalInput.element.value)).toBe(336);
  });

  it("calculates 516 total hours when entering 21 days and 12 hours", async () => {
    const wrapper = mount(DurationInput, {
      props: {
        modelValue: 0
      }
    });

    const daysInput = wrapper.find<HTMLInputElement>('[data-testid="duration-days-input"]');
    const hoursInput = wrapper.find<HTMLInputElement>('[data-testid="duration-hours-input"]');

    await daysInput.setValue(21);
    await hoursInput.setValue(12);

    const emitted = wrapper.emitted("update:modelValue");
    expect(emitted).toBeTruthy();
    const lastEmit = emitted![emitted!.length - 1];
    expect(lastEmit[0]).toBe(516);

    const banner = wrapper.find('[data-testid="duration-display-banner"]');
    expect(banner.text()).toContain("21 days, 12 hours (516 total hours stored)");
  });

  it("updates days to 3 and hours to 0 when entering 72 total hours", async () => {
    const wrapper = mount(DurationInput, {
      props: {
        modelValue: 24
      }
    });

    const totalInput = wrapper.find<HTMLInputElement>('[data-testid="duration-total-hours-input"]');
    await totalInput.setValue(72);

    const emitted = wrapper.emitted("update:modelValue");
    expect(emitted).toBeTruthy();
    const lastEmit = emitted![emitted!.length - 1];
    expect(lastEmit[0]).toBe(72);

    const daysInput = wrapper.find<HTMLInputElement>('[data-testid="duration-days-input"]');
    const hoursInput = wrapper.find<HTMLInputElement>('[data-testid="duration-hours-input"]');
    expect(Number(daysInput.element.value)).toBe(3);
    expect(Number(hoursInput.element.value)).toBe(0);
  });
});
