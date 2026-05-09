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
      accounts: (person.accounts || []).map((account) => {
        // Mapear status español → inglés
        const statusMap = {
          activo: "active",
          bloqueado: "blocked",
          suspendido: "suspended",
          inactivo: "inactive",
          graduado: "graduated",
          abandonado: "abandoned",
        };

        const normalizedStatus = account.status?.toLowerCase().trim();
        const englishStatus = statusMap[normalizedStatus] || normalizedStatus || "active";

        return {
          ...account,
          status: englishStatus,
        };
      }),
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
              <!-- Columna 1: Service Badge -->
              <span class="service-badge" :class="account.service">
                {{ account.service.toUpperCase() }}
              </span>
              <!-- Columna 2: Account ID -->
              <span class="mono">{{ account.account_id || '-' }}</span>
              <!-- Columna 3: Status Badge -->
              <span class="status-badge" :class="account.status">
                {{ account.status }}
              </span>
              <!-- Columna 4: BOTONES INLINE -->
              <div class="account-actions">
                <button
                  v-if="account.service === 'teams' && account.status === 'active'"
                  class="action-btn btn-block"
                  @click="changeStatus(account.id, 'blocked')"
                  title="Bloquear usuario en Teams"
                >
                  🔒 Block
                </button>
                <button
                  v-if="account.service === 'teams' && account.status === 'active'"
                  class="action-btn btn-suspend"
                  @click="changeStatus(account.id, 'suspended')"
                  title="Suspender usuario en Teams"
                >
                  ⏸️ Suspend
                </button>
                <button
                  v-if="account.service === 'teams' && (account.status === 'blocked' || account.status === 'suspended')"
                  class="action-btn btn-unblock"
                  @click="changeStatus(account.id, 'active')"
                  title="Desbloquear usuario en Teams"
                >
                  🔓 Unblock
                </button>
                <button
                  v-if="account.service === 'moodle' && account.status === 'active'"
                  class="action-btn btn-deactivate"
                  @click="changeStatus(account.id, 'inactive')"
                  title="Desactivar usuario en Moodle"
                >
                  ❌ Deactivate
                </button>
                <button
                  v-if="account.service === 'moodle' && account.status === 'inactive'"
                  class="action-btn btn-activate"
                  @click="changeStatus(account.id, 'active')"
                  title="Activar usuario en Moodle"
                >
                  ✅ Activate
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

/* Account row styling */
.account-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 12px 0;
  padding: 12px 14px;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-radius: 8px;
  border: 1px solid #e2e8f0;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
  transition: all 0.2s ease;
}

.account-row:hover {
  background: linear-gradient(135deg, #f1f5f9 0%, #e2e8f0 100%);
  border-color: #cbd5e1;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08);
}

.account-actions {
  margin-left: auto;
  display: flex;
  gap: 8px;
  align-items: center;
}

/* ACCOUNT ACTION BUTTONS */
.action-btn {
  padding: 8px 14px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 13px;
  font-weight: 600;
  white-space: nowrap;
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.action-btn:hover {
  opacity: 0.9;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.action-btn:active {
  transform: translateY(0);
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

/* Teams: Block */
.btn-block {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  color: #fff;
  border-left: 3px solid #7f1d1d;
}

.btn-block:hover {
  background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%);
}

/* Teams: Suspend */
.btn-suspend {
  background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
  color: #1f2937;
  border-left: 3px solid #92400e;
  font-weight: 700;
}

.btn-suspend:hover {
  background: linear-gradient(135deg, #d97706 0%, #b45309 100%);
}

/* Teams: Unblock */
.btn-unblock {
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
  color: #fff;
  border-left: 3px solid #064e3b;
}

.btn-unblock:hover {
  background: linear-gradient(135deg, #059669 0%, #047857 100%);
}

/* Moodle: Deactivate */
.btn-deactivate {
  background: linear-gradient(135deg, #f97316 0%, #ea580c 100%);
  color: #fff;
  border-left: 3px solid #7c2d12;
  font-weight: 700;
}

.btn-deactivate:hover {
  background: linear-gradient(135deg, #ea580c 0%, #c2410c 100%);
}

/* Moodle: Activate */
.btn-activate {
  background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%);
  color: #fff;
  border-left: 3px solid #15803d;
}

.btn-activate:hover {
  background: linear-gradient(135deg, #16a34a 0%, #15803d 100%);
}
</style>
