import type {
  DailyHealthForm,
  EVACheckForm,
  FatigueCheckForm,
  AssessmentResult,
  PresetVitals,
  TelemetryPresetResponse
} from "~/types/assessment";
import { useRosterStore } from "~/stores/rosterStore";

export const useAssessments = () => {
  const { fetchApi } = useApiClient();
  const isSubmitting = ref(false);
  const latestResult = ref<AssessmentResult | null>(null);
  const errorDetail = ref<string | null>(null);

  const fetchTelemetryPreset = async (crewMemberId: string): Promise<PresetVitals | null> => {
    if (!crewMemberId) return null;
    try {
      const data = await fetchApi<TelemetryPresetResponse>(
        `/api/crew-members/${crewMemberId}/telemetry-preset`
      );
      return data.preset_vitals;
    } catch (err) {
      console.warn("Backend preset fetch failed; falling back to local roster baselines", err);
      let member = undefined;
      try {
        const rosterStore = useRosterStore();
        member = rosterStore.members?.find((m) => m.id === crewMemberId);
      } catch {
        // rosterStore may not be available in isolated mock contexts
      }
      if (!member) return null;
      return {
        heart_rate: member.baselines?.resting_heart_rate ?? 65,
        systolic_bp: member.baselines?.blood_pressure_systolic ?? 120,
        diastolic_bp: member.baselines?.blood_pressure_diastolic ?? 80,
        body_temperature: 36.8,
        blood_glucose: 95,
        sleep_hours: member.baselines?.target_sleep_hours ?? 8.0,
        mood_score: 8
      };
    }
  };

  const submitEVA = async (form: EVACheckForm): Promise<AssessmentResult> => {
    isSubmitting.value = true;
    errorDetail.value = null;
    try {
      const res = await fetchApi<AssessmentResult>("/api/assessments/eva", {
        method: "POST",
        body: form
      });
      latestResult.value = res;
      return res;
    } catch (err: any) {
      errorDetail.value = err?.data?.detail || err.message || "Failed to submit EVA assessment";
      throw err;
    } finally {
      isSubmitting.value = false;
    }
  };

  const submitDaily = async (form: DailyHealthForm): Promise<AssessmentResult> => {
    isSubmitting.value = true;
    errorDetail.value = null;
    try {
      const res = await fetchApi<AssessmentResult>("/api/assessments/daily", {
        method: "POST",
        body: form
      });
      latestResult.value = res;
      return res;
    } catch (err: any) {
      errorDetail.value = err?.data?.detail || err.message || "Failed to submit daily assessment";
      throw err;
    } finally {
      isSubmitting.value = false;
    }
  };

  const submitFatigue = async (form: FatigueCheckForm): Promise<AssessmentResult> => {
    isSubmitting.value = true;
    errorDetail.value = null;
    try {
      const res = await fetchApi<AssessmentResult>("/api/assessments/fatigue", {
        method: "POST",
        body: form
      });
      latestResult.value = res;
      return res;
    } catch (err: any) {
      errorDetail.value = err?.data?.detail || err.message || "Failed to submit fatigue assessment";
      throw err;
    } finally {
      isSubmitting.value = false;
    }
  };

  return {
    submitEVA,
    submitDaily,
    submitFatigue,
    fetchTelemetryPreset,
    latestResult,
    isSubmitting,
    errorDetail
  };
};
