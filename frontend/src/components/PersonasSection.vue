<script setup>
import { ref, onMounted, watch } from 'vue';
import { getPersons } from '../api/dashboard';
import {
  PAGE_SIZE,
  PERSON_TYPES,
  SOURCES,
  STATUSES,
  debounce,
  formatDate,
  formatPersonType,
  formatSource,
  formatStatus,
  getPersonTypeMeta,
  getServiceMeta,
  getSourceColor,
} from '../utils/formatters';

const persons = ref([]);
const total = ref(0);
const first = ref(0);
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
const emptyOption = { label: 'Todos', value: '' };
const typeOptions = [emptyOption, ...PERSON_TYPES];
const statusOptions = [emptyOption, ...STATUSES.filter((item) => ['active', 'suspended', 'deleted'].includes(item.value))];
const sourceOptions = [emptyOption, ...SOURCES];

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
        status: account.status?.toLowerCase().trim() || "active",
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
  first.value = 0;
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

function onPage(event) {
  first.value = event.first;
  currentPage.value = event.page + 1;
  loadPersons();
}

function getCookie(name) {
  const value = `; ${document.cookie}`;
  const parts = value.split(`; ${name}=`);
  if (parts.length === 2) return parts.pop().split(";").shift();
  return "";
}

async function changeStatus(accountId, newStatus) {
  // FEATURE: Account Status Change (Dashboard)
  // TODO (Future): Show Toast success/error (PrimeVue)
  // TODO (Future): Add button loading spinner while changing
  // TODO (Future): Add confirmation modal before critical changes
  // TODO (Future): Optimistic update (change UI antes de respuesta API)
  try {
    const response = await fetch(`/dashboard/api/accounts/${accountId}/status`, {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": getCookie("csrftoken"),
      },
      credentials: "same-origin",
      body: JSON.stringify({ status: newStatus }),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "Error changing status");
    }
    // Future: showSuccessToast(`Status changed to ${newStatus}`);
    await loadPersons();
  } catch (err) {
    error.value = err?.message || "Error changing status";
    // Future: showErrorToast(error.value);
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
  <section>
    <div class="section-header">
      <h2><i class="pi pi-users" /> Personas</h2>
      <span class="muted">{{ total }} registros</span>
    </div>

    <div class="filter-bar">
      <span class="p-input-icon-left filter-search">
        <i class="pi pi-search" />
        <InputText
          v-model="search"
          placeholder="Buscar DNI o nombre"
          @keyup.enter="onFilter"
        />
      </span>

      <Select
        v-model="typeFilter"
        :options="typeOptions"
        option-label="label"
        option-value="value"
        placeholder="Tipo"
      />

      <Select
        v-model="statusFilter"
        :options="statusOptions"
        option-label="label"
        option-value="value"
        placeholder="Status"
      />

      <Select
        v-model="sourceFilter"
        :options="sourceOptions"
        option-label="label"
        option-value="value"
        placeholder="Fuente"
      />

      <Button icon="pi pi-search" label="Buscar" @click="onFilter" />
      <Button icon="pi pi-times" label="Limpiar" severity="secondary" outlined @click="clearFilters" />
    </div>

    <Message v-if="error" severity="error" :closable="false" class="dashboard-error">
      {{ error }}
    </Message>

    <DataTable
      v-model:expandedRows="expandedRows"
      :value="persons"
      :loading="loading"
      :lazy="true"
      :paginator="true"
      :rows="pageSize"
      :first="first"
      :total-records="total"
      data-key="id"
      striped-rows
      paginator-template="FirstPageLink PrevPageLink CurrentPageReport NextPageLink LastPageLink"
      current-page-report-template="{first} - {last} de {totalRecords}"
      @page="onPage"
    >
      <template #empty>
        <div class="empty-state">
          <i class="pi pi-inbox" />
          <span>Sin resultados</span>
        </div>
      </template>

      <Column expander style="width: 3rem" />
      <Column field="dni" header="DNI" style="min-width: 8rem" />
      <Column field="nombre" header="Nombre" style="min-width: 14rem" />

      <Column field="email_personal" header="Email" style="min-width: 16rem">
        <template #body="{ data }">
          <span class="ellipsis" :title="data.email_personal">{{ data.email_personal || '-' }}</span>
        </template>
      </Column>

      <Column field="person_type" header="Tipo" style="min-width: 10rem">
        <template #body="{ data }">
          <Tag
            :icon="getPersonTypeMeta(data.person_type).icon"
            :severity="getPersonTypeMeta(data.person_type).severity"
            :value="formatPersonType(data.person_type)"
          />
        </template>
      </Column>

      <Column field="status" header="Status" style="min-width: 10rem">
        <template #body="{ data }">
          <Tag
            :icon="formatStatus(data.status).icon"
            :severity="formatStatus(data.status).severity"
            :value="formatStatus(data.status).label"
          />
        </template>
      </Column>

      <Column field="source" header="Fuente" style="min-width: 9rem">
        <template #body="{ data }">
          <span class="source-chip" :style="{ borderColor: getSourceColor(data.source), color: getSourceColor(data.source) }">
            {{ formatSource(data.source) }}
          </span>
        </template>
      </Column>

        <Column header="Cuentas" style="min-width: 14rem">
          <template #body="{ data }">
            <div v-if="data.accounts && data.accounts.length" class="account-summary">
              <Tag
                v-for="account in data.accounts"
                :key="account.service"
                :value="getServiceMeta(account.service).label"
                :severity="getServiceMeta(account.service).severity"
                :title="`${getServiceMeta(account.service).label}: ${formatStatus(account.status).label}`"
              />
            </div>
            <span v-else class="muted">Sin cuentas</span>
          </template>
        </Column>

      <template #expansion="{ data }">
        <!-- FEATURE: Account Status Change (Dashboard)
             Status: IMPLEMENTED - Botones funcionales en row expansion

             Future enhancements:
             - Toast notifications (PrimeVue Message) para feedback
             - Loading state en botón durante cambio
             - Confirmación dialog para cambios críticos (block, suspend, graduated)
             - Refresh automático de tabla sin full reload

             API: PATCH /dashboard/api/accounts/{id}/status
                  Body: { "status": "blocked" }
        -->
        <div class="detail-panel">
          <div class="detail-head">
            <div>
              <h3>{{ data.nombre }}</h3>
              <span class="muted">DNI {{ data.dni }} · creado {{ formatDate(data.created_at) }}</span>
            </div>
            <div class="detail-tags">
              <Tag
                :icon="getPersonTypeMeta(data.person_type).icon"
                :severity="getPersonTypeMeta(data.person_type).severity"
                :value="formatPersonType(data.person_type)"
              />
              <Tag
                :icon="formatStatus(data.status).icon"
                :severity="formatStatus(data.status).severity"
                :value="formatStatus(data.status).label"
              />
            </div>
          </div>

          <div class="detail-grid">
            <div><span>Email</span>{{ data.email_personal || '-' }}</div>
            <div><span>Fuente</span>{{ formatSource(data.source) }}</div>
          </div>

          <div class="accounts-title">Cuentas</div>
          <div v-if="data.accounts && data.accounts.length" class="accounts-grid">
            <div v-for="account in data.accounts" :key="account.id" class="account-row">
              <span class="service-badge" :class="account.service">
                {{ account.service.toUpperCase() }}
              </span>
              <span class="mono">{{ account.account_id || '-' }}</span>
              <span class="status-badge" :class="account.status">
                {{ account.status }}
              </span>
              <div class="account-actions">
                <button
                  v-if="account.service === 'teams' && account.status === 'active'"
                  class="btn btn-danger"
                  @click="changeStatus(account.id, 'blocked')"
                >
                  Block
                </button>
                <button
                  v-if="account.service === 'teams' && account.status === 'blocked'"
                  class="btn btn-success"
                  @click="changeStatus(account.id, 'active')"
                >
                  Unblock
                </button>
                <button
                  v-if="account.service === 'teams' && account.status === 'active'"
                  class="btn btn-warning"
                  @click="changeStatus(account.id, 'suspended')"
                >
                  Suspend
                </button>
                <button
                  v-if="account.service === 'moodle' && account.status === 'active'"
                  class="btn btn-warning"
                  @click="changeStatus(account.id, 'inactive')"
                >
                  Deactivate
                </button>
                <button
                  v-if="account.service === 'moodle' && account.status === 'inactive'"
                  class="btn btn-success"
                  @click="changeStatus(account.id, 'active')"
                >
                  Activate
                </button>
              </div>
            </div>
          </div>
          <div v-else class="muted">Sin cuentas registradas</div>
        </div>
      </template>
    </DataTable>
  </section>
</template>

<style scoped>
.service-badge {
  font-weight: 700;
  padding: 4px 8px;
  border-radius: 3px;
  font-size: 12px;
  color: #fff;
}

.service-badge.teams {
  background: #0078d4;
}

.service-badge.moodle {
  background: #f77600;
}

.service-badge.sial {
  background: #4b5563;
}

.service-badge.evelia {
  background: #059669;
}

.status-badge {
  padding: 4px 8px;
  border-radius: 3px;
  font-size: 12px;
  font-weight: 700;
}

.status-badge.active {
  background: #28a745;
  color: #fff;
}

.status-badge.blocked {
  background: #dc3545;
  color: #fff;
}

.status-badge.suspended {
  background: #ffc107;
  color: #111;
}

.status-badge.inactive {
  background: #6c757d;
  color: #fff;
}

.status-badge.graduated {
  background: #0d6efd;
  color: #fff;
}

.status-badge.abandoned {
  background: #8b0000;
  color: #fff;
}

.account-actions {
  margin-left: auto;
  display: flex;
  gap: 5px;
}

.btn {
  padding: 5px 10px;
  border: none;
  border-radius: 3px;
  cursor: pointer;
  font-size: 12px;
}

.btn-danger {
  background: #dc3545;
  color: #fff;
}

.btn-success {
  background: #28a745;
  color: #fff;
}

.btn-warning {
  background: #ffc107;
  color: #111;
}
</style>
