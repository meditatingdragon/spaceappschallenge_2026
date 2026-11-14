import { describe, it, expect, vi, beforeEach } from "vitest";
import { mount } from "@vue/test-utils";
import { setActivePinia, createPinia } from "pinia";
import ScenarioSelectorModal from "~/components/simulation/ScenarioSelectorModal.vue";
import { useScenarioStore } from "~/stores/scenarioStore";
import type { ScenarioSummary } from "~/types/scenario";

describe("ScenarioSelectorModal.vue", () => {
  const mockScenarios: ScenarioSummary[] = [
    {
      scenario_id: "SIM-EVA-FATIGUE-001",
      scenario_name: "Pre-EVA Acute Fatigue & Psychomotor Degradation",
      description: "Severe psychomotor vigilance degradation following 28-hour sleepless emergency repair.",
      mission_phase: "LUNAR_SURFACE",
      target_hazard: "SLEEP_ALTERATION",
      clinical_category: "FATIGUE",
      severity: "CRITICAL",
      primary_astronaut: "Cmdr. Maya 'Nova' Lin",
      expected_score: 35.5,
      expected_status: "NOT_READY"
    },
    {
      scenario_id: "SIM-EVA-INJURY-002",
      scenario_name: "In-EVA Musculoskeletal Strain & Biomechanical Load Failure",
      description: "Acute wrist/shoulder musculoskeletal sprain during lunar coring.",
      mission_phase: "LUNAR_SURFACE",
      target_hazard: "ALTERED_GRAVITY",
      clinical_category: "MUSCULOSKELETAL",
      severity: "ELEVATED",
      primary_astronaut: "Dr. Aris Thorne",
      expected_score: 48.0,
      expected_status: "CAUTION"
    },
    {
      scenario_id: "SIM-ECLSS-HYPERCAPNIA-003",
      scenario_name: "Habitat ECLSS Scrubbing Degraded & Subacute Hypercapnia",
      description: "Atmospheric scrub bed saturation driving elevated ppCO2.",
      mission_phase: "SURFACE_HABITAT",
      target_hazard: "HOSTILE_CLOSED_ENVIRONMENT",
      clinical_category: "TOXICOLOGY",
      severity: "CRITICAL",
      primary_astronaut: "Dr. Elena Vance",
      expected_score: 42.0,
      expected_status: "NOT_READY"
    },
    {
      scenario_id: "SIM-BEHAVIORAL-STRESS-004",
      scenario_name: "Confinement Behavioral Desynchrony & High-Workload Stress",
      description: "High operational tempo leading to sleep disturbance and interpersonal tension.",
      mission_phase: "TRANSIT",
      target_hazard: "ISOLATION_CONFINEMENT",
      clinical_category: "BEHAVIORAL",
      severity: "ADVISORY",
      primary_astronaut: "Commander Maya 'Nova' Lin",
      expected_score: 55.0,
      expected_status: "CAUTION"
    }
  ];

  beforeEach(() => {
    setActivePinia(createPinia());
    vi.restoreAllMocks();
  });

  it("does not render when isModalOpen is false", () => {
    const store = useScenarioStore();
    store.isModalOpen = false;

    const wrapper = mount(ScenarioSelectorModal);
    expect(wrapper.find('[role="dialog"]').exists()).toBe(false);
  });

  it("renders modal and all 4 scenario cards when isModalOpen is true", () => {
    const store = useScenarioStore();
    store.isModalOpen = true;
    store.scenarios = mockScenarios;

    const wrapper = mount(ScenarioSelectorModal);
    expect(wrapper.find('[role="dialog"]').exists()).toBe(true);
    expect(wrapper.text()).toContain("Spaceflight Simulation Lab");
    expect(wrapper.text()).toContain("SIM-EVA-FATIGUE-001");
    expect(wrapper.text()).toContain("SIM-EVA-INJURY-002");
    expect(wrapper.text()).toContain("SIM-ECLSS-HYPERCAPNIA-003");
    expect(wrapper.text()).toContain("SIM-BEHAVIORAL-STRESS-004");
  });

  it("triggers applyScenario when clicking Inject Simulation on a card", async () => {
    const store = useScenarioStore();
    store.isModalOpen = true;
    store.scenarios = mockScenarios;
    const applySpy = vi.spyOn(store, "applyScenario").mockResolvedValue({
      success: true,
      scenario_id: "SIM-EVA-FATIGUE-001",
      mission_id: "m-001",
      crew_id: "c-001",
      crew_member_ids: [],
      assessment_ids: [],
      alert_ids: [],
      notification_ids: [],
      message: "success"
    });

    const wrapper = mount(ScenarioSelectorModal);
    const injectButtons = wrapper.findAll("button").filter((b) => b.text().includes("Inject Simulation"));
    expect(injectButtons.length).toBeGreaterThan(0);

    await injectButtons[0].trigger("click");
    expect(applySpy).toHaveBeenCalledWith("SIM-EVA-FATIGUE-001");
  });

  it("triggers resetSimulation when clicking Reset to Baseline button", async () => {
    const store = useScenarioStore();
    store.isModalOpen = true;
    store.scenarios = mockScenarios;
    const resetSpy = vi.spyOn(store, "resetSimulation").mockResolvedValue({
      success: true,
      cleared_scenarios_count: 3,
      message: "reset"
    });

    const wrapper = mount(ScenarioSelectorModal);
    const resetButton = wrapper.findAll("button").find((b) => b.text().includes("Reset to Baseline"));
    expect(resetButton).toBeDefined();

    await resetButton!.trigger("click");
    expect(resetSpy).toHaveBeenCalled();
  });

  it("closes modal on clicking close button", async () => {
    const store = useScenarioStore();
    store.isModalOpen = true;
    store.scenarios = mockScenarios;

    const wrapper = mount(ScenarioSelectorModal);
    const closeBtn = wrapper.find('button[aria-label="Close dialog"]');
    expect(closeBtn.exists()).toBe(true);

    await closeBtn.trigger("click");
    expect(store.isModalOpen).toBe(false);
  });
});
