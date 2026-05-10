<!-- By Carlos Dagorret (c) - 2026 -->
<script setup>
import { computed, onMounted, ref, watch } from 'vue';
import { getPersons } from '../api/dashboard';
import { PAGE_SIZE, PERSON_TYPES, SOURCES, STATUSES, debounce } from '../utils/formatters';
import PersonasFilters from './personas/PersonasFilters.vue';
import PersonasTable from './personas/PersonasTable.vue';

const persons = ref([]);
const total = ref(0);
const currentPage = ref(1);
const loading = ref(false);
const expandedRows = ref({});
const error = ref('');

const search = ref('');
const typeFilter = ref('');
const statusFilter = ref('');
const sourceFilter = ref('');

let skipFilterWatch = false;

const pageSize = PAGE_SIZE;
const totalPages = computed(() => Math.max(1, Math.ceil(total.value / pageSize)));
const typeOptions = PERSON_TYPES;
const statusOptions = STATUSES.filter((item) => ['active', 'suspended', 'deleted'].includes(item.value));
const sourceOptions = SOURCES;

function normalizeAccountStatus(status) {
  const statusMap = {
    activo: 'active',
    bloqueado: 'blocked',
    suspendido: 'suspended',
    inactivo: 'inactive',
    graduado: 'graduated',
    abandonado: 'abandoned',
  };
  const normalizedStatus = status?.toLowerCase().trim();
  return statusMap[normalizedStatus] || normalizedStatus || 'active';
}

async function loadPersons() {
  loading.value = true;
  error.value = '';
  try {
    const data = await getPersons(
      currentPage.value,
      search.value.trim(),
      typeFilter.value,
      statusFilter.value,
      sourceFilter.value,
    );
    persons.value = (data.results || []).map((person) => ({
      ...person,
      accounts: (person.accounts || []).map((account) => ({
        ...account,
        status: normalizeAccountStatus(account.status),
      })),
    }));
    total.value = data.count || 0;
    expandedRows.value = {};
  } catch (err) {
    persons.value = [];
    total.value = 0;
    error.value = err?.message || 'No se pudo cargar Personas';
  } finally {
    loading.value = false;
  }
}

function onFilter() {
  currentPage.value = 1;
  loadPersons();
}

const applySearchFilter = debounce(onFilter, 350);

function clearFilters() {
  skipFilterWatch = true;
  search.value = '';
  typeFilter.value = '';
  statusFilter.value = '';
  sourceFilter.value = '';
  skipFilterWatch = false;
  onFilter();
}

function toggleRow(personId) {
  expandedRows.value = {
    ...expandedRows.value,
    [personId]: !expandedRows.value[personId],
  };
}

function getCookie(name) {
  const value = `; ${document.cookie}`;
  const parts = value.split(`; ${name}=`);
  if (parts.length === 2) return parts.pop().split(';').shift();
  return '';
}

async function changeStatus(accountId, newStatus) {
  try {
    const response = await fetch(`/dashboard/api/accounts/${accountId}/status`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': getCookie('csrftoken'),
      },
      credentials: 'same-origin',
      body: JSON.stringify({ status: newStatus }),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || 'Error changing status');
    }
    await loadPersons();
  } catch (err) {
    error.value = err?.message || 'Error changing status';
  }
}

function prevPage() {
  if (currentPage.value > 1) {
    currentPage.value -= 1;
    loadPersons();
  }
}

function nextPage() {
  if (currentPage.value < totalPages.value) {
    currentPage.value += 1;
    loadPersons();
  }
}

watch([typeFilter, statusFilter, sourceFilter], () => {
  if (!skipFilterWatch) onFilter();
});

watch(search, () => {
  if (!skipFilterWatch) applySearchFilter();
});

onMounted(loadPersons);
</script>

<template>
  <div class="space-y-6">
    <div class="flex items-center justify-between">
      <h2 class="text-2xl font-bold text-gray-900">👥 Personas</h2>
      <span class="text-gray-600">{{ total }} registros</span>
    </div>

    <div v-if="error" class="card border-danger-500 bg-danger-100 text-danger-800">
      {{ error }}
    </div>

    <PersonasFilters
      :search="search"
      :type-filter="typeFilter"
      :status-filter="statusFilter"
      :source-filter="sourceFilter"
      :type-options="typeOptions"
      :status-options="statusOptions"
      :source-options="sourceOptions"
      @update:search="search = $event"
      @update:type-filter="typeFilter = $event"
      @update:status-filter="statusFilter = $event"
      @update:source-filter="sourceFilter = $event"
      @filter="onFilter"
      @clear="clearFilters"
    />

    <PersonasTable
      :persons="persons"
      :loading="loading"
      :expanded-rows="expandedRows"
      @toggle-row="toggleRow"
      @change-status="changeStatus"
    />

    <div class="flex items-center justify-end gap-3">
      <button class="btn-primary disabled:opacity-50 disabled:cursor-not-allowed" :disabled="currentPage <= 1" @click="prevPage">
        Anterior
      </button>
      <span class="text-sm text-gray-600">Pagina {{ currentPage }} de {{ totalPages }}</span>
      <button
        class="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
        :disabled="currentPage >= totalPages"
        @click="nextPage"
      >
        Siguiente
      </button>
    </div>
  </div>
</template>
