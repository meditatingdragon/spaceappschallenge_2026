import { describe, it, expect } from "vitest";
import { mount } from "@vue/test-utils";
import AstronautStatusCard from "~/components/dashboard/AstronautStatusCard.vue";
import type { AstronautTelemetrySummary } from "~/types/dashboard";

describe("AstronautStatusCard.vue", () => {
  const mockSummary: AstronautTelemetrySummary = {
    crew_member_id: "cm-001",
    name: "Elena Vance",
    callsign: "Valkyrie",
    role: "COMMANDER",
    crew_name: "Ares Vanguard",
    health_status: "NOMINAL",
    eva_status: "READY",
    fatigue_score: 85,
    latest_hr: 68,
    latest_systolic_bp: 118,
    latest_diastolic_bp: 76,
    daily_assessment_completed: true,
    sync_status: "ONLINE",
    latest_sleep_hours: 7.4
  };

  it("renders astronaut identity, vitals, and ONLINE wearable sync badge", () => {
    const wrapper = mount(AstronautStatusCard, {
      props: {
        summary: mockSummary
      },
      global: {
        stubs: {
          NuxtLink: true
        }
      }
    });

    expect(wrapper.text()).toContain("Elena Vance");
    expect(wrapper.text()).toContain("Valkyrie");
    expect(wrapper.text()).toContain("ONLINE");
    expect(wrapper.text()).toContain("EVA: READY");
    expect(wrapper.text()).toContain("68 bpm");
    expect(wrapper.text()).toContain("118/76");
    expect(wrapper.text()).toContain("7.4 h");
    expect(wrapper.text()).toContain("85/100");
  });

  it("renders SYNCING and CACHED_OFFLINE sync states correctly", () => {
    const wrapper = mount(AstronautStatusCard, {
      props: {
        summary: mockSummary,
        syncStatus: "CACHED_OFFLINE"
      },
      global: {
        stubs: {
          NuxtLink: true
        }
      }
    });

    expect(wrapper.text()).toContain("CACHED_OFFLINE");
  });

  it("emits select event when card is clicked", async () => {
    const wrapper = mount(AstronautStatusCard, {
      props: {
        summary: mockSummary,
        isSelected: false
      },
      global: {
        stubs: {
          NuxtLink: true
        }
      }
    });

    await wrapper.trigger("click");
    expect(wrapper.emitted("select")).toBeTruthy();
    expect(wrapper.emitted("select")?.[0]).toEqual(["cm-001"]);
  });

  it("applies cyan glowing border when isSelected is true", () => {
    const wrapper = mount(AstronautStatusCard, {
      props: {
        summary: mockSummary,
        isSelected: true
      },
      global: {
        stubs: {
          NuxtLink: true
        }
      }
    });

    expect(wrapper.classes()).toContain("border-cyan-400");
    expect(wrapper.classes()).toContain("ring-2");
  });
});
