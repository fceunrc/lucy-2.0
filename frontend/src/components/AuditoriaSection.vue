<script setup>
import { onMounted, ref } from 'vue';
import { getAudit } from '../api/dashboard';
import { PAGE_SIZE, formatDate, formatStatus } from '../utils/formatters';

const logs = ref([]);
const total = ref(0);
const first = ref(0);
const currentPage = ref(1);
const loading = ref(false);

const search = ref('');
const dateFrom = ref('');
const dateTo = ref('');

const pageSize = PAGE_SIZE;

async function loadAudit() {
  loading.value = true;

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
  loadAudit();
}

function clearFilters() {
  search.value = '';
  dateFrom.value = '';
  dateTo.value = '';
  onFilter();
}

function onPage(event) {
  first.value = event.first;
  currentPage.value = event.page + 1;
  loadAudit();
}

onMounted(loadAudit);
</script>

<template>
  <section>
    <div class="section-header">
      <h2><i class="pi pi-list" /> Auditoria</h2>
      <span class="muted">{{ total }} registros</span>
    </div>

    <div class="filter-bar">
      <span class="p-input-icon-left filter-search short">
        <i class="pi pi-search" />
        <InputText v-model="search" placeholder="Buscar DNI" @keyup.enter="onFilter" />
      </span>

      <input v-model="dateFrom" type="date" class="date-input" title="Desde" />
      <input v-model="dateTo" type="date" class="date-input" title="Hasta" />

      <Button icon="pi pi-search" label="Filtrar" @click="onFilter" />
      <Button icon="pi pi-times" label="Limpiar" severity="secondary" outlined @click="clearFilters" />
    </div>

    <DataTable
      :value="logs"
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
          <span>Sin registros</span>
        </div>
      </template>

      <Column field="timestamp" header="Hora" style="min-width: 12rem">
        <template #body="{ data }">
          <span class="nowrap muted">{{ formatDate(data.timestamp) }}</span>
        </template>
      </Column>

      <Column header="DNI" style="min-width: 7rem">
        <template #body="{ data }">
          {{ data.person?.dni || '-' }}
        </template>
      </Column>

      <Column field="action" header="Accion" style="min-width: 16rem">
        <template #body="{ data }">
          <span class="mono">{{ data.action }}</span>
        </template>
      </Column>

      <Column field="status" header="Resultado" style="min-width: 10rem">
        <template #body="{ data }">
          <Tag
            :icon="formatStatus(data.status).icon"
            :severity="formatStatus(data.status).severity"
            :value="formatStatus(data.status).label"
          />
        </template>
      </Column>

      <Column field="error_message" header="Error" style="min-width: 16rem">
        <template #body="{ data }">
          <span class="error-cell">{{ data.error_message || '' }}</span>
        </template>
      </Column>
    </DataTable>
  </section>
</template>
