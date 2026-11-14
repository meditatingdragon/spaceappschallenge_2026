import { describe, it, expect, vi, beforeEach } from "vitest";
import { useVoiceAssistant } from "~/composables/useVoiceAssistant";

describe("useVoiceAssistant Coaching & Autofill (FE-016)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("activates coaching mode state upon receiving COACHING_MODE tool action", () => {
    const assistant = useVoiceAssistant();

    assistant.executeToolActions([
      {
        action: "COACHING_MODE",
        vital_type: "tonometry_iop",
        step_number: 1,
        total_steps: 5,
        step_title: "Equipment Preparation",
        timed_seconds: null
      }
    ]);

    expect(assistant.isCoachingActive.value).toBe(true);
    expect(assistant.coachingVitalType.value).toBe("tonometry_iop");
    expect(assistant.coachingCurrentStep.value).toBe(1);
    expect(assistant.coachingTotalSteps.value).toBe(5);
    expect(assistant.coachingStepTitle.value).toBe("Equipment Preparation");
    expect(assistant.isWidgetOpen.value).toBe(true);
  });

  it("dispatches vital-recorded event on window when RECORD_VITAL action received", () => {
    const assistant = useVoiceAssistant();

    const dispatchSpy = vi.spyOn(window, "dispatchEvent");

    assistant.executeToolActions([
      {
        action: "RECORD_VITAL",
        vital_type: "tonometry_iop",
        data: {
          iop_right_eye_mmhg: 23.4,
          iop_left_eye_mmhg: 22.8
        }
      }
    ]);

    expect(dispatchSpy).toHaveBeenCalledTimes(1);
    const eventArg = dispatchSpy.mock.calls[0][0] as CustomEvent;
    expect(eventArg.type).toBe("vital-recorded");
    expect(eventArg.detail).toEqual({
      vital_type: "tonometry_iop",
      data: {
        iop_right_eye_mmhg: 23.4,
        iop_left_eye_mmhg: 22.8
      }
    });

    dispatchSpy.mockRestore();
  });

  it("resets coaching state when exitCoaching is invoked", () => {
    const assistant = useVoiceAssistant();

    assistant.isCoachingActive.value = true;
    assistant.coachingVitalType.value = "tonometry_iop";
    assistant.coachingCurrentStep.value = 3;

    assistant.exitCoaching();

    expect(assistant.isCoachingActive.value).toBe(false);
    expect(assistant.coachingVitalType.value).toBeNull();
    expect(assistant.coachingCurrentStep.value).toBe(1);
  });
});
