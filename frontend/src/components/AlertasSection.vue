<!-- By Carlos Dagorret (c) - 2026 -->
<script setup>
import { onMounted, onUnmounted, ref } from 'vue';
import { getAlerts } from '../api/dashboard';
import { formatDate } from '../utils/formatters';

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
  } catch {
    alerts.value = [];
  } finally {
    loading.value = false;
    emitCount();
  }
}

function severityClasses(severity) {
  if (severity === 'critical') return 'border-red-500 bg-red-50';
  if (severity === 'warning') return 'border-amber-500 bg-amber-50';
  return 'border-blue-500 bg-blue-50';
}

function severityBadge(severity) {
  if (severity === 'critical') return 'badge badge-danger';
  if (severity === 'warning') return 'badge badge-warning';
  return 'badge badge-primary';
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
  <div class="space-y-4">
    <div class="flex items-center justify-between">
      <h2 class="text-2xl font-bold text-gray-900">Alertas</h2>
      <button @click="loadAlerts" class="text-blue-600 hover:text-blue-800">
        {{ loading ? 'Actualizando...' : 'Actualizar' }}
      </button>
    </div>

    <div v-if="loading && !alerts.length" class="card text-center text-gray-500 py-10">Cargando alertas...</div>
    <div v-else-if="!alerts.length" class="card text-center text-gray-500 py-10">Sin alertas activas</div>

    <div v-else class="space-y-3">
      <article
        v-for="alert in alerts"
        :key="`${alert.timestamp}-${alert.message}`"
        class="card border-l-4"
        :class="severityClasses(alert.severity)"
      >
        <div class="flex items-start justify-between gap-4">
          <div>
            <div class="text-gray-900 font-semibold">{{ alert.message }}</div>
            <div class="text-sm text-gray-600 mt-1">{{ formatDate(alert.timestamp) }}</div>
          </div>
          <span :class="severityBadge(alert.severity)">{{ alert.severity }}</span>
        </div>
      </article>
    </div>
  </div>
</template>
