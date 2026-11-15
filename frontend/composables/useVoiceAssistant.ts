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

  const toggleDictation = () => {
    if (isListening.value) {
      stopListening();
    } else {
      startListening();
    }
  };

  const playConfirmationChime = () => {
    if (typeof window === "undefined") return;
    const AudioContextClass = (window as any).AudioContext || (window as any).webkitAudioContext;
    if (!AudioContextClass) return;

    try {
      const ctx = new AudioContextClass();
      const now = ctx.currentTime;

      // Tone 1: C5 (523.25 Hz)
      const osc1 = ctx.createOscillator();
      const gain1 = ctx.createGain();
      osc1.type = "sine";
      osc1.frequency.setValueAtTime(523.25, now);
      gain1.gain.setValueAtTime(0.12, now);
      gain1.gain.exponentialRampToValueAtTime(0.001, now + 0.15);
      osc1.connect(gain1);
      gain1.connect(ctx.destination);
      osc1.start(now);
      osc1.stop(now + 0.15);

      // Tone 2: E5 (659.25 Hz)
      const osc2 = ctx.createOscillator();
      const gain2 = ctx.createGain();
      osc2.type = "sine";
      osc2.frequency.setValueAtTime(659.25, now + 0.1);
      gain2.gain.setValueAtTime(0.15, now + 0.1);
      gain2.gain.exponentialRampToValueAtTime(0.001, now + 0.3);
      osc2.connect(gain2);
      gain2.connect(ctx.destination);
      osc2.start(now + 0.1);
      osc2.stop(now + 0.3);
    } catch (err) {
      // AudioContext unavailable or not allowed
    }
  };

  const buildVerbalSummary = (payload: any): string => {
    if (!payload || typeof payload !== "object") return "Vitals recorded.";
    const parts: string[] = [];
    if (payload.heart_rate !== undefined && payload.heart_rate !== null) {
      parts.push(`heart rate ${payload.heart_rate} bpm`);
    }
    if (
      payload.systolic_bp !== undefined &&
      payload.systolic_bp !== null &&
      payload.diastolic_bp !== undefined &&
      payload.diastolic_bp !== null
    ) {
      parts.push(`blood pressure ${payload.systolic_bp} over ${payload.diastolic_bp}`);
    } else if (payload.systolic_bp !== undefined && payload.systolic_bp !== null) {
      parts.push(`systolic ${payload.systolic_bp}`);
    } else if (payload.diastolic_bp !== undefined && payload.diastolic_bp !== null) {
      parts.push(`diastolic ${payload.diastolic_bp}`);
    }
    if (payload.body_temperature !== undefined && payload.body_temperature !== null) {
      parts.push(`temperature ${payload.body_temperature} degrees`);
    }
    if (payload.blood_glucose !== undefined && payload.blood_glucose !== null) {
      parts.push(`blood glucose ${payload.blood_glucose}`);
    }
    if (payload.sleep_hours !== undefined && payload.sleep_hours !== null) {
      parts.push(`sleep ${payload.sleep_hours} hours`);
    }
    if (payload.mood_score !== undefined && payload.mood_score !== null) {
      parts.push(`mood score ${payload.mood_score}`);
    }
    return parts.length > 0
      ? `Recorded ${parts.join(", ")}.`
      : "Vitals recorded.";
  };

  const buildEVAVerbalSummary = (payload: any): string => {
    if (!payload || typeof payload !== "object") return "EVA vitals recorded.";
    const parts: string[] = [];
    if (payload.heart_rate !== undefined && payload.heart_rate !== null) {
      parts.push(`heart rate ${payload.heart_rate} bpm`);
    }
    if (
      payload.systolic_bp !== undefined &&
      payload.systolic_bp !== null &&
      payload.diastolic_bp !== undefined &&
      payload.diastolic_bp !== null
    ) {
      parts.push(`blood pressure ${payload.systolic_bp} over ${payload.diastolic_bp}`);
    } else if (payload.systolic_bp !== undefined && payload.systolic_bp !== null) {
      parts.push(`systolic ${payload.systolic_bp}`);
    } else if (payload.diastolic_bp !== undefined && payload.diastolic_bp !== null) {
      parts.push(`diastolic ${payload.diastolic_bp}`);
    }
    if (payload.sleep_last_24h !== undefined && payload.sleep_last_24h !== null) {
      parts.push(`sleep last 24 hours ${payload.sleep_last_24h} hours`);
    }
    if (payload.sleep_last_48h !== undefined && payload.sleep_last_48h !== null) {
      parts.push(`sleep last 48 hours ${payload.sleep_last_48h} hours`);
    }
    if (payload.recent_radiation_msv !== undefined && payload.recent_radiation_msv !== null) {
      parts.push(`dosimeter ${payload.recent_radiation_msv} mSv`);
    }
    if (payload.ear_fullness_sinus_block !== undefined && payload.ear_fullness_sinus_block !== null) {
      parts.push(payload.ear_fullness_sinus_block ? "sinus block reported" : "sinus clear");
    }
    if (payload.joint_musculoskeletal_pain !== undefined && payload.joint_musculoskeletal_pain !== null) {
      parts.push(payload.joint_musculoskeletal_pain ? "joint discomfort reported" : "no joint discomfort");
    }
    return parts.length > 0
      ? `Recorded EVA metrics: ${parts.join(", ")}.`
      : "EVA vitals recorded.";
  };

  const buildFatigueVerbalSummary = (payload: any): string => {
    if (!payload || typeof payload !== "object") return "Fatigue metrics recorded.";
    const parts: string[] = [];
    if (payload.sleep_hours_logged !== undefined && payload.sleep_hours_logged !== null) {
      parts.push(`sleep ${payload.sleep_hours_logged} hours`);
    }
    if (payload.sleep_quality_rating !== undefined && payload.sleep_quality_rating !== null) {
      parts.push(`sleep quality ${payload.sleep_quality_rating} out of 10`);
    }
    if (payload.subjective_fatigue !== undefined && payload.subjective_fatigue !== null) {
      parts.push(`subjective fatigue ${payload.subjective_fatigue} out of 10`);
    }
    if (payload.reaction_time_ms !== undefined && payload.reaction_time_ms !== null) {
      parts.push(`reaction latency ${payload.reaction_time_ms} milliseconds`);
    }
    return parts.length > 0
      ? `Recorded fatigue metrics: ${parts.join(", ")}.`
      : "Fatigue metrics recorded.";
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
      } else if (action.action === "BATCH_RECORD_VITALS") {
        const payload = action.payload || action.data || {};
        if (typeof window !== "undefined") {
          window.dispatchEvent(
            new CustomEvent("vitals-batch-recorded", {
              detail: payload
            })
          );
          playConfirmationChime();
        }
        const verbalText =
          action.payload?.verbal_confirmation ||
          action.payload?.summary ||
          action.payload?.verbal_readout ||
          action.payload?.message ||
          action.data?.summary ||
          buildVerbalSummary(payload);
        speakText(verbalText);
      } else if (action.action === "SUBMIT_ASSESSMENT") {
        if (typeof window !== "undefined") {
          window.dispatchEvent(
            new CustomEvent("submit-assessment-requested", {
              detail: action.payload || action.data || {}
            })
          );
        }
      } else if (action.action === "BATCH_RECORD_EVA_VITALS") {
        const payload = action.payload || action.data || {};
        if (typeof window !== "undefined") {
          window.dispatchEvent(
            new CustomEvent("eva-vitals-batch-recorded", {
              detail: payload
            })
          );
          playConfirmationChime();
        }
        const verbalText =
          action.payload?.verbal_confirmation ||
          action.payload?.summary ||
          action.payload?.verbal_readout ||
          action.payload?.message ||
          action.data?.summary ||
          buildEVAVerbalSummary(payload);
        speakText(verbalText);
      } else if (action.action === "SUBMIT_EVA_ASSESSMENT") {
        if (typeof window !== "undefined") {
          window.dispatchEvent(
            new CustomEvent("submit-eva-requested", {
              detail: action.payload || action.data || {}
            })
          );
        }
      } else if (action.action === "BATCH_RECORD_FATIGUE_VITALS") {
        const payload = action.payload || action.data || {};
        if (typeof window !== "undefined") {
          window.dispatchEvent(
            new CustomEvent("fatigue-vitals-batch-recorded", {
              detail: payload
            })
          );
          playConfirmationChime();
        }
        const verbalText =
          action.payload?.verbal_confirmation ||
          action.payload?.summary ||
          action.payload?.verbal_readout ||
          action.payload?.message ||
          action.data?.summary ||
          buildFatigueVerbalSummary(payload);
        speakText(verbalText);
      } else if (action.action === "SUBMIT_FATIGUE_ASSESSMENT") {
        if (typeof window !== "undefined") {
          window.dispatchEvent(
            new CustomEvent("submit-fatigue-requested", {
              detail: action.payload || action.data || {}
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

      const hasBatchVitals = res.tool_actions?.some(
        (a) =>
          a.action === "BATCH_RECORD_VITALS" ||
          a.action === "BATCH_RECORD_EVA_VITALS" ||
          a.action === "BATCH_RECORD_FATIGUE_VITALS"
      );
      if (!hasBatchVitals) {
        speakText(res.reply);
      }

      // Execute tool actions (NAVIGATE, COACHING_MODE, RECORD_VITAL, BATCH_RECORD_VITALS, BATCH_RECORD_EVA_VITALS, BATCH_RECORD_FATIGUE_VITALS, SUBMIT_ASSESSMENT, SUBMIT_EVA_ASSESSMENT, SUBMIT_FATIGUE_ASSESSMENT)
      if (res.tool_actions && Array.isArray(res.tool_actions)) {
        for (const action of res.tool_actions) {
          if (
            action.action === "BATCH_RECORD_VITALS" ||
            action.action === "BATCH_RECORD_EVA_VITALS" ||
            action.action === "BATCH_RECORD_FATIGUE_VITALS"
          ) {
            action.payload = {
              ...action.payload,
              summary: action.payload?.summary || res.reply
            };
          }
        }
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
    toggleDictation,
    playConfirmationChime,
    speakText,
    stopSpeaking,
    sendQuery,
    fetchPrompts,
    injectSimulatedTurn,
    buildVerbalSummary,
    buildEVAVerbalSummary,
    buildFatigueVerbalSummary
  };
};
