import { describe, it, expect, vi, beforeEach } from "vitest";
import { ref } from "vue";
import { mount } from "@vue/test-utils";
import { setActivePinia, createPinia } from "pinia";
import DailyAssessmentPage from "~/pages/assessments/daily.vue";

const mockSubmitDaily = vi.fn().mockResolvedValue({ id: "eval-voice-01", status: "READY" });

vi.mock("~/composables/useAssessments", () => ({
  useAssessments: () => ({
    submitDaily: mockSubmitDaily,
    fetchTelemetryPreset: vi.fn(),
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

describe("DailyAssessmentPage Voice Dictation Integration (FE-020, FE-021)", () => {
  beforeEach(() => {
    setActivePinia(createPinia());
    vi.restoreAllMocks();
    mockSubmitDaily.mockClear();
    mockToggleDictation.mockClear();
    mockIsListening.value = false;
  });

  it("renders the Voice Dictation button in Section 1 and toggles dictation", async () => {
    mockIsListening.value = false;
    const wrapper = mount(DailyAssessmentPage, {
      global: {
        stubs: {
          HeartPulse: true,
          Zap: true,
          Mic: true,
          MicOff: true,
          VitalInputField: true,
          PairedBloodPressureField: true,
          ReadinessScoreCard: true,
          SymptomCheckGrid: true,
          HumanBodyMapper: true,
          MeasurementGuideModal: true,
          OcularProtocolPanel: true,
          RespiratoryProtocolPanel: true,
          OrthostaticProtocolPanel: true,
          JointProtocolPanel: true
        }
      }
    });

    const voiceBtn = wrapper.find("button[title='Toggle in-page voice telemetry dictation']");
    expect(voiceBtn.exists()).toBe(true);
    expect(voiceBtn.text()).toMatch(/Voice Dictation|Listening/);

    await voiceBtn.trigger("click");
    expect(mockToggleDictation).toHaveBeenCalled();
  });

  it("populates vitals reactively upon vitals-batch-recorded event and triggers pulse highlight", async () => {
    vi.useFakeTimers();

    const wrapper = mount(DailyAssessmentPage, {
      global: {
        stubs: {
          HeartPulse: true,
          Zap: true,
          Mic: true,
          MicOff: true,
          VitalInputField: true,
          PairedBloodPressureField: true,
          ReadinessScoreCard: true,
          SymptomCheckGrid: true,
          HumanBodyMapper: true,
          MeasurementGuideModal: true,
          OcularProtocolPanel: true,
          RespiratoryProtocolPanel: true,
          OrthostaticProtocolPanel: true,
          JointProtocolPanel: true
        }
      }
    });

    window.dispatchEvent(
      new CustomEvent("vitals-batch-recorded", {
        detail: {
          heart_rate: 76,
          systolic_bp: 124,
          diastolic_bp: 82,
          body_temperature: 37.1,
          blood_glucose: 105,
          sleep_hours: 6.5,
          mood_score: 7,
          symptoms: ["SANS_OCULAR_PRESSURE"]
        }
      })
    );

    await wrapper.vm.$nextTick();

    // Verify pulse highlight classes are activated
    const highlightedCards = wrapper.findAll(".ring-2.ring-emerald-400");
    expect(highlightedCards.length).toBeGreaterThan(0);

    // Fast forward past 2 seconds (highlight duration)
    vi.advanceTimersByTime(2100);
    await wrapper.vm.$nextTick();

    const clearedCards = wrapper.findAll(".ring-2.ring-emerald-400");
    expect(clearedCards.length).toBe(0);

    vi.useRealTimers();
  });

  it("triggers submission when submit-assessment-requested event is fired", async () => {
    const wrapper = mount(DailyAssessmentPage, {
      global: {
        stubs: {
          HeartPulse: true,
          Zap: true,
          Mic: true,
          MicOff: true,
          VitalInputField: true,
          PairedBloodPressureField: true,
          ReadinessScoreCard: true,
          SymptomCheckGrid: true,
          HumanBodyMapper: true,
          MeasurementGuideModal: true,
          OcularProtocolPanel: true,
          RespiratoryProtocolPanel: true,
          OrthostaticProtocolPanel: true,
          JointProtocolPanel: true
        }
      }
    });

    // Provide mock crew member & mission selection
    (wrapper.vm as any).form.crew_member_id = "cm-apollo-1";
    (wrapper.vm as any).form.mission_id = "m-artemis-3";

    window.dispatchEvent(new CustomEvent("submit-assessment-requested"));
    await wrapper.vm.$nextTick();

    expect(mockSubmitDaily).toHaveBeenCalled();
  });
});
