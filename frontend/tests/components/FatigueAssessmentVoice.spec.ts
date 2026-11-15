import { describe, it, expect, vi, beforeEach } from "vitest";
import { ref } from "vue";
import { mount } from "@vue/test-utils";
import { setActivePinia, createPinia } from "pinia";
import FatigueAssessmentPage from "~/pages/assessments/fatigue.vue";

const mockSubmitFatigue = vi.fn().mockResolvedValue({
  id: "fatigue-voice-01",
  assessment_type: "FATIGUE",
  fatigue_index_score: 32.5
});

vi.mock("~/composables/useAssessments", () => ({
  useAssessments: () => ({
    submitFatigue: mockSubmitFatigue,
    latestResult: ref(null),
    isSubmitting: ref(false),
    errorDetail: ref(null)
  })
}));

const mockToggleDictation = vi.fn();
const mockIsListening = ref(false);

vi.mock("~/composables/useVoiceAssistant", () => ({
  useVoiceAssistant: () => ({
    isListening: mockIsListening,
    toggleDictation: mockToggleDictation,
    activeCrewMemberId: ref(""),
    activeMissionId: ref("")
  })
}));

describe("FatigueAssessmentPage Voice Dictation Integration (FE-024)", () => {
  beforeEach(() => {
    setActivePinia(createPinia());
    vi.restoreAllMocks();
    mockSubmitFatigue.mockClear();
    mockToggleDictation.mockClear();
    mockIsListening.value = false;
  });

  it("renders the Voice Dictation button in Section 1 header and toggles dictation", async () => {
    mockIsListening.value = false;
    const wrapper = mount(FatigueAssessmentPage, {
      global: {
        stubs: {
          Brain: true,
          Moon: true,
          Zap: true,
          ArrowRight: true,
          AlertCircle: true,
          Mic: true,
          MicOff: true,
          VitalInputField: true,
          ReactionTimeTester: true,
          ReadinessScoreCard: true
        }
      }
    });

    const voiceBtn = wrapper.find("button[title='Toggle in-page voice fatigue dictation']");
    expect(voiceBtn.exists()).toBe(true);
    expect(voiceBtn.text()).toContain("Voice Dictation");

    await voiceBtn.trigger("click");
    expect(mockToggleDictation).toHaveBeenCalled();

    // Verify listening state
    mockIsListening.value = true;
    await wrapper.vm.$nextTick();
    expect(voiceBtn.text()).toContain("Listening...");
  });

  it("populates fatigue metrics reactively, triggers purple pulse highlight, and dynamically updates sleep debt", async () => {
    vi.useFakeTimers();

    const wrapper = mount(FatigueAssessmentPage, {
      global: {
        stubs: {
          Brain: true,
          Moon: true,
          Zap: true,
          ArrowRight: true,
          AlertCircle: true,
          Mic: true,
          MicOff: true,
          VitalInputField: true,
          ReactionTimeTester: true,
          ReadinessScoreCard: true
        }
      }
    });

    // Baseline target is 8.0 hrs if no astronaut selected
    const vm = wrapper.vm as any;
    expect(vm.sleepDebt).toBe("1.0"); // 8.0 - 7.0 = 1.0

    window.dispatchEvent(
      new CustomEvent("fatigue-vitals-batch-recorded", {
        detail: {
          sleep_hours_logged: 5.5,
          sleep_quality_rating: 6,
          subjective_fatigue: 7,
          reaction_time_ms: 285
        }
      })
    );

    await wrapper.vm.$nextTick();

    // Verify form state populated
    expect(vm.form.sleep_hours_logged).toBe(5.5);
    expect(vm.form.sleep_quality_rating).toBe(6);
    expect(vm.form.subjective_fatigue).toBe(7);
    expect(vm.form.reaction_time_ms).toBe(285);

    // Dynamic sleep debt recalculated (8.0 - 5.5 = 2.5)
    expect(vm.sleepDebt).toBe("2.5");

    // Verify purple glow rings
    const highlightedCards = wrapper.findAll(".ring-2.ring-purple-400");
    expect(highlightedCards.length).toBeGreaterThan(0);

    // Fast forward past 2 seconds (highlight duration)
    vi.advanceTimersByTime(2100);
    await wrapper.vm.$nextTick();

    const clearedCards = wrapper.findAll(".ring-2.ring-purple-400");
    expect(clearedCards.length).toBe(0);

    vi.useRealTimers();
  });

  it("triggers form submission when submit-fatigue-requested event is received", async () => {
    const wrapper = mount(FatigueAssessmentPage, {
      global: {
        stubs: {
          Brain: true,
          Moon: true,
          Zap: true,
          ArrowRight: true,
          AlertCircle: true,
          Mic: true,
          MicOff: true,
          VitalInputField: true,
          ReactionTimeTester: true,
          ReadinessScoreCard: true
        }
      }
    });

    (wrapper.vm as any).form.crew_member_id = "cm-apollo-1";
    (wrapper.vm as any).form.mission_id = "m-artemis-3";

    window.dispatchEvent(new CustomEvent("submit-fatigue-requested"));
    await wrapper.vm.$nextTick();

    expect(mockSubmitFatigue).toHaveBeenCalled();
  });
});
