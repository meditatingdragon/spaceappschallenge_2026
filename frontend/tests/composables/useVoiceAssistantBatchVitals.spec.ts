import { describe, it, expect, vi, beforeEach } from "vitest";
import { ref } from "vue";
import { setActivePinia, createPinia } from "pinia";

(global as any).ref = ref;
const pushMock = vi.fn();
(global as any).useRouter = () => ({ push: pushMock });
(global as any).useRuntimeConfig = () => ({
  public: { apiBaseUrl: "http://localhost:8000" }
});

describe("useVoiceAssistantBatchVitals (FE-020, FE-021)", () => {
  let speakMock: any;
  let cancelMock: any;
  let oscInstances: any[];
  let mockAudioContext: any;

  beforeEach(() => {
    setActivePinia(createPinia());
    vi.restoreAllMocks();
    pushMock.mockClear();

    speakMock = vi.fn();
    cancelMock = vi.fn();
    (window as any).speechSynthesis = {
      speak: speakMock,
      cancel: cancelMock
    };
    (window as any).SpeechSynthesisUtterance = function (text: string) {
      return { text };
    };

    oscInstances = [];
    mockAudioContext = vi.fn().mockImplementation(() => ({
      currentTime: 10,
      destination: {},
      createOscillator: vi.fn().mockImplementation(() => {
        const osc = {
          type: "",
          frequency: { setValueAtTime: vi.fn() },
          connect: vi.fn(),
          start: vi.fn(),
          stop: vi.fn()
        };
        oscInstances.push(osc);
        return osc;
      }),
      createGain: vi.fn().mockImplementation(() => ({
        gain: {
          setValueAtTime: vi.fn(),
          exponentialRampToValueAtTime: vi.fn()
        },
        connect: vi.fn()
      }))
    }));
    (window as any).AudioContext = mockAudioContext;
  });

  it("dispatches vitals-batch-recorded and uses verbal_confirmation from payload", async () => {
    const dispatchEventSpy = vi.spyOn(window, "dispatchEvent");
    const { useVoiceAssistant } = await import("~/composables/useVoiceAssistant");
    const assistant = useVoiceAssistant();

    const payload = {
      heart_rate: 72,
      body_temperature: 37.0,
      verbal_confirmation: "Logged heart rate 72 bpm and temperature 37.0 degrees."
    };

    assistant.executeToolActions([
      {
        action: "BATCH_RECORD_VITALS",
        payload
      }
    ]);

    expect(dispatchEventSpy).toHaveBeenCalled();
    const event = dispatchEventSpy.mock.calls.find(
      (c) => (c[0] as CustomEvent).type === "vitals-batch-recorded"
    )?.[0] as CustomEvent;
    expect(event.detail.heart_rate).toBe(72);
    expect(event.detail.body_temperature).toBe(37.0);

    expect(speakMock).toHaveBeenCalled();
    const spokenUtterance = speakMock.mock.calls[0][0];
    expect(spokenUtterance.text).toBe("Logged heart rate 72 bpm and temperature 37.0 degrees.");
  });

  it("builds verbal summary automatically if payload has no summary string", async () => {
    const { useVoiceAssistant } = await import("~/composables/useVoiceAssistant");
    const assistant = useVoiceAssistant();

    assistant.executeToolActions([
      {
        action: "BATCH_RECORD_VITALS",
        payload: {
          heart_rate: 64,
          systolic_bp: 115,
          diastolic_bp: 75,
          blood_glucose: 90,
          sleep_hours: 8,
          mood_score: 8
        }
      }
    ]);

    expect(speakMock).toHaveBeenCalled();
    const spokenUtterance = speakMock.mock.calls[0][0];
    expect(spokenUtterance.text).toContain("heart rate 64 bpm");
    expect(spokenUtterance.text).toContain("blood pressure 115 over 75");
    expect(spokenUtterance.text).toContain("blood glucose 90");
    expect(spokenUtterance.text).toContain("sleep 8 hours");
    expect(spokenUtterance.text).toContain("mood score 8");
  });

  it("handles AudioContext gracefully if not supported or throws", async () => {
    delete (window as any).AudioContext;
    delete (window as any).webkitAudioContext;

    const { useVoiceAssistant } = await import("~/composables/useVoiceAssistant");
    const assistant = useVoiceAssistant();

    expect(() => {
      assistant.playConfirmationChime();
    }).not.toThrow();
  });

  it("handles BATCH_RECORD_EVA_VITALS and SUBMIT_EVA_ASSESSMENT (FE-023)", async () => {
    const dispatchEventSpy = vi.spyOn(window, "dispatchEvent");
    const { useVoiceAssistant } = await import("~/composables/useVoiceAssistant");
    const assistant = useVoiceAssistant();

    const evaPayload = {
      heart_rate: 62,
      systolic_bp: 118,
      diastolic_bp: 76,
      sleep_last_24h: 7.5,
      sleep_last_48h: 15.0,
      recent_radiation_msv: 0.15,
      ear_fullness_sinus_block: false,
      joint_musculoskeletal_pain: true,
      verbal_confirmation: "Recorded EVA telemetry: pulse 62 bpm, BP 118/76, joint pain reported."
    };

    assistant.executeToolActions([
      {
        action: "BATCH_RECORD_EVA_VITALS",
        payload: evaPayload
      }
    ]);

    expect(dispatchEventSpy).toHaveBeenCalled();
    const batchEvent = dispatchEventSpy.mock.calls.find(
      (c) => (c[0] as CustomEvent).type === "eva-vitals-batch-recorded"
    )?.[0] as CustomEvent;
    expect(batchEvent).toBeDefined();
    expect(batchEvent.detail.heart_rate).toBe(62);
    expect(batchEvent.detail.joint_musculoskeletal_pain).toBe(true);
    expect(speakMock).toHaveBeenCalled();

    assistant.executeToolActions([
      {
        action: "SUBMIT_EVA_ASSESSMENT",
        payload: { trigger: "voice_submission" }
      }
    ]);

    const submitEvent = dispatchEventSpy.mock.calls.find(
      (c) => (c[0] as CustomEvent).type === "submit-eva-requested"
    )?.[0] as CustomEvent;
    expect(submitEvent).toBeDefined();
  });

  it("builds verbal summary automatically for EVA when verbal_confirmation is missing", async () => {
    const { useVoiceAssistant } = await import("~/composables/useVoiceAssistant");
    const assistant = useVoiceAssistant();

    assistant.executeToolActions([
      {
        action: "BATCH_RECORD_EVA_VITALS",
        payload: {
          heart_rate: 60,
          systolic_bp: 120,
          diastolic_bp: 80,
          sleep_last_24h: 8.0,
          sleep_last_48h: 16.0,
          recent_radiation_msv: 0.1,
          ear_fullness_sinus_block: true,
          joint_musculoskeletal_pain: false
        }
      }
    ]);

    expect(speakMock).toHaveBeenCalled();
    const spokenUtterance = speakMock.mock.calls[0][0];
    expect(spokenUtterance.text).toContain("heart rate 60 bpm");
    expect(spokenUtterance.text).toContain("blood pressure 120 over 80");
    expect(spokenUtterance.text).toContain("sleep last 24 hours 8 hours");
    expect(spokenUtterance.text).toContain("dosimeter 0.1 mSv");
    expect(spokenUtterance.text).toContain("sinus block reported");
    expect(spokenUtterance.text).toContain("no joint discomfort");
  });

  it("handles BATCH_RECORD_FATIGUE_VITALS and SUBMIT_FATIGUE_ASSESSMENT (FE-024)", async () => {
    const dispatchEventSpy = vi.spyOn(window, "dispatchEvent");
    const { useVoiceAssistant } = await import("~/composables/useVoiceAssistant");
    const assistant = useVoiceAssistant();

    const fatiguePayload = {
      sleep_hours_logged: 6.5,
      sleep_quality_rating: 7,
      subjective_fatigue: 5,
      reaction_time_ms: 260,
      verbal_confirmation: "Logged 6.5h sleep, quality 7, fatigue 5, reaction 260ms."
    };

    assistant.executeToolActions([
      {
        action: "BATCH_RECORD_FATIGUE_VITALS",
        payload: fatiguePayload
      }
    ]);

    expect(dispatchEventSpy).toHaveBeenCalled();
    const batchEvent = dispatchEventSpy.mock.calls.find(
      (c) => (c[0] as CustomEvent).type === "fatigue-vitals-batch-recorded"
    )?.[0] as CustomEvent;
    expect(batchEvent).toBeDefined();
    expect(batchEvent.detail.sleep_hours_logged).toBe(6.5);
    expect(batchEvent.detail.reaction_time_ms).toBe(260);
    expect(speakMock).toHaveBeenCalled();

    assistant.executeToolActions([
      {
        action: "SUBMIT_FATIGUE_ASSESSMENT",
        payload: { trigger: "voice_submission" }
      }
    ]);

    const submitEvent = dispatchEventSpy.mock.calls.find(
      (c) => (c[0] as CustomEvent).type === "submit-fatigue-requested"
    )?.[0] as CustomEvent;
    expect(submitEvent).toBeDefined();
  });

  it("builds verbal summary automatically for Fatigue when verbal_confirmation is missing", async () => {
    const { useVoiceAssistant } = await import("~/composables/useVoiceAssistant");
    const assistant = useVoiceAssistant();

    assistant.executeToolActions([
      {
        action: "BATCH_RECORD_FATIGUE_VITALS",
        payload: {
          sleep_hours_logged: 7.0,
          sleep_quality_rating: 8,
          subjective_fatigue: 3,
          reaction_time_ms: 230
        }
      }
    ]);

    expect(speakMock).toHaveBeenCalled();
    const spokenUtterance = speakMock.mock.calls[0][0];
    expect(spokenUtterance.text).toContain("sleep 7 hours");
    expect(spokenUtterance.text).toContain("sleep quality 8 out of 10");
    expect(spokenUtterance.text).toContain("subjective fatigue 3 out of 10");
    expect(spokenUtterance.text).toContain("reaction latency 230 milliseconds");
  });
});
