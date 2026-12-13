
<script setup>
import { ref, computed, onMounted } from "vue";
import api from "../services/api";

const tasks = ref([]);
const leads = ref([]);

const loading = ref(false);
const saving = ref(false);
const error = ref("");
const success = ref("");
const search = ref("");
const statusFilter = ref("All");

const showForm = ref(false);
const editingTaskId = ref(null);

const form = ref({
  title: "",
  description: "",
  due_date: "",
  status: "Pending",
  lead_id: "",
});

const statuses = ["Pending", "In Progress", "Completed"];

const filteredTasks = computed(() => {
  return tasks.value.filter((task) => {
    const matchesSearch =
      task.title.toLowerCase().includes(search.value.toLowerCase()) ||
      (task.description || "")
        .toLowerCase()
        .includes(search.value.toLowerCase());

    const matchesStatus =
      statusFilter.value === "All" ||
      task.status === statusFilter.value;

    return matchesSearch && matchesStatus;
  });
});

async function fetchTasks() {
  try {
    loading.value = true;
    const response = await api.get("/tasks");
    tasks.value = response.data;
  } catch (err) {
    error.value = "Unable to load tasks.";
    console.error(err);
  } finally {
    loading.value = false;
  }
}

async function fetchLeads() {
  try {
    const response = await api.get("/leads");
    leads.value = response.data;
  } catch (err) {
    console.error("Unable to load leads:", err);
  }
}

function resetForm() {
  form.value = {
    title: "",
    description: "",
    due_date: "",
    status: "Pending",
    lead_id: "",
  };

  editingTaskId.value = null;
  showForm.value = false;
}

function openCreateForm() {
  resetForm();
  showForm.value = true;
  error.value = "";
  success.value = "";
}

function openEditForm(task) {
  editingTaskId.value = task.id;

  form.value = {
    title: task.title,
    description: task.description || "",
    due_date: task.due_date,
    status: task.status,
    lead_id: task.lead_id ?? "",
  };

  showForm.value = true;
  error.value = "";
  success.value = "";
}

async function saveTask() {
  saving.value = true;
  error.value = "";
  success.value = "";

  const payload = {
    title: form.value.title,
    description: form.value.description || null,
    due_date: form.value.due_date,
    status: form.value.status,
    lead_id: form.value.lead_id
      ? Number(form.value.lead_id)
      : null,
  };

  try {
    if (editingTaskId.value !== null) {
      await api.put(
        `/tasks/${editingTaskId.value}`,
        payload
      );

      success.value = "Task updated successfully.";
    } else {
      await api.post("/tasks", payload);
      success.value = "Task created successfully.";
    }

    resetForm();
    await fetchTasks();
  } catch (err) {
    error.value =
      err.response?.data?.detail ||
      "Unable to save task.";
    console.error(err);
  } finally {
    saving.value = false;
  }
}

async function deleteTask(taskId) {
  const confirmed = window.confirm(
    "Are you sure you want to delete this task?"
  );

  if (!confirmed) return;

  error.value = "";
  success.value = "";

  try {
    await api.delete(`/tasks/${taskId}`);
    success.value = "Task deleted successfully.";
    await fetchTasks();
  } catch (err) {
    error.value = "Unable to delete task.";
    console.error(err);
  }
}

function getLeadName(leadId) {
  if (!leadId) return "General Task";

  const lead = leads.value.find(
    (item) => item.id === leadId
  );

  return lead ? lead.name : `Lead #${leadId}`;
}

onMounted(() => {
  fetchTasks();
  fetchLeads();
});
</script>

<template>
  <section class="tasks-page">
    <div class="tasks-heading">
      <div>
        <h2>Task Management</h2>
        <p>Organize your activities and follow-ups.</p>
      </div>

      <button class="primary-button" @click="openCreateForm">
        + Create Task
      </button>
    </div>

    <p v-if="success" class="success-message">
      {{ success }}
    </p>

    <p v-if="error" class="error-message">
      {{ error }}
    </p>

    <div v-if="showForm" class="task-form-card">
      <h3>
        {{ editingTaskId ? "Edit Task" : "Create New Task" }}
      </h3>

      <form @submit.prevent="saveTask">
        <div class="form-grid">
          <div class="form-group">
            <label>Task Title</label>
            <input
              v-model="form.title"
              type="text"
              minlength="2"
              maxlength="150"
              placeholder="e.g. Call potential customer"
              required
            />
          </div>

          <div class="form-group">
            <label>Due Date</label>
            <input
              v-model="form.due_date"
              type="date"
              required
            />
          </div>

          <div class="form-group">
            <label>Status</label>
            <select v-model="form.status">
              <option
                v-for="status in statuses"
                :key="status"
                :value="status"
              >
                {{ status }}
              </option>
            </select>
          </div>

          <div class="form-group">
            <label>Associated Lead (Optional)</label>
            <select v-model="form.lead_id">
              <option value="">General Task</option>

              <option
                v-for="lead in leads"
                :key="lead.id"
                :value="String(lead.id)"
              >
                {{ lead.name }}
              </option>
            </select>
          </div>

          <div class="form-group full-width">
            <label>Description</label>
            <textarea
              v-model="form.description"
              maxlength="500"
              rows="3"
              placeholder="Describe what needs to be done..."
            ></textarea>
          </div>
        </div>

        <div class="form-actions">
          <button
            type="submit"
            class="primary-button"
            :disabled="saving"
          >
            {{ saving ? "Saving..." : "Save Task" }}
          </button>

          <button
            type="button"
            class="secondary-button"
            @click="resetForm"
          >
            Cancel
          </button>
        </div>
      </form>
    </div>

    <div class="task-toolbar">
      <input
        v-model="search"
        type="text"
        placeholder="Search tasks..."
      />

      <select v-model="statusFilter">
        <option value="All">All Statuses</option>

        <option
          v-for="status in statuses"
          :key="status"
          :value="status"
        >
          {{ status }}
        </option>
      </select>
    </div>

    <div class="task-table-container">
      <table class="task-table">
        <thead>
          <tr>
            <th>Task</th>
            <th>Associated Lead</th>
            <th>Due Date</th>
            <th>Status</th>
            <th>Actions</th>
          </tr>
        </thead>

        <tbody>
          <tr v-if="loading">
            <td colspan="5">Loading tasks...</td>
          </tr>

          <tr
            v-else-if="filteredTasks.length === 0"
          >
            <td colspan="5">No tasks found.</td>
          </tr>

          <tr
            v-for="task in filteredTasks"
            :key="task.id"
          >
            <td>
              <strong>{{ task.title }}</strong>
              <small>{{ task.description }}</small>
            </td>

            <td>{{ getLeadName(task.lead_id) }}</td>

            <td>{{ task.due_date }}</td>

            <td>
              <span
                class="task-status"
                :class="{
                  'task-status-pending': task.status === 'Pending',
                  'task-status-progress': task.status === 'In Progress',
                  'task-status-completed': task.status === 'Completed'
                }"
              >
                {{ task.status }}
              </span>
            </td>

            <td>
              <div class="task-actions">
                <button
                  class="edit-button"
                  @click="openEditForm(task)"
                >
                  Edit
                </button>

                <button
                  class="delete-button"
                  @click="deleteTask(task.id)"
                >
                  Delete
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>
