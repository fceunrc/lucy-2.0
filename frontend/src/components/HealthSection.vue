<!-- By Carlos Dagorret (c) - 2026 -->
<script setup>
import { onMounted, onUnmounted, ref } from 'vue';
import { getHealth } from '../api/dashboard';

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

function statusClasses(status) {
  if (status === 'ok') return 'badge badge-success';
  if (status === 'slow') return 'badge badge-warning';
  return 'badge badge-danger';
}

function statusLabel(status) {
  if (status === 'ok') return 'OK';
  if (status === 'slow') return 'Lento';
  if (status === 'unknown') return 'Desconocido';
  return 'Error';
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
  <div class="space-y-4">
    <div class="flex items-center justify-between">
      <h2 class="text-2xl font-bold text-gray-900">Health</h2>
      <button @click="loadHealth" class="text-blue-600 hover:text-blue-800">
        {{ loading ? 'Actualizando...' : 'Actualizar' }}
      </button>
    </div>

    <div class="card overflow-x-auto">
      <table class="w-full text-sm">
        <thead class="table-header bg-gray-100">
          <tr>
            <th class="px-6 py-3 text-left font-semibold text-gray-700">Servicio</th>
            <th class="px-6 py-3 text-left font-semibold text-gray-700">Estado</th>
            <th class="px-6 py-3 text-left font-semibold text-gray-700">Detalles</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-200">
          <tr v-for="service in services" :key="service.name" class="table-row">
            <td class="px-6 py-4 text-gray-900 font-semibold">{{ service.name }}</td>
            <td class="px-6 py-4">
              <span :class="statusClasses(service.status)">{{ statusLabel(service.status) }}</span>
            </td>
            <td class="px-6 py-4 text-gray-700">{{ service.details || '-' }}</td>
          </tr>
          <tr v-if="!services.length">
            <td colspan="3" class="px-6 py-8 text-center text-gray-500">Sin datos de health</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
