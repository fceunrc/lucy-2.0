<!-- By Carlos Dagorret (c) - 2026 -->
<template>
  <div class="space-y-4">
    <div class="flex items-center justify-between">
      <h2 class="text-2xl font-bold text-gray-900">Auditoria</h2>
      <span class="text-gray-600">{{ total }} registros</span>
    </div>

    <div class="card">
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <input
          v-model="search"
          type="text"
          placeholder="Buscar DNI"
          class="input-base"
          @keyup.enter="onFilter"
        />
        <input
          v-model="dateFrom"
          type="date"
          class="input-base"
          @change="onFilter"
        />
        <input
          v-model="dateTo"
          type="date"
          class="input-base"
          @change="onFilter"
        />
      </div>
      <div class="flex gap-2 mt-4">
        <button @click="onFilter" class="btn-primary">Filtrar</button>
        <button
          @click="clearFilters"
          class="px-4 py-2 bg-gray-300 text-gray-800 rounded-lg font-semibold hover:bg-gray-400 transition-all"
        >
          Limpiar
        </button>
      </div>
    </div>

    <div class="card overflow-x-auto">
      <table class="w-full text-sm">
        <thead class="table-header bg-gray-100">
          <tr>
            <th class="px-6 py-3 text-left font-semibold text-gray-700">Hora</th>
            <th class="px-6 py-3 text-left font-semibold text-gray-700">DNI</th>
            <th class="px-6 py-3 text-left font-semibold text-gray-700">Accion</th>
            <th class="px-6 py-3 text-left font-semibold text-gray-700">Resultado</th>
            <th class="px-6 py-3 text-left font-semibold text-gray-700">Error</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-200">
          <tr v-for="log in logs" :key="log.id" class="table-row hover:bg-gray-50">
            <td class="px-6 py-4 text-gray-900 font-mono text-xs">{{ formatDate(log.timestamp) }}</td>
            <td class="px-6 py-4 text-gray-900 font-mono">{{ log.person?.dni || '-' }}</td>
            <td class="px-6 py-4 text-gray-900">{{ log.action }}</td>
            <td class="px-6 py-4">
              <span :class="['badge', log.status === 'success' ? 'badge-success' : 'badge-danger']">
                {{ log.status === 'success' ? 'Correcto' : 'Error' }}
              </span>
            </td>
            <td class="px-6 py-4 text-red-600 text-xs">{{ log.error_message || '-' }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="flex items-center justify-between">
      <div class="text-gray-600 text-sm">
        {{ (currentPage - 1) * pageSize + 1 }} - {{ Math.min(currentPage * pageSize, total) }} de {{ total }}
      </div>
      <div class="flex gap-2">
        <button
          v-if="currentPage > 1"
          @click="currentPage -= 1; loadLogs()"
          class="px-3 py-2 bg-gray-300 rounded hover:bg-gray-400 transition"
        >
          Anterior
        </button>
        <button
          v-if="currentPage * pageSize < total"
          @click="currentPage += 1; loadLogs()"
          class="px-3 py-2 bg-gray-300 rounded hover:bg-gray-400 transition"
        >
          Siguiente
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue';
import { getAudit } from '../api/dashboard';
import { PAGE_SIZE, formatDate } from '../utils/formatters';

const logs = ref([]);
const total = ref(0);
const currentPage = ref(1);
const pageSize = PAGE_SIZE;
const search = ref('');
const dateFrom = ref('');
const dateTo = ref('');

async function loadLogs() {
  try {
    const data = await getAudit(
      currentPage.value,
      search.value.trim(),
      dateFrom.value,
      dateTo.value,
    );
    logs.value = data.results || [];
    total.value = data.count || 0;
  } catch {
    logs.value = [];
    total.value = 0;
  }
}

function onFilter() {
  currentPage.value = 1;
  loadLogs();
}

function clearFilters() {
  search.value = '';
  dateFrom.value = '';
  dateTo.value = '';
  onFilter();
}

onMounted(loadLogs);
</script>
