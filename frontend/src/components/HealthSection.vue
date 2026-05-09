<script setup>
import { onMounted, onUnmounted, ref } from 'vue';
import { getHealth } from '../api/dashboard';
import { formatStatus } from '../utils/formatters';

const services = ref([]);
const loading = ref(false);
let timer = null;

async function loadHealth() {
  loading.value = true;

  try {
    const data = await getHealth();
    services.value = data.services || [];
  } catch {
    services.value = [];
  } finally {
    loading.value = false;
  }
}

function serviceIcon(name) {
  return {
    PostgreSQL: 'pi pi-database',
    Redis: 'pi pi-server',
    'Teams API': 'pi pi-microsoft',
    'Moodle API': 'pi pi-book',
    'SIAL API': 'pi pi-building',
  }[name] || 'pi pi-circle';
}

onMounted(() => {
  loadHealth();
  timer = setInterval(loadHealth, 10_000);
});

onUnmounted(() => {
  clearInterval(timer);
});
</script>

<template>
  <section>
    <div class="section-header">
      <h2><i class="pi pi-heart" /> Health</h2>
      <div class="header-actions">
        <span class="muted">Refresh 10s</span>
        <Button icon="pi pi-refresh" label="Actualizar" severity="secondary" outlined :loading="loading" @click="loadHealth" />
      </div>
    </div>

    <div v-if="loading && !services.length" class="loading-overlay">
      <i class="pi pi-spin pi-spinner" />
    </div>

    <table v-else class="simple-table">
      <thead>
        <tr>
          <th>Servicio</th>
          <th>Estado</th>
          <th>Detalles</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="service in services" :key="service.name" :class="`health-row health-${service.status}`">
          <td class="strong">
            <i :class="serviceIcon(service.name)" />
            {{ service.name }}
          </td>
          <td>
            <Tag
              :icon="formatStatus(service.status).icon"
              :severity="formatStatus(service.status).severity"
              :value="formatStatus(service.status).label"
            />
          </td>
          <td>{{ service.details || '-' }}</td>
        </tr>
        <tr v-if="!services.length">
          <td colspan="3" class="empty-state">Sin datos de health</td>
        </tr>
      </tbody>
    </table>
  </section>
</template>
