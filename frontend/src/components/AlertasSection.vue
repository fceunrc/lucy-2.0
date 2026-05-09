<script setup>
import { onMounted, onUnmounted, ref } from 'vue';
import { getAlerts } from '../api/dashboard';
import { formatDate, formatStatus } from '../utils/formatters';

const emit = defineEmits(['count']);

const alerts = ref([]);
const loading = ref(false);
let timer = null;

function emitCount() {
  const count = alerts.value.filter((alert) => ['critical', 'warning'].includes(alert.severity)).length;
  emit('count', count);
}

async function loadAlerts() {
  loading.value = true;

  try {
    const data = await getAlerts();
    alerts.value = data.alerts || [];
    emitCount();
  } catch {
    alerts.value = [];
    emitCount();
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  loadAlerts();
  timer = setInterval(loadAlerts, 30_000);
});

onUnmounted(() => {
  clearInterval(timer);
});
</script>

<template>
  <section>
    <div class="section-header">
      <h2><i class="pi pi-bell" /> Alertas</h2>
      <div class="header-actions">
        <span class="muted">Refresh 30s</span>
        <Button icon="pi pi-refresh" label="Actualizar" severity="secondary" outlined :loading="loading" @click="loadAlerts" />
      </div>
    </div>

    <div v-if="loading && !alerts.length" class="loading-overlay">
      <i class="pi pi-spin pi-spinner" />
    </div>

    <div v-else-if="!alerts.length" class="empty-state large">
      <i class="pi pi-check-circle" />
      <span>Sin alertas activas</span>
    </div>

    <div v-else class="alerts-list">
      <article
        v-for="alert in alerts"
        :key="`${alert.timestamp}-${alert.message}`"
        :class="`alert-item alert-${alert.severity}`"
      >
        <i :class="formatStatus(alert.severity).icon" class="alert-icon" />

        <div class="alert-content">
          <div class="alert-message">{{ alert.message }}</div>
          <div class="muted">{{ formatDate(alert.timestamp) }}</div>
        </div>

        <Tag
          :severity="formatStatus(alert.severity).severity"
          :value="formatStatus(alert.severity).label"
        />
      </article>
    </div>
  </section>
</template>
