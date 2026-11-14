import type {
  DialogueTurn,
  AssistantChatResponse,
  ProactivePrompt,
  AssistantAction
} from "~/types/assistant";
import { useRosterStore } from "~/stores/rosterStore";
import { useDashboardStore } from "~/stores/dashboardStore";

export const useVoiceAssistant = () => {
  const isListening = ref(false);
  const isSpeaking = ref(false);
  const transcript = ref("");
  const dialogueHistory = useState<DialogueTurn[]>("voiceAssistantDialogueHistory", () => []);
  const isSupported = ref(false);
  const proactivePrompts = ref<ProactivePrompt[]>([]);
  const isWidgetOpen = useState<boolean>("voiceAssistantWidgetOpen", () => false);

  // Shared active astronaut & mission context across the application
  const activeCrewMemberId = useState<string>("voiceAssistantCrewMemberId", () => "");
  const activeMissionId = useState<string>("voiceAssistantMissionId", () => "");

  // Hands-free Clinical Vital Coaching State (FE-016)
  const isCoachingActive = useState<boolean>("voiceAssistantIsCoaching", () => false);
  const coachingVitalType = useState<string | null>("voiceAssistantCoachingVitalType", () => null);
  const coachingCurrentStep = useState<number>("voiceAssistantCoachingStep", () => 1);
  const coachingTotalSteps = useState<number>("voiceAssistantCoachingTotalSteps", () => 1);
  const coachingStepTitle = useState<string>("voiceAssistantCoachingStepTitle", () => "");
  const coachingTimedSeconds = useState<number | null>("voiceAssistantCoachingTimedSeconds", () => null);

  const { fetchApi } = useApiClient();
  const router = useRouter();

  let recognition: any = null;

  onMounted(() => {
    if (typeof window !== "undefined") {
      const SpeechRecognition =
        (window as any).SpeechRecognition ||
        (window as any).webkitSpeechRecognition;

      if (SpeechRecognition) {
        isSupported.value = true;
        recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.interimResults = true;
        recognition.lang = "en-US";

        recognition.onresult = (event: any) => {
          const currentTranscript = Array.from(event.results)
            .map((res: any) => res[0].transcript)
            .join("");
          transcript.value = currentTranscript;
        };

        recognition.onerror = (event: any) => {
          console.warn("Speech recognition error:", event.error);
          isListening.value = false;
        };

        recognition.onend = () => {
          isListening.value = false;
          if (transcript.value.trim()) {
            sendQuery(transcript.value.trim());
          }
        };
      }
    }
  });

  const startListening = () => {
    if (!isSupported.value || !recognition) {
      return;
    }
    try {
      transcript.value = "";
      isListening.value = true;
      recognition.start();
    } catch (err) {
      console.warn("Could not start recognition:", err);
      isListening.value = false;
    }
  };

  const stopListening = () => {
    try {
      recognition?.stop();
    } catch (err) {
      // ignore
    }
    isListening.value = false;
  };

  const speakText = (text: string) => {
    if (typeof window === "undefined" || !window.speechSynthesis) return;
    try {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.rate = 1.0;
      utterance.pitch = 1.0;
      utterance.onstart = () => {
        isSpeaking.value = true;
      };
      utterance.onend = () => {
        isSpeaking.value = false;
      };
      utterance.onerror = () => {
        isSpeaking.value = false;
      };
      window.speechSynthesis.speak(utterance);
    } catch (err) {
      isSpeaking.value = false;
    }
  };

  const stopSpeaking = () => {
    if (typeof window !== "undefined" && window.speechSynthesis) {
      window.speechSynthesis.cancel();
    }
    isSpeaking.value = false;
  };

  const executeToolActions = (actions: AssistantAction[]) => {
    if (!actions || !Array.isArray(actions)) return;

    for (const action of actions) {
      if (action.action === "NAVIGATE" && action.target) {
        router.push(action.target);
      } else if (action.action === "COACHING_MODE") {
        isCoachingActive.value = true;
        coachingVitalType.value = action.vital_type || action.payload?.vital_type || "tonometry_iop";
        coachingCurrentStep.value = action.step_number || action.payload?.step_number || 1;
        coachingTotalSteps.value = action.total_steps || action.payload?.total_steps || 5;
        coachingStepTitle.value = action.step_title || action.payload?.step_title || "";
        coachingTimedSeconds.value = action.timed_seconds ?? action.payload?.timed_seconds ?? null;
        isWidgetOpen.value = true;

        if (action.target) {
          router.push(action.target);
        }
      } else if (action.action === "RECORD_VITAL") {
        const vitalType = action.vital_type || action.payload?.vital_type;
        const data = action.data || action.payload?.data || action.payload;

        if (typeof window !== "undefined") {
          window.dispatchEvent(
            new CustomEvent("vital-recorded", {
              detail: { vital_type: vitalType, data }
            })
          );
        }
      }
    }
  };

  const sendQuery = async (queryText: string) => {
    if (!queryText.trim()) return;

    dialogueHistory.value.push({
      id: crypto.randomUUID(),
      role: "USER",
      text: queryText,
      timestamp: new Date().toISOString()
    });

    try {
      const rosterStore = useRosterStore();
      const dashboardStore = useDashboardStore();

      const memberId =
        activeCrewMemberId.value ||
        dashboardStore.telemetrySummaries[0]?.crew_member_id ||
        rosterStore.members[0]?.id;

      const missionId =
        activeMissionId.value ||
        dashboardStore.selectedMissionId ||
        rosterStore.activeMission?.id;

      const payload: Record<string, any> = {
        message: queryText
      };
      if (memberId && typeof memberId === "string" && memberId.trim().length > 10) {
        payload.crew_member_id = memberId.trim();
      }
      if (missionId && typeof missionId === "string" && missionId.trim().length > 10) {
        payload.mission_id = missionId.trim();
      }

      const res = await fetchApi<AssistantChatResponse>("/api/assistant/chat", {
        method: "POST",
        body: payload
      });

      dialogueHistory.value.push({
        id: crypto.randomUUID(),
        role: "ASSISTANT",
        text: res.reply,
        timestamp: res.created_at || new Date().toISOString()
      });

      speakText(res.reply);

      // Execute tool actions (NAVIGATE, COACHING_MODE, RECORD_VITAL)
      if (res.tool_actions && Array.isArray(res.tool_actions)) {
        executeToolActions(res.tool_actions);
      }
    } catch (err: any) {
      const fallbackReply =
        "Communication link degraded. Unable to reach medical assistant.";
      dialogueHistory.value.push({
        id: crypto.randomUUID(),
        role: "ASSISTANT",
        text: fallbackReply,
        timestamp: new Date().toISOString()
      });
      speakText(fallbackReply);
    }
  };

  const fetchPrompts = async (crewMemberId?: string) => {
    const rosterStore = useRosterStore();
    const dashboardStore = useDashboardStore();
    const targetMemberId =
      crewMemberId ||
      activeCrewMemberId.value ||
      dashboardStore.telemetrySummaries[0]?.crew_member_id ||
      rosterStore.members[0]?.id;

    if (!targetMemberId || targetMemberId.length < 10) return;
    try {
      const prompts = await fetchApi<ProactivePrompt[]>(
        `/api/assistant/prompts/${targetMemberId}`
      );
      proactivePrompts.value = prompts || [];
    } catch (err) {
      console.warn("Failed to fetch proactive prompts:", err);
    }
  };

  const nextCoachingStep = async () => {
    await sendQuery("next step");
  };

  const repeatCoachingStep = async () => {
    await sendQuery("repeat step");
  };

  const exitCoaching = () => {
    isCoachingActive.value = false;
    coachingVitalType.value = null;
    coachingCurrentStep.value = 1;
    coachingTotalSteps.value = 1;
    coachingStepTitle.value = "";
    coachingTimedSeconds.value = null;
  };

  const injectSimulatedTurn = (
    turnOrTranscript: string | { transcript?: string; text?: string; tool_actions?: Record<string, any> },
    toolActions?: Record<string, any>
  ) => {
    let text = "";
    let actions = toolActions;
    if (typeof turnOrTranscript === "string") {
      text = turnOrTranscript;
    } else if (turnOrTranscript && typeof turnOrTranscript === "object") {
      text = turnOrTranscript.transcript || turnOrTranscript.text || "";
      actions = actions || turnOrTranscript.tool_actions;
    }

    const turnId = crypto.randomUUID();
    const simulatedTurn: DialogueTurn = {
      id: turnId,
      role: "ASSISTANT",
      text,
      timestamp: new Date().toISOString()
    };

    dialogueHistory.value.push(simulatedTurn);

    // Spoken voice readout
    speakText(text);

    // Execute tool actions if navigation specified, with safe scenario route fallback
    if (actions?.navigate) {
      const targetRoute = actions.navigate;
      if (targetRoute === "/eclss/telemetry") {
        router.push("/dashboard");
      } else if (targetRoute === "/assessments/ultrasound-guide") {
        router.push("/assessments/eva");
      } else if (targetRoute === "/assessments/behavioral-health") {
        router.push("/assessments/daily");
      } else {
        try {
          router.push(targetRoute);
        } catch {
          router.push("/dashboard");
        }
      }
    }
  };

  return {
    isListening,
    isSpeaking,
    transcript,
    dialogueHistory,
    isSupported,
    isWidgetOpen,
    proactivePrompts,
    activeCrewMemberId,
    activeMissionId,
    // Coaching state & controls
    isCoachingActive,
    coachingVitalType,
    coachingCurrentStep,
    coachingTotalSteps,
    coachingStepTitle,
    coachingTimedSeconds,
    nextCoachingStep,
    repeatCoachingStep,
    exitCoaching,
    executeToolActions,
    startListening,
    stopListening,
    speakText,
    stopSpeaking,
    sendQuery,
    fetchPrompts,
    injectSimulatedTurn
  };
};
