/**
 * Persons tab.
 */
(function (window) {
  'use strict';

  const { ref, onMounted, watch } = Vue;
  const {
    PAGE_SIZE,
    PERSON_TYPES,
    STATUSES,
    SOURCES,
  } = window.DashboardConstants;
  const { getPersons } = window.DashboardApi;
  const {
    debounce,
    formatDate,
    formatPersonType,
    formatService,
    formatSource,
    formatStatus,
    getSourceColor,
  } = window.DashboardUtils;

  const emptyOption = { label: 'Todos', value: '' };

  window.PersonasSection = {
    name: 'PersonasSection',
    template: `
      <section>
        <div class="section-header">
          <h2><i class="pi pi-users"></i> Personas</h2>
          <span class="muted">{{ total }} registros</span>
        </div>

        <div class="filter-bar">
          <span class="p-input-icon-left filter-search">
            <i class="pi pi-search"></i>
            <InputText
              v-model="search"
              placeholder="Buscar DNI o nombre"
              @keyup.enter="applyFilters"
            />
          </span>

          <Dropdown
            v-model="typeFilter"
            :options="typeOptions"
            optionLabel="label"
            optionValue="value"
            placeholder="Tipo"
          />
          <Dropdown
            v-model="statusFilter"
            :options="statusOptions"
            optionLabel="label"
            optionValue="value"
            placeholder="Estado"
          />
          <Dropdown
            v-model="sourceFilter"
            :options="sourceOptions"
            optionLabel="label"
            optionValue="value"
            placeholder="Fuente"
          />

          <Button icon="pi pi-search" label="Buscar" @click="applyFilters" />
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
          :totalRecords="total"
          dataKey="id"
          stripedRows
          responsiveLayout="scroll"
          paginatorTemplate="FirstPageLink PrevPageLink CurrentPageReport NextPageLink LastPageLink"
          currentPageReportTemplate="{first} - {last} de {totalRecords}"
          @page="onPage"
        >
          <template #empty>
            <div class="empty-state">
              <i class="pi pi-inbox"></i>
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
                :icon="formatPersonType(data.person_type).icon"
                :severity="formatPersonType(data.person_type).severity"
                :value="formatPersonType(data.person_type).label"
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
                {{ formatSource(data.source).label }}
              </span>
            </template>
          </Column>
          <Column header="Cuentas" style="min-width: 14rem">
            <template #body="{ data }">
              <div v-if="data.accounts && data.accounts.length" class="account-summary">
                <Tag
                  v-for="account in data.accounts"
                  :key="account.service"
                  :severity="formatService(account.service).severity"
                  :title="formatService(account.service).label + ': ' + formatStatus(account.status).label"
                  :value="formatService(account.service).label"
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
                    :icon="formatPersonType(data.person_type).icon"
                    :severity="formatPersonType(data.person_type).severity"
                    :value="formatPersonType(data.person_type).label"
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
                <div><span>Fuente</span>{{ formatSource(data.source).label }}</div>
              </div>

              <div class="accounts-title">Cuentas</div>
              <div v-if="data.accounts && data.accounts.length" class="accounts-grid">
                <div v-for="account in data.accounts" :key="account.service" class="account-row">
                  <Tag
                    :severity="formatService(account.service).severity"
                    :value="formatService(account.service).label"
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
    `,
    setup() {
      const persons = ref([]);
      const total = ref(0);
      const page = ref(1);
      const first = ref(0);
      const loading = ref(false);
      const expandedRows = ref({});
      const search = ref('');
      const typeFilter = ref('');
      const statusFilter = ref('');
      const sourceFilter = ref('');
      const error = ref('');
      let skipFilterWatch = false;

      const activeStatuses = STATUSES.filter((status) => ['active', 'suspended', 'deleted'].includes(status.value));
      const typeOptions = [emptyOption, ...PERSON_TYPES];
      const statusOptions = [emptyOption, ...activeStatuses];
      const sourceOptions = [emptyOption, ...SOURCES];
      const pageSize = PAGE_SIZE;

      async function load() {
        loading.value = true;
        error.value = '';

        try {
          const data = await getPersons(
            page.value,
            search.value.trim(),
            typeFilter.value,
            statusFilter.value,
            sourceFilter.value,
          );

          persons.value = data.results || [];
          total.value = data.count || 0;
          expandedRows.value = {};
        } catch (err) {
          error.value = err.message;
          persons.value = [];
          total.value = 0;
          console.error('Persons error:', err);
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

      const applySearchFilter = debounce(applyFilters, 350);

      function clearFilters() {
        skipFilterWatch = true;
        search.value = '';
        typeFilter.value = '';
        statusFilter.value = '';
        sourceFilter.value = '';
        skipFilterWatch = false;
        applyFilters();
      }

      function onPage(event) {
        first.value = event.first;
        page.value = event.page + 1;
        load();
      }

      watch([typeFilter, statusFilter, sourceFilter], () => {
        if (!skipFilterWatch) applyFilters();
      });
      watch(search, () => {
        if (!skipFilterWatch) applySearchFilter();
      });
      onMounted(load);

      return {
        persons,
        total,
        first,
        loading,
        expandedRows,
        search,
        typeFilter,
        statusFilter,
        sourceFilter,
        typeOptions,
        statusOptions,
        sourceOptions,
        pageSize,
        error,
        applyFilters,
        clearFilters,
        onPage,
        formatDate,
        formatPersonType,
        formatService,
        formatSource,
        formatStatus,
        getSourceColor,
      };
    },
  };
})(window);
