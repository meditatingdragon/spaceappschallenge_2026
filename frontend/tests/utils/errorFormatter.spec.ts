import { describe, it, expect } from "vitest";
import { formatApiErrorMessage, humanizeFieldName } from "~/utils/errorFormatter";

describe("errorFormatter", () => {
  it("translates Pydantic reaction_time_ms <= 2000 error into clinical explanation", () => {
    const rawPydanticError = {
      data: {
        detail: [
          {
            type: "less_than_equal",
            loc: ["body", "reaction_time_ms"],
            msg: "Input should be less than or equal to 2000",
            input: 8418,
            ctx: { le: 2000 }
          }
        ]
      }
    };

    const formatted = formatApiErrorMessage(rawPydanticError);
    expect(formatted).toContain("Cognitive Reaction Latency Out of Bounds");
    expect(formatted).toContain("8418");
    expect(formatted).toContain("2,000 ms operational ceiling");
    expect(formatted).toContain("NASA PVT protocols");
    expect(formatted).not.toContain("{");
    expect(formatted).not.toContain("less_than_equal");
  });

  it("handles string error messages gracefully", () => {
    const err = { message: "Network connection lost" };
    expect(formatApiErrorMessage(err)).toBe("Network connection lost");
  });

  it("humanizes common spaceflight vital field names", () => {
    expect(humanizeFieldName("reaction_time_ms")).toBe("Cognitive Reaction Latency");
    expect(humanizeFieldName("sleep_hours_logged")).toBe("Sleep Hours Logged");
    expect(humanizeFieldName("systolic_bp")).toBe("Systolic Blood Pressure");
  });
});
