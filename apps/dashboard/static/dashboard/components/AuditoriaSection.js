/**
 * Audit tab.
 */
(function (window) {
  'use strict';

  const { ref, onMounted } = Vue;
  const { PAGE_SIZE } = window.DashboardConstants;
  const { getAudit } = window.DashboardApi;
  const { formatDate, formatStatus } = window.DashboardUtils;

  window.AuditoriaSection = {
    name: 'AuditoriaSection',
    template: `
      <section>
        <div class="section-header">
          <h2><i class="pi pi-list"></i> Auditoría</h2>
          <span class="muted">{{ total }} registros</span>
        </div>

        <div class="filter-bar">
          <span class="p-input-icon-left filter-search short">
            <i class="pi pi-search"></i>
            <InputText v-model="search" placeholder="Buscar DNI" @keyup.enter="applyFilters" />
          </span>
          <input v-model="dateFrom" type="date" class="date-input" title="Desde" />
          <input v-model="dateTo" type="date" class="date-input" title="Hasta" />
          <Button icon="pi pi-search" label="Filtrar" @click="applyFilters" />
          <Button icon="pi pi-times" label="Limpiar" severity="secondary" outlined @click="clearFilters" />
        </div>

        <div v-if="loading" class="loading-overlay">
          <i class="pi pi-spin pi-spinner"></i>
        </div>

        <table v-else class="simple-table">
          <thead>
            <tr>
              <th>Hora</th>
              <th>DNI</th>
              <th>Acción</th>
              <th>Resultado</th>
              <th>Error</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="log in logs" :key="log.id">
              <td class="nowrap muted">{{ formatDate(log.timestamp) }}</td>
              <td>{{ log.person?.dni || '-' }}</td>
              <td class="mono">{{ log.action }}</td>
              <td>
                <Tag
                  :icon="formatStatus(log.status).icon"
                  :severity="formatStatus(log.status).severity"
                  :value="formatStatus(log.status).label"
                />
              </td>
              <td class="error-cell">{{ log.error_message || '' }}</td>
            </tr>
            <tr v-if="!logs.length">
              <td colspan="5" class="empty-state">
                <i class="pi pi-inbox"></i>
                <span>Sin registros</span>
              </td>
            </tr>
          </tbody>
        </table>

        <Paginator
          :rows="pageSize"
          :first="first"
          :totalRecords="total"
          template="FirstPageLink PrevPageLink CurrentPageReport NextPageLink LastPageLink"
          currentPageReportTemplate="{first} - {last} de {totalRecords}"
          @page="onPage"
        />
      </section>
    `,
    setup() {
      const logs = ref([]);
      const total = ref(0);
      const page = ref(1);
      const first = ref(0);
      const loading = ref(false);
      const search = ref('');
      const dateFrom = ref('');
      const dateTo = ref('');
      const pageSize = PAGE_SIZE;

      async function load() {
        loading.value = true;

        try {
          const data = await getAudit(page.value, search.value.trim(), dateFrom.value, dateTo.value);
          logs.value = data.results || [];
          total.value = data.count || 0;
        } catch (err) {
          logs.value = [];
          total.value = 0;
          console.error('Audit error:', err);
        } finally {
          loading.value = false;
        }
      }

      function resetPage() {
        page.value = 1;
        first.value = 0;
      }

      function applyFilters() {
        resetPage();
        load();
      }

      function clearFilters() {
        search.value = '';
        dateFrom.value = '';
        dateTo.value = '';
        applyFilters();
      }

      function onPage(event) {
        first.value = event.first;
        page.value = event.page + 1;
        load();
      }

      onMounted(load);

      return {
        logs,
        total,
        first,
        loading,
        search,
        dateFrom,
        dateTo,
        pageSize,
        load,
        applyFilters,
        clearFilters,
        onPage,
        formatDate,
        formatStatus,
      };
    },
  };
})(window);
