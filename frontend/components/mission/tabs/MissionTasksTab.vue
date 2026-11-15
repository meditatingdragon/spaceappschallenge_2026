<script setup lang="ts">
import {
  ListTodo,
  Plus,
  Trash2,
  ArrowUp,
  ArrowDown,
  AlertCircle,
  Clock,
  Tag
} from "lucide-vue-next";
import { useMissionCreationStore } from "~/stores/missionCreation";
import type { MissionTaskForm, MissionTaskPriority } from "~/types/missionProfile";

const store = useMissionCreationStore();

const priorityOptions: MissionTaskPriority[] = [
  "LOW",
  "MEDIUM",
  "HIGH",
  "CRITICAL"
];

const availableRoles = [
  "COMMANDER",
  "PILOT",
  "FLIGHT_ENGINEER",
  "MISSION_SPECIALIST",
  "PAYLOAD_SPECIALIST"
];

// New Task draft
const newTask = reactive<MissionTaskForm>({
  task_id: `TSK-${String(store.draft.tasks.length + 1).padStart(2, "0")}`,
  title: "",
  description: "",
  priority: "MEDIUM",
  estimated_duration_hours: 4.0,
  assigned_roles: ["COMMANDER"],
  phase: store.draft.phase || "LUNAR_SURFACE",
  order_index: 0
});

const isAdding = ref(false);

const totalTaskHours = computed(() => {
  return store.draft.tasks.reduce(
    (sum, t) => sum + (Number(t.estimated_duration_hours) || 0),
    0
  );
});

const workloadPercentage = computed(() => {
  const missionHours = Number(store.draft.duration_hours) || 1;
  return Math.min(100, Math.round((totalTaskHours.value / missionHours) * 100));
});

const isWorkloadOverallocated = computed(() => {
  return totalTaskHours.value > (Number(store.draft.duration_hours) || 0);
});

const addTask = () => {
  if (!newTask.title.trim()) return;

  store.draft.tasks.push({
    task_id: newTask.task_id.trim() || `TSK-${String(store.draft.tasks.length + 1).padStart(2, "0")}`,
    title: newTask.title.trim(),
    description: newTask.description?.trim() || undefined,
    priority: newTask.priority,
    estimated_duration_hours: Number(newTask.estimated_duration_hours) || 1,
    assigned_roles: [...newTask.assigned_roles],
    phase: newTask.phase || store.draft.phase,
    order_index: store.draft.tasks.length
  });

  // Reset new task form
  newTask.task_id = `TSK-${String(store.draft.tasks.length + 1).padStart(2, "0")}`;
  newTask.title = "";
  newTask.description = "";
  newTask.priority = "MEDIUM";
  newTask.estimated_duration_hours = 4.0;
  newTask.assigned_roles = ["COMMANDER"];
  isAdding.value = false;
};

const removeTask = (index: number) => {
  store.draft.tasks.splice(index, 1);
  // Re-index
  store.draft.tasks.forEach((t, idx) => {
    t.order_index = idx;
  });
};

const moveTask = (index: number, direction: "up" | "down") => {
  const targetIndex = direction === "up" ? index - 1 : index + 1;
  if (targetIndex < 0 || targetIndex >= store.draft.tasks.length) return;

  const [moved] = store.draft.tasks.splice(index, 1);
  store.draft.tasks.splice(targetIndex, 0, moved);

  store.draft.tasks.forEach((t, idx) => {
    t.order_index = idx;
  });
};

const toggleRole = (role: string) => {
  const idx = newTask.assigned_roles.indexOf(role);
  if (idx > -1) {
    if (newTask.assigned_roles.length > 1) {
      newTask.assigned_roles.splice(idx, 1);
    }
  } else {
    newTask.assigned_roles.push(role);
  }
};

const getPriorityColor = (priority: MissionTaskPriority) => {
  switch (priority) {
    case "CRITICAL":
      return "text-rose-400 bg-rose-500/10 border-rose-500/30";
    case "HIGH":
      return "text-amber-400 bg-amber-500/10 border-amber-500/30";
    case "MEDIUM":
      return "text-cyan-400 bg-cyan-500/10 border-cyan-500/30";
    case "LOW":
    default:
      return "text-gray-400 bg-gray-500/10 border-gray-500/30";
  }
};
</script>

<template>
  <div class="space-y-6">
    <!-- Workload Progress Meter -->
    <div class="p-4 rounded-xl bg-space-surface border border-space-border space-y-3">
      <div class="flex items-center justify-between text-xs font-mono">
        <span class="text-gray-300 font-semibold flex items-center gap-1.5">
          <Clock class="w-4 h-4 text-cyan-400" />
          Allocated Operational Workload
        </span>
        <span class="text-cyan-400">
          {{ totalTaskHours }}h / {{ store.draft.duration_hours }}h total ({{ workloadPercentage }}%)
        </span>
      </div>

      <!-- Meter Bar -->
      <div class="w-full bg-space-bg rounded-full h-2 overflow-hidden border border-space-border">
        <div
          class="h-full transition-all duration-300 rounded-full"
          :class="isWorkloadOverallocated ? 'bg-amber-500' : 'bg-cyan-500'"
          :style="{ width: `${workloadPercentage}%` }"
        />
      </div>

      <div
        v-if="isWorkloadOverallocated"
        class="flex items-center gap-2 p-2.5 rounded-lg bg-amber-950/30 border border-amber-800/40 text-amber-300 text-xs font-mono"
      >
        <AlertCircle class="w-4 h-4 shrink-0 text-amber-400" />
        <span>Advisory: Cumulative task hours ({{ totalTaskHours }}h) exceed planned mission duration ({{ store.draft.duration_hours }}h). Verify crew rest cycles and overlap shifts.</span>
      </div>
    </div>

    <!-- Task List Header & Add Button -->
    <div class="flex items-center justify-between">
      <div>
        <h3 class="text-xs font-mono uppercase tracking-wider text-cyan-400 font-semibold flex items-center gap-2">
          <ListTodo class="w-4 h-4" />
          Mission Objectives & Operational Tasks ({{ store.draft.tasks.length }})
        </h3>
        <p class="text-[11px] font-mono text-gray-400">
          Define critical phases, duration budgets, and crew role assignments
        </p>
      </div>

      <button
        type="button"
        data-testid="add-task-trigger-btn"
        class="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white transition-all shadow-md font-mono"
        @click="isAdding = !isAdding"
      >
        <Plus class="w-3.5 h-3.5" />
        <span>{{ isAdding ? 'Cancel' : 'New Task' }}</span>
      </button>
    </div>

    <!-- Inline Add Task Card -->
    <div
      v-if="isAdding"
      data-testid="add-task-panel"
      class="p-4 rounded-xl bg-space-surfaceLight/80 border border-cyan-800/50 space-y-4"
    >
      <h4 class="text-xs font-mono font-bold text-white uppercase tracking-wider">
        Add Operational Task
      </h4>

      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div>
          <label class="block text-xs font-mono text-gray-400 mb-1">
            Task ID
          </label>
          <input
            v-model="newTask.task_id"
            data-testid="task-id-input"
            type="text"
            class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
          />
        </div>

        <div class="md:col-span-2">
          <label class="block text-xs font-mono text-gray-400 mb-1">
            Task Title <span class="text-rose-400">*</span>
          </label>
          <input
            v-model="newTask.title"
            data-testid="task-title-input"
            type="text"
            placeholder="e.g. Core Sample Drilling at Malapert"
            class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
          />
        </div>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <!-- Priority Selector -->
        <div>
          <label class="block text-xs font-mono text-gray-400 mb-1">
            Priority Level
          </label>
          <div class="flex gap-2">
            <button
              v-for="p in priorityOptions"
              :key="p"
              type="button"
              data-testid="task-priority-option"
              class="px-2.5 py-1 rounded text-[11px] font-mono border transition-all"
              :class="
                newTask.priority === p
                  ? getPriorityColor(p) + ' font-bold ring-1 ring-cyan-400'
                  : 'bg-space-bg border-space-border text-gray-400'
              "
              @click="newTask.priority = p"
            >
              {{ p }}
            </button>
          </div>
        </div>

        <!-- Duration Hours -->
        <div>
          <label class="block text-xs font-mono text-gray-400 mb-1">
            Estimated Duration (Hours)
          </label>
          <input
            v-model.number="newTask.estimated_duration_hours"
            data-testid="task-duration-input"
            type="number"
            step="0.5"
            min="0.5"
            class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
          />
        </div>
      </div>

      <!-- Assigned Roles Multi-Select -->
      <div>
        <label class="block text-xs font-mono text-gray-400 mb-1.5">
          Assigned Roles
        </label>
        <div class="flex flex-wrap gap-2">
          <button
            v-for="role in availableRoles"
            :key="role"
            type="button"
            data-testid="task-role-btn"
            class="px-2.5 py-1 rounded-lg text-[11px] font-mono border transition-all"
            :class="
              newTask.assigned_roles.includes(role)
                ? 'bg-cyan-500/20 border-cyan-400 text-cyan-300 font-semibold'
                : 'bg-space-bg border-space-border text-gray-400 hover:text-white'
            "
            @click="toggleRole(role)"
          >
            {{ role }}
          </button>
        </div>
      </div>

      <div>
        <label class="block text-xs font-mono text-gray-400 mb-1">
          Description (Optional)
        </label>
        <textarea
          v-model="newTask.description"
          data-testid="task-desc-input"
          rows="2"
          placeholder="Detailed task steps, contingency procedures..."
          class="w-full px-3 py-2 bg-space-bg border border-space-border rounded-lg text-xs font-mono text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
        />
      </div>

      <div class="flex justify-end gap-2 pt-2 border-t border-space-border">
        <button
          type="button"
          class="px-3 py-1.5 text-xs font-mono text-gray-400 hover:text-white"
          @click="isAdding = false"
        >
          Cancel
        </button>
        <button
          type="button"
          data-testid="task-confirm-add-btn"
          class="px-4 py-1.5 text-xs font-mono font-semibold bg-cyan-600 hover:bg-cyan-500 text-white rounded-lg transition-colors"
          :disabled="!newTask.title.trim()"
          @click="addTask"
        >
          Add to Mission
        </button>
      </div>
    </div>

    <!-- Tasks List Items -->
    <div v-if="store.draft.tasks.length > 0" class="space-y-3">
      <div
        v-for="(task, idx) in store.draft.tasks"
        :key="task.task_id"
        data-testid="task-card-item"
        class="p-3.5 rounded-xl bg-space-surface border border-space-border flex flex-col md:flex-row md:items-center justify-between gap-3 hover:border-space-border/80 transition-colors"
      >
        <div class="space-y-1">
          <div class="flex items-center gap-2">
            <span class="text-xs font-mono font-bold text-gray-400">
              #{{ idx + 1 }} {{ task.task_id }}
            </span>
            <span
              class="px-2 py-0.5 rounded text-[10px] font-mono border"
              :class="getPriorityColor(task.priority)"
            >
              {{ task.priority }}
            </span>
            <span class="text-sm font-semibold text-white">
              {{ task.title }}
            </span>
          </div>

          <p v-if="task.description" class="text-xs text-gray-400 font-mono">
            {{ task.description }}
          </p>

          <div class="flex flex-wrap items-center gap-2 pt-1 text-[11px] font-mono text-gray-400">
            <span class="flex items-center gap-1 text-cyan-400">
              <Clock class="w-3 h-3" /> {{ task.estimated_duration_hours }}h
            </span>
            <span>•</span>
            <span class="flex items-center gap-1">
              <Tag class="w-3 h-3 text-purple-400" />
              Roles: {{ task.assigned_roles.join(', ') || 'All Crew' }}
            </span>
          </div>
        </div>

        <!-- Controls: Reorder Up/Down, Delete -->
        <div class="flex items-center gap-1 shrink-0 self-end md:self-center">
          <button
            type="button"
            data-testid="move-task-up"
            :disabled="idx === 0"
            class="p-1.5 rounded-lg border border-space-border bg-space-bg text-gray-400 hover:text-white disabled:opacity-30 disabled:cursor-not-allowed"
            title="Move Up"
            @click="moveTask(idx, 'up')"
          >
            <ArrowUp class="w-3.5 h-3.5" />
          </button>
          <button
            type="button"
            data-testid="move-task-down"
            :disabled="idx === store.draft.tasks.length - 1"
            class="p-1.5 rounded-lg border border-space-border bg-space-bg text-gray-400 hover:text-white disabled:opacity-30 disabled:cursor-not-allowed"
            title="Move Down"
            @click="moveTask(idx, 'down')"
          >
            <ArrowDown class="w-3.5 h-3.5" />
          </button>
          <button
            type="button"
            data-testid="delete-task-btn"
            class="p-1.5 rounded-lg border border-rose-900/50 bg-rose-950/20 text-rose-400 hover:bg-rose-900/40"
            title="Delete Task"
            @click="removeTask(idx)"
          >
            <Trash2 class="w-3.5 h-3.5" />
          </button>
        </div>
      </div>
    </div>

    <!-- Empty State -->
    <div
      v-else-if="!isAdding"
      class="text-center py-10 rounded-xl bg-space-surface/50 border border-dashed border-space-border p-6"
    >
      <ListTodo class="w-10 h-10 text-gray-600 mx-auto mb-2" />
      <h4 class="text-xs font-mono font-semibold text-gray-300">No Operational Tasks Added</h4>
      <p class="text-[11px] font-mono text-gray-500 max-w-sm mx-auto mt-1 mb-3">
        Add flight procedures, habitat maintenance, and scientific objectives for this mission.
      </p>
      <button
        type="button"
        class="inline-flex items-center gap-1 px-3 py-1.5 text-xs font-mono font-semibold rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white transition-all"
        @click="isAdding = true"
      >
        <Plus class="w-3.5 h-3.5" />
        <span>Add First Task</span>
      </button>
    </div>
  </div>
</template>
