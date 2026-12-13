
<script setup>
import { RouterLink } from "vue-router";
</script>

<template>
  <aside class="sidebar">
    <div class="sidebar-brand">
      <h2>ClientFlow</h2>
      <span>CRM PLATFORM</span>
    </div>

    <nav class="sidebar-navigation">
      <p class="nav-heading">MAIN MENU</p>

      <RouterLink to="/" class="nav-link">
        <span>Dashboard</span>
      </RouterLink>

      <RouterLink to="/customers" class="nav-link">
        <span>Customers</span>
      </RouterLink>

      <RouterLink to="/leads" class="nav-link">
        <span>Leads</span>
      </RouterLink>

      <RouterLink to="/pipeline" class="nav-link">
        <span>Sales Pipeline</span>
      </RouterLink>

      <RouterLink to="/tasks" class="nav-link">
        <span>Tasks</span>
      </RouterLink>
    </nav>

    <div class="sidebar-footer">
      <p>ClientFlow CRM</p>
      <small>Version 1.0.0</small>
    </div>
  </aside>
</template>
