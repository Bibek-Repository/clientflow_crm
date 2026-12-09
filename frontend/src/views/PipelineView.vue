
<script setup>
import { ref, computed, onMounted } from "vue";
import api from "../services/api";

// All possible pipeline stages
const leadStatuses = [
  "New",
  "Contacted",
  "Qualified",
  "Proposal",
  "Won",
  "Lost",
];

// Lead data and loading state
const leads = ref([]);
const loading = ref(true);
const error = ref("");
const success = ref("");

// Drag-and-drop state
const draggedLeadId = ref(null);
const dragOverStatus = ref(null);
const updatingLeadId = ref(null);

// Group leads according to their status
const pipelineColumns = computed(() => {
  return leadStatuses.map((status) => ({
    status,
    leads: leads.value.filter((lead) => lead.status === status),
  }));
});

// Fetch leads from FastAPI
async function fetchLeads() {
  loading.value = true;
  error.value = "";

  try {
    const response = await api.get("/leads");
    leads.value = response.data;
  } catch (err) {
    error.value = "Unable to load the sales pipeline.";
    console.error(err);
  } finally {
    loading.value = false;
  }
}

// Start dragging a lead card
function startDragging(lead) {
  draggedLeadId.value = lead.id;
}

// Reset drag state
function resetDrag() {
  draggedLeadId.value = null;
  dragOverStatus.value = null;
}

// Move a lead to another pipeline stage
async function moveLead(newStatus) {
  if (draggedLeadId.value === null) return;

  const lead = leads.value.find(
    (item) => item.id === draggedLeadId.value
  );

  if (!lead || lead.status === newStatus) {
    resetDrag();
    return;
  }

  updatingLeadId.value = lead.id;
  error.value = "";
  success.value = "";

  try {
    // The backend expects all lead fields during an update
    const updatedLead = {
      name: lead.name,
      email: lead.email,
      phone: lead.phone,
      company: lead.company,
      source: lead.source,
      status: newStatus,
    };

    await api.put(`/leads/${lead.id}`, updatedLead);

    success.value = `${lead.name} moved to ${newStatus}.`;

    // Refresh the board with updated database data
    await fetchLeads();

  } catch (err) {
    error.value =
      err.response?.data?.detail ||
      "Unable to update the lead status.";

    console.error(err);
  } finally {
    updatingLeadId.value = null;
    resetDrag();
  }
}

// Load pipeline when page opens
onMounted(() => {
  fetchLeads();
});
</script>

<template>
  <section class="pipeline-page">

    <!-- Page heading -->
    <div class="pipeline-heading">
      <div>
        <h2>Sales Pipeline</h2>
        <p>Track your leads through every stage of the sales process.</p>
      </div>

      <button class="primary-button" @click="fetchLeads">
        Refresh Pipeline
      </button>
    </div>

    <!-- Messages -->
    <p v-if="success" class="success-message">
      {{ success }}
    </p>

    <p v-if="error" class="error-message">
      {{ error }}
    </p>

    <!-- Loading -->
    <div v-if="loading" class="pipeline-message">
      Loading sales pipeline...
    </div>

    <!-- Kanban board -->
    <div v-else class="kanban-board">

      <div
        v-for="column in pipelineColumns"
        :key="column.status"
        class="kanban-column"
        :class="{
          'kanban-column--drag-over':
            dragOverStatus === column.status
        }"
        @dragover.prevent="dragOverStatus = column.status"
        @dragleave="dragOverStatus = null"
        @drop.prevent="moveLead(column.status)"
      >

        <!-- Column heading -->
        <div class="kanban-column-heading">
          <h3>{{ column.status }}</h3>

          <span class="kanban-count">
            {{ column.leads.length }}
          </span>
        </div>

        <!-- Lead cards -->
        <div class="kanban-cards">

          <div
            v-for="lead in column.leads"
            :key="lead.id"
            class="kanban-card"
            :class="{
              'kanban-card--dragging':
                draggedLeadId === lead.id
            }"
            :draggable="updatingLeadId !== lead.id"
            @dragstart="startDragging(lead)"
            @dragend="resetDrag"
          >

            <div class="kanban-card-top">
              <span class="kanban-lead-id">
                #{{ lead.id }}
              </span>

              <span
                v-if="updatingLeadId === lead.id"
                class="kanban-updating"
              >
                Updating...
              </span>
            </div>

            <h4>{{ lead.name }}</h4>

            <p class="kanban-company">
              {{ lead.company }}
            </p>

            <div class="kanban-card-details">
              <p>{{ lead.email }}</p>
              <p>{{ lead.phone }}</p>
            </div>

            <div class="kanban-card-footer">
              <span class="kanban-source">
                {{ lead.source }}
              </span>

              <span class="kanban-drag-hint">
                Drag to move
              </span>
            </div>

          </div>

          <!-- Empty column message -->
          <div
            v-if="column.leads.length === 0"
            class="kanban-empty"
          >
            Drop leads here
          </div>

        </div>

      </div>

    </div>

  </section>
</template>
