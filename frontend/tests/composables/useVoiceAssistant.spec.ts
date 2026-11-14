import { describe, it, expect, vi, beforeEach } from "vitest";
import { ref } from "vue";

(global as any).ref = ref;
(global as any).useRouter = () => ({ push: vi.fn() });
(global as any).useRuntimeConfig = () => ({
  public: { apiBaseUrl: "http://localhost:8000" }
});

describe("useVoiceAssistant", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("handles fallback gracefully when SpeechRecognition is undefined", async () => {
    // Ensure window.SpeechRecognition and webkitSpeechRecognition are undefined
    delete (window as any).SpeechRecognition;
    delete (window as any).webkitSpeechRecognition;

    const { useVoiceAssistant } = await import("~/composables/useVoiceAssistant");
    const assistant = useVoiceAssistant();

    expect(assistant.isSupported.value).toBe(false);
    expect(assistant.isListening.value).toBe(false);

    // Calling startListening does not crash
    assistant.startListening();
    expect(assistant.isListening.value).toBe(false);
  });
});
