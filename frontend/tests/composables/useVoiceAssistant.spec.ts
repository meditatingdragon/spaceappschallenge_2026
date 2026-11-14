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
});
