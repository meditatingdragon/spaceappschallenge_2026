import { describe, it, expect, vi, beforeEach } from "vitest";
import { ref } from "vue";
import { setActivePinia, createPinia } from "pinia";

(global as any).ref = ref;
const pushMock = vi.fn();
(global as any).useRouter = () => ({ push: pushMock });
(global as any).useRuntimeConfig = () => ({
  public: { apiBaseUrl: "http://localhost:8000" }
});

describe("useVoiceAssistant", () => {
  beforeEach(() => {
    setActivePinia(createPinia());
    vi.restoreAllMocks();
    pushMock.mockClear();
  });

  it("handles fallback gracefully when SpeechRecognition is undefined", async () => {
    delete (window as any).SpeechRecognition;
    delete (window as any).webkitSpeechRecognition;

    const { useVoiceAssistant } = await import("~/composables/useVoiceAssistant");
    const assistant = useVoiceAssistant();

    expect(assistant.isSupported.value).toBe(false);
    expect(assistant.isListening.value).toBe(false);

    assistant.startListening();
    expect(assistant.isListening.value).toBe(false);
  });

  it("injects simulated turn into dialogue history and speaks warning", async () => {
    const speakMock = vi.fn();
    const cancelMock = vi.fn();
    (window as any).speechSynthesis = {
      speak: speakMock,
      cancel: cancelMock
    };
    (window as any).SpeechSynthesisUtterance = function (text: string) {
      return { text };
    };

    const { useVoiceAssistant } = await import("~/composables/useVoiceAssistant");
    const assistant = useVoiceAssistant();
    const initialLength = assistant.dialogueHistory.value.length;

    assistant.injectSimulatedTurn(
      "Commander Nova, your fatigue assessment score is 35.5, classified as NOT_READY."
    );

    expect(assistant.dialogueHistory.value.length).toBe(initialLength + 1);
    const lastTurn = assistant.dialogueHistory.value[assistant.dialogueHistory.value.length - 1];
    expect(lastTurn.role).toBe("ASSISTANT");
    expect(lastTurn.text).toContain("35.5");
    expect(speakMock).toHaveBeenCalled();
  });

  it("executes safe route fallback navigation for custom simulation tool actions", async () => {
    const { useVoiceAssistant } = await import("~/composables/useVoiceAssistant");
    const assistant = useVoiceAssistant();

    // 1. /eclss/telemetry redirects to /dashboard
    assistant.injectSimulatedTurn("ECLSS alert", { navigate: "/eclss/telemetry" });
    expect(pushMock).toHaveBeenCalledWith("/dashboard");

    // 2. /assessments/ultrasound-guide redirects to /assessments/eva
    assistant.injectSimulatedTurn("Ultrasound guide alert", { navigate: "/assessments/ultrasound-guide" });
    expect(pushMock).toHaveBeenCalledWith("/assessments/eva");

    // 3. /assessments/behavioral-health redirects to /assessments/daily
    assistant.injectSimulatedTurn("Behavioral health alert", { navigate: "/assessments/behavioral-health" });
    expect(pushMock).toHaveBeenCalledWith("/assessments/daily");

    // 4. Standard route passes through
    assistant.injectSimulatedTurn("Standard check", { navigate: "/missions" });
    expect(pushMock).toHaveBeenCalledWith("/missions");
  });

  it("handles BATCH_RECORD_VITALS tool action, triggers audio chime, event, and speech synthesis", async () => {
    const speakMock = vi.fn();
    const cancelMock = vi.fn();
    (window as any).speechSynthesis = {
      speak: speakMock,
      cancel: cancelMock
    };
    (window as any).SpeechSynthesisUtterance = function (text: string) {
      return { text };
    };

    // Mock AudioContext
    const oscInstances: any[] = [];
    const mockOscillator = () => {
      const osc = {
        type: "",
        frequency: { setValueAtTime: vi.fn() },
        connect: vi.fn(),
        start: vi.fn(),
        stop: vi.fn()
      };
      oscInstances.push(osc);
      return osc;
    };
    const mockGain = () => ({
      gain: {
        setValueAtTime: vi.fn(),
        exponentialRampToValueAtTime: vi.fn()
      },
      connect: vi.fn()
    });
    const mockAudioContext = vi.fn().mockImplementation(() => ({
      currentTime: 0,
      destination: {},
      createOscillator: vi.fn().mockImplementation(mockOscillator),
      createGain: vi.fn().mockImplementation(mockGain)
    }));
    (window as any).AudioContext = mockAudioContext;

    const dispatchEventSpy = vi.spyOn(window, "dispatchEvent");

    const { useVoiceAssistant } = await import("~/composables/useVoiceAssistant");
    const assistant = useVoiceAssistant();

    const batchPayload = {
      heart_rate: 68,
      systolic_bp: 118,
      diastolic_bp: 76,
      body_temperature: 36.8,
      blood_glucose: 92,
      sleep_hours: 7.5,
      mood_score: 9,
      symptoms: ["NONE"]
    };

    assistant.executeToolActions([
      {
        action: "BATCH_RECORD_VITALS",
        payload: batchPayload
      }
    ]);

    // Verify window event dispatch
    expect(dispatchEventSpy).toHaveBeenCalled();
    const dispatchedEvent = dispatchEventSpy.mock.calls.find(
      (call) => (call[0] as CustomEvent).type === "vitals-batch-recorded"
    )?.[0] as CustomEvent;
    expect(dispatchedEvent).toBeDefined();
    expect(dispatchedEvent.detail).toEqual(batchPayload);

    // Verify Web Audio chime creation
    expect(mockAudioContext).toHaveBeenCalled();
    expect(oscInstances.length).toBe(2);
    expect(oscInstances[0].frequency.setValueAtTime).toHaveBeenCalledWith(523.25, 0);
    expect(oscInstances[1].frequency.setValueAtTime).toHaveBeenCalledWith(659.25, 0.1);

    // Verify verbal readout spoken via SpeechSynthesis
    expect(speakMock).toHaveBeenCalled();
  });

  it("handles SUBMIT_ASSESSMENT tool action and dispatches submit-assessment-requested event", async () => {
    const dispatchEventSpy = vi.spyOn(window, "dispatchEvent");

    const { useVoiceAssistant } = await import("~/composables/useVoiceAssistant");
    const assistant = useVoiceAssistant();

    assistant.executeToolActions([
      {
        action: "SUBMIT_ASSESSMENT",
        payload: { trigger: "voice_submission" }
      }
    ]);

    expect(dispatchEventSpy).toHaveBeenCalled();
    const dispatchedEvent = dispatchEventSpy.mock.calls.find(
      (call) => (call[0] as CustomEvent).type === "submit-assessment-requested"
    )?.[0] as CustomEvent;
    expect(dispatchedEvent).toBeDefined();
    expect(dispatchedEvent.detail).toEqual({ trigger: "voice_submission" });
  });

  it("toggles dictation state using toggleDictation", async () => {
    const { useVoiceAssistant } = await import("~/composables/useVoiceAssistant");
    const assistant = useVoiceAssistant();

    expect(assistant.isListening.value).toBe(false);
    // When recognition is unsupported/null, startListening doesn't change isListening
    assistant.toggleDictation();
    expect(assistant.isListening.value).toBe(false);

    // If already listening, toggleDictation stops listening
    assistant.isListening.value = true;
    assistant.toggleDictation();
    expect(assistant.isListening.value).toBe(false);
  });
});
