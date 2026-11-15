import { describe, it, expect, vi, beforeEach } from "vitest";
import { ref } from "vue";
import { mount } from "@vue/test-utils";
import { setActivePinia, createPinia } from "pinia";
import EVAAssessmentPage from "~/pages/assessments/eva.vue";

const mockSubmitEVA = vi.fn().mockResolvedValue({
  id: "eva-voice-01",
  assessment_type: "EVA",
  clearance_status: "PASS"
});

vi.mock("~/composables/useAssessments", () => ({
  useAssessments: () => ({
    submitEVA: mockSubmitEVA,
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

describe("EVAAssessmentPage Voice Dictation Integration (FE-023)", () => {
  beforeEach(() => {
    setActivePinia(createPinia());
    vi.restoreAllMocks();
    mockSubmitEVA.mockClear();
    mockToggleDictation.mockClear();
    mockIsListening.value = false;
  });

  it("renders the Voice Dictation button in Section 1 header and toggles dictation", async () => {
    mockIsListening.value = false;
    const wrapper = mount(EVAAssessmentPage, {
      global: {
        stubs: {
          ShieldCheck: true,
          AlertTriangle: true,
          ArrowRight: true,
          BookOpen: true,
          Mic: true,
          MicOff: true,
          VitalInputField: true,
          ReadinessScoreCard: true,
          MeasurementGuideModal: true,
          JointProtocolPanel: true,
          RespiratoryProtocolPanel: true
        }
      }
    });

    const voiceBtn = wrapper.find("button[title='Toggle in-page voice EVA telemetry dictation']");
    expect(voiceBtn.exists()).toBe(true);
    expect(voiceBtn.text()).toContain("Voice Dictation");

    await voiceBtn.trigger("click");
    expect(mockToggleDictation).toHaveBeenCalled();

    // Now simulate listening state
    mockIsListening.value = true;
    await wrapper.vm.$nextTick();
    expect(voiceBtn.text()).toContain("Listening...");
  });

  it("populates EVA telemetry reactively upon eva-vitals-batch-recorded event and triggers pulse highlight", async () => {
    vi.useFakeTimers();

    const wrapper = mount(EVAAssessmentPage, {
      global: {
        stubs: {
          ShieldCheck: true,
          AlertTriangle: true,
          ArrowRight: true,
          BookOpen: true,
          Mic: true,
          MicOff: true,
          VitalInputField: true,
          ReadinessScoreCard: true,
          MeasurementGuideModal: true,
          JointProtocolPanel: true,
          RespiratoryProtocolPanel: true
        }
      }
    });

    window.dispatchEvent(
      new CustomEvent("eva-vitals-batch-recorded", {
        detail: {
          heart_rate: 62,
          systolic_bp: 118,
          diastolic_bp: 76,
          sleep_last_24h: 7.5,
          sleep_last_48h: 15.0,
          recent_radiation_msv: 0.15,
          ear_fullness_sinus_block: true,
          joint_musculoskeletal_pain: true
        }
      })
    );

    await wrapper.vm.$nextTick();

    // Verify form state populated
    const vm = wrapper.vm as any;
    expect(vm.form.heart_rate).toBe(62);
    expect(vm.form.systolic_bp).toBe(118);
    expect(vm.form.diastolic_bp).toBe(76);
    expect(vm.form.sleep_last_24h).toBe(7.5);
    expect(vm.form.sleep_last_48h).toBe(15.0);
    expect(vm.form.recent_radiation_msv).toBe(0.15);
    expect(vm.form.ear_fullness_sinus_block).toBe(true);
    expect(vm.form.joint_musculoskeletal_pain).toBe(true);

    // Verify JointProtocolPanel is uncollapsed when joint pain is true
    expect(vm.isJointProtocolActive).toBe(true);

    // Verify glowing emerald rings
    const highlightedCards = wrapper.findAll(".ring-2.ring-emerald-400");
    expect(highlightedCards.length).toBeGreaterThan(0);

    // Fast forward past 2 seconds (highlight duration)
    vi.advanceTimersByTime(2100);
    await wrapper.vm.$nextTick();

    const clearedCards = wrapper.findAll(".ring-2.ring-emerald-400");
    expect(clearedCards.length).toBe(0);

    vi.useRealTimers();
  });

  it("triggers form submission when submit-eva-requested event is received", async () => {
    const wrapper = mount(EVAAssessmentPage, {
      global: {
        stubs: {
          ShieldCheck: true,
          AlertTriangle: true,
          ArrowRight: true,
          BookOpen: true,
          Mic: true,
          MicOff: true,
          VitalInputField: true,
          ReadinessScoreCard: true,
          MeasurementGuideModal: true,
          JointProtocolPanel: true,
          RespiratoryProtocolPanel: true
        }
      }
    });

    (wrapper.vm as any).form.crew_member_id = "cm-apollo-1";
    (wrapper.vm as any).form.mission_id = "m-artemis-3";

    window.dispatchEvent(new CustomEvent("submit-eva-requested"));
    await wrapper.vm.$nextTick();

    expect(mockSubmitEVA).toHaveBeenCalled();
  });
});
