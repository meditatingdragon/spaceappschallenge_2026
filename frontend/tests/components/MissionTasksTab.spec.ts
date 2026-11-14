import { describe, it, expect, beforeEach } from "vitest";
import { mount } from "@vue/test-utils";
import { setActivePinia, createPinia } from "pinia";
import MissionTasksTab from "~/components/mission/tabs/MissionTasksTab.vue";
import { useMissionCreationStore } from "~/stores/missionCreation";

describe("MissionTasksTab Component", () => {
  let store: ReturnType<typeof useMissionCreationStore>;

  beforeEach(() => {
    setActivePinia(createPinia());
    store = useMissionCreationStore();
  });

  it("allows adding a new task and tracks workload hours", async () => {
    const wrapper = mount(MissionTasksTab);

    // Click "New Task" trigger
    const addTrigger = wrapper.find('[data-testid="add-task-trigger-btn"]');
    await addTrigger.trigger("click");

    expect(wrapper.find('[data-testid="add-task-panel"]').exists()).toBe(true);

    const titleInput = wrapper.find<HTMLInputElement>('[data-testid="task-title-input"]');
    const durationInput = wrapper.find<HTMLInputElement>('[data-testid="task-duration-input"]');

    await titleInput.setValue("Radiation Shield Inspection");
    await durationInput.setValue(8);

    const confirmBtn = wrapper.find('[data-testid="task-confirm-add-btn"]');
    await confirmBtn.trigger("click");

    expect(store.draft.tasks.length).toBe(1);
    expect(store.draft.tasks[0].title).toBe("Radiation Shield Inspection");
    expect(store.draft.tasks[0].estimated_duration_hours).toBe(8);

    const taskCards = wrapper.findAll('[data-testid="task-card-item"]');
    expect(taskCards.length).toBe(1);
  });

  it("allows deleting a task from the list", async () => {
    store.draft.tasks.push({
      task_id: "TSK-01",
      title: "Task 1",
      priority: "LOW",
      estimated_duration_hours: 4,
      assigned_roles: ["COMMANDER"],
      phase: "LUNAR_SURFACE",
      order_index: 0
    });

    const wrapper = mount(MissionTasksTab);
    expect(wrapper.findAll('[data-testid="task-card-item"]').length).toBe(1);

    const deleteBtn = wrapper.find('[data-testid="delete-task-btn"]');
    await deleteBtn.trigger("click");

    expect(store.draft.tasks.length).toBe(0);
  });
});
