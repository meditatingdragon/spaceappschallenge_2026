import { describe, it, expect, vi, beforeEach } from "vitest";
import { useMissionProfile } from "~/composables/useMissionProfile";
import type { MissionProfileResponse } from "~/types/missionProfile";

describe("useMissionProfile Composable", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("calculates formattedDuration correctly from duration_hours", async () => {
    const mockProfile: Partial<MissionProfileResponse> = {
      id: "prof-1",
      mission_id: "m-1",
      duration_hours: 516,
      duration_days: 21,
      space_environment: null,
      mission_locations: ["LUNAR_SURFACE"],
      cabin_nominal_pressure_kpa: 101.3,
      o2_percentage: 21.0,
      co2_partial_pressure_mmhg: 2.5,
      cabin_temperature_celsius: 21.0,
      relative_humidity_percentage: 45.0,
      eclss_description: "Standard ECLSS"
    };

    (globalThis as any).useApiClient = () => ({
      fetchApi: vi.fn().mockImplementation((url: string) => {
        if (url.includes("/profile")) return Promise.resolve(mockProfile);
        return Promise.resolve([]);
      }),
      baseURL: "http://localhost:8000"
    });

    const { profile, formattedDuration, hasProfile, fetchProfile } = useMissionProfile("m-1");

    await fetchProfile();

    expect(profile.value).toBeDefined();
    expect(hasProfile.value).toBe(true);
    // 516 hours = 21 days, 12 hours
    expect(formattedDuration.value).toBe("21 days, 12 hours");
  });

  it("gracefully falls back when profile returns 404 (legacy mission)", async () => {
    (globalThis as any).useApiClient = () => ({
      fetchApi: vi.fn().mockImplementation((url: string) => {
        if (url.includes("/profile")) return Promise.reject(new Error("404 Not Found"));
        return Promise.resolve([]);
      }),
      baseURL: "http://localhost:8000"
    });

    const { profile, formattedDuration, hasProfile, fetchProfile } = useMissionProfile("legacy-mission-id");

    await fetchProfile();

    expect(profile.value).toBeNull();
    expect(hasProfile.value).toBe(false);
    expect(formattedDuration.value).toBe("");
  });
});
