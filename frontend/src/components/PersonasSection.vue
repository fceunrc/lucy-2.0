<script setup>
/**
 * LUCY 2.0 - Seccion Personas
 *
 * Funcionalidad:
 * - Tabla de personas con paginacion (20 por pagina)
 * - Busqueda por DNI/nombre
 * - Filtros: Tipo, Status, Fuente
 * - Row expansion para ver cuentas
 * - Botones inline para cambiar estado de cuentas
 *
 * Estados y acciones:
 * Teams:
 *   - active -> [Block] [Suspend]
 *   - blocked/suspended -> [Unblock]
 * Moodle:
 *   - active -> [Deactivate]
 *   - inactive -> [Activate]
 *
 * API:
 * - GET /dashboard/api/persons?page=N&search=X&type=Y&status=Z&source=W
 * - PATCH /dashboard/api/accounts/{id}/status { "status": "blocked" }
 */
import { computed, onMounted, ref, watch } from 'vue';
import { getPersons } from '../api/dashboard';
import {
  PAGE_SIZE,
  PERSON_TYPES,
  SOURCES,
  STATUSES,
  debounce,
  formatDate,
  formatPersonType,
  formatStatus,
} from '../utils/formatters';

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

function resetPage() {
  currentPage.value = 1;
}

function onFilter() {
  resetPage();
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

function getTypeSeverity(type) {
  if (type === 'student') return 'primary';
  if (type === 'postgraduate') return 'warning';
  return 'danger';
}

function getStatusSeverity(status) {
  if (status === 'active') return 'success';
  if (status === 'suspended') return 'warning';
  return 'danger';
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

    <div class="card space-y-4">
      <div class="grid grid-cols-1 md:grid-cols-5 gap-4">
        <input
          v-model="search"
          type="text"
          placeholder="Buscar DNI o nombre"
          class="input-base md:col-span-2"
          @keyup.enter="onFilter"
        />

        <select v-model="typeFilter" class="input-base">
          <option value="">Todos</option>
          <option v-for="item in typeOptions" :key="item.value" :value="item.value">{{ item.label }}</option>
        </select>

        <select v-model="statusFilter" class="input-base">
          <option value="">Todos</option>
          <option v-for="item in statusOptions" :key="item.value" :value="item.value">{{ item.label }}</option>
        </select>

        <select v-model="sourceFilter" class="input-base">
          <option value="">Todos</option>
          <option v-for="item in sourceOptions" :key="item.value" :value="item.value">{{ item.label }}</option>
        </select>
      </div>

      <div class="flex gap-2">
        <button @click="onFilter" class="btn-primary">Buscar</button>
        <button
          @click="clearFilters"
          class="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg font-semibold hover:bg-gray-300 transition-all"
        >
          Limpiar
        </button>
      </div>
    </div>

    <div class="card overflow-hidden">
      <div v-if="loading" class="py-10 text-center text-gray-500">Cargando...</div>

      <table v-else class="w-full">
        <thead class="bg-gray-100 border-b border-gray-300">
          <tr>
            <th class="px-6 py-3 text-left text-sm font-semibold text-gray-700"></th>
            <th class="px-6 py-3 text-left text-sm font-semibold text-gray-700">DNI</th>
            <th class="px-6 py-3 text-left text-sm font-semibold text-gray-700">Nombre</th>
            <th class="px-6 py-3 text-left text-sm font-semibold text-gray-700">Email</th>
            <th class="px-6 py-3 text-left text-sm font-semibold text-gray-700">Tipo</th>
            <th class="px-6 py-3 text-left text-sm font-semibold text-gray-700">Status</th>
            <th class="px-6 py-3 text-left text-sm font-semibold text-gray-700">Cuentas</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-200">
          <template v-for="person in persons" :key="person.id">
            <tr class="hover:bg-gray-50 transition-colors cursor-pointer" @click="toggleRow(person.id)">
              <td class="px-6 py-4 text-gray-500">
                {{ expandedRows[person.id] ? '▾' : '▸' }}
              </td>
              <td class="px-6 py-4 text-sm text-gray-900 font-medium">{{ person.dni }}</td>
              <td class="px-6 py-4 text-sm text-gray-900">{{ person.nombre }}</td>
              <td class="px-6 py-4 text-sm text-gray-600">{{ person.email_personal || '-' }}</td>
              <td class="px-6 py-4">
                <span :class="['badge', `badge-${getTypeSeverity(person.person_type)}`]">
                  {{ formatPersonType(person.person_type) }}
                </span>
              </td>
              <td class="px-6 py-4">
                <span :class="['badge', `badge-${getStatusSeverity(person.status)}`]">
                  {{ formatStatus(person.status).label }}
                </span>
              </td>
              <td class="px-6 py-4 text-sm">
                <div class="flex gap-2 flex-wrap">
                  <span v-for="account in person.accounts" :key="account.id" class="badge badge-primary">
                    {{ account.service.toUpperCase() }}
                  </span>
                </div>
              </td>
            </tr>

            <tr v-if="expandedRows[person.id]" class="bg-gray-50">
              <td colspan="7" class="px-6 py-6">
                <div class="card">
                  <h3 class="text-lg font-bold text-gray-900 mb-2">{{ person.nombre }}</h3>
                  <p class="text-sm text-gray-600 mb-4">DNI {{ person.dni }} · {{ formatDate(person.created_at) }}</p>

                  <div class="space-y-4">
                    <div
                      v-for="account in person.accounts"
                      :key="account.id"
                      class="flex items-center justify-between bg-white border border-gray-300 rounded-lg p-4 hover:border-gray-400 transition-colors"
                    >
                      <div class="flex items-center gap-4">
                        <span
                          :class="[
                            'badge font-bold',
                            account.service === 'teams'
                              ? 'bg-blue-100 text-blue-800'
                              : account.service === 'moodle'
                                ? 'bg-orange-100 text-orange-800'
                                : 'bg-slate-100 text-slate-800'
                          ]"
                        >
                          {{ account.service.toUpperCase() }}
                        </span>
                        <span class="text-sm font-mono text-gray-600">{{ account.account_id || '-' }}</span>
                        <span :class="['badge', account.status === 'active' ? 'badge-success' : 'badge-danger']">
                          {{ account.status }}
                        </span>
                      </div>

                      <div class="flex gap-2">
                        <button
                          v-if="account.service === 'teams' && account.status === 'active'"
                          @click.stop="changeStatus(account.id, 'blocked')"
                          class="btn-danger"
                        >
                          🔒 Block
                        </button>
                        <button
                          v-if="account.service === 'teams' && account.status === 'active'"
                          @click.stop="changeStatus(account.id, 'suspended')"
                          class="btn-warning"
                        >
                          ⏸️ Suspend
                        </button>
                        <button
                          v-if="account.service === 'teams' && (account.status === 'blocked' || account.status === 'suspended')"
                          @click.stop="changeStatus(account.id, 'active')"
                          class="btn-success"
                        >
                          🔓 Unblock
                        </button>

                        <button
                          v-if="account.service === 'moodle' && account.status === 'active'"
                          @click.stop="changeStatus(account.id, 'inactive')"
                          class="btn-warning"
                        >
                          ❌ Deactivate
                        </button>
                        <button
                          v-if="account.service === 'moodle' && account.status === 'inactive'"
                          @click.stop="changeStatus(account.id, 'active')"
                          class="btn-success"
                        >
                          ✅ Activate
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              </td>
            </tr>
          </template>
        </tbody>
      </table>
    </div>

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
