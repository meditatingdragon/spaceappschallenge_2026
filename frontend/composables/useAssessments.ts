import type {
  DailyHealthForm,
  EVACheckForm,
  FatigueCheckForm,
  AssessmentResult
} from "~/types/assessment";

export const useAssessments = () => {
  const { fetchApi } = useApiClient();
  const isSubmitting = ref(false);
  const latestResult = ref<AssessmentResult | null>(null);
  const errorDetail = ref<string | null>(null);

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
    latestResult,
    isSubmitting,
    errorDetail
  };
};
