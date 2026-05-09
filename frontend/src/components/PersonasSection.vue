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

    persons.value = data.results || [];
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
            <div v-for="account in data.accounts" :key="account.service" class="account-row">
              <Tag
                :severity="getServiceMeta(account.service).severity"
                :value="getServiceMeta(account.service).label"
              />
              <span class="mono">{{ account.account_id || '-' }}</span>
              <Tag
                :icon="formatStatus(account.status).icon"
                :severity="formatStatus(account.status).severity"
                :value="formatStatus(account.status).label"
              />
            </div>
          </div>
          <div v-else class="muted">Sin cuentas registradas</div>
        </div>
      </template>
    </DataTable>
  </section>
</template>
