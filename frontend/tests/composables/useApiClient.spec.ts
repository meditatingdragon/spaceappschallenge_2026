import { describe, it, expect, vi, beforeEach } from "vitest";

// Mock Nuxt globals
const mockConfig = {
  apiInternalUrl: "http://backend:8000",
  public: {
    apiBaseUrl: "http://localhost:8000"
  }
};

(global as any).useRuntimeConfig = () => mockConfig;

describe("useApiClient", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("extracts RFC 7807 problem details error correctly", async () => {
    (global as any).$fetch = vi.fn().mockRejectedValue({
      status: 400,
      data: {
        detail: "Systolic blood pressure out of range"
      }
    });

    const { useApiClient } = await import("~/composables/useApiClient");
    const { fetchApi } = useApiClient();

    await expect(fetchApi("/test")).rejects.toThrow("Systolic blood pressure out of range");
  });
});
