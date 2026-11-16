/**
 * Spaceflight Telemetry & Assessment Error Formatter
 * Translates backend validation errors (e.g. Pydantic 422 arrays) into human-readable,
 * contextually grounded clinical explanations for astronauts and flight surgeons.
 */

export function formatApiErrorMessage(err: any): string {
  const detail = err?.data?.detail ?? err?.detail ?? err?.message;

  if (!detail) {
    return "An unexpected error occurred during assessment submission. Please verify your inputs and try again.";
  }

  // If detail is an array of Pydantic validation errors
  if (Array.isArray(detail)) {
    const formattedErrors = detail.map((item: any) => {
      const fieldLoc = Array.isArray(item.loc)
        ? item.loc.filter((p: any) => p !== "body").join(".")
        : String(item.loc || "");
      const fieldName = humanizeFieldName(fieldLoc);
      const inputVal = item.input !== undefined ? ` (entered: ${item.input})` : "";

      // Context-aware clinical error mapping
      if (fieldLoc === "reaction_time_ms") {
        if (item.type === "less_than_equal" || (item.ctx && item.ctx.le)) {
          return `Cognitive Reaction Latency Out of Bounds${inputVal}: Value exceeds the 2,000 ms operational ceiling. In NASA PVT protocols, reaction times over 2,000 ms represent a trial timeout or distraction rather than a valid reaction latency. Please re-run the reaction test before submitting.`;
        }
        if (item.type === "greater_than_equal" || (item.ctx && item.ctx.ge)) {
          return `Reaction Latency Too Low${inputVal}: Value is below physiological limit (<100 ms, anticipation/false start). Please re-run the reaction test.`;
        }
      }

      if (fieldLoc === "sleep_hours_logged" || fieldLoc === "sleep_hours") {
        return `Sleep Duration Out of Bounds${inputVal}: Recorded sleep duration must be between 0.0 and 24.0 hours.`;
      }

      if (fieldLoc === "sleep_quality_rating") {
        return `Sleep Quality Rating${inputVal}: Must be an integer between 1 (fragmented / restless) and 10 (deep / restorative).`;
      }

      if (fieldLoc === "subjective_fatigue") {
        return `Subjective Fatigue Rating${inputVal}: Must be an integer between 1 (fully alert) and 10 (exhausted / drowsy).`;
      }

      if (fieldLoc === "heart_rate") {
        return `Heart Rate Out of Range${inputVal}: Must be between 30 and 220 bpm.`;
      }

      if (fieldLoc === "systolic_bp") {
        return `Systolic Blood Pressure Out of Range${inputVal}: Must be between 70 and 220 mmHg.`;
      }

      if (fieldLoc === "diastolic_bp") {
        return `Diastolic Blood Pressure Out of Range${inputVal}: Must be between 40 and 130 mmHg.`;
      }

      if (fieldLoc === "body_temperature") {
        return `Body Temperature Out of Range${inputVal}: Must be between 34.0°C and 42.0°C.`;
      }

      if (fieldLoc === "blood_glucose") {
        return `Blood Glucose Out of Range${inputVal}: Must be between 40 and 400 mg/dL.`;
      }

      if (fieldLoc === "recent_radiation_msv") {
        return `Dosimeter Radiation Out of Range${inputVal}: Must be a positive measurement in mSv.`;
      }

      // Default Pydantic message cleanup
      const cleanMsg = item.msg ? item.msg.replace(/^Value error,\s*/i, "") : "Invalid value provided";
      return fieldName ? `${fieldName}${inputVal}: ${cleanMsg}` : cleanMsg;
    });

    return formattedErrors.join("\n\n");
  }

  // If detail is an object (non-array)
  if (typeof detail === "object") {
    try {
      if (detail.msg) return String(detail.msg);
      return JSON.stringify(detail);
    } catch {
      return "Assessment telemetry validation failed.";
    }
  }

  return String(detail);
}

export function humanizeFieldName(fieldName: string): string {
  const mapping: Record<string, string> = {
    reaction_time_ms: "Cognitive Reaction Latency",
    sleep_hours_logged: "Sleep Hours Logged",
    sleep_hours: "Sleep Hours",
    sleep_quality_rating: "Perceived Sleep Quality",
    subjective_fatigue: "Subjective Fatigue Level",
    crew_member_id: "Evaluating Astronaut",
    mission_id: "Mission Context",
    heart_rate: "Heart Rate",
    systolic_bp: "Systolic Blood Pressure",
    diastolic_bp: "Diastolic Blood Pressure",
    body_temperature: "Body Temperature",
    blood_glucose: "Blood Glucose",
    mood_score: "Mood / Morale Score",
    recent_radiation_msv: "Recent Radiation Exposure",
    joint_musculoskeletal_pain: "Joint / Musculoskeletal Status",
    ear_fullness_sinus_block: "Middle Ear / Sinus Status",
    sleep_last_24h: "Sleep Duration (Last 24h)",
    sleep_last_48h: "Cumulative Sleep (Last 48h)"
  };
  return mapping[fieldName] || fieldName.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
}
