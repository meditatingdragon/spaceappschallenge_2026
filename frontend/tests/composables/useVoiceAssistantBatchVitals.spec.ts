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
});
