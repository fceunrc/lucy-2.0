/**
 * LUCY 2.0 — Dashboard SPA
 * Vue 3 (CDN), no build step required.
 */

const { createApp, ref, computed, onMounted, onUnmounted, watch } = Vue;

// ─── constants ────────────────────────────────────────────────────────────────
const PAGE_SIZE = 20;
const API = {
  persons: '/dashboard/api/persons',
  metrics: '/dashboard/api/metrics',
  health:  '/dashboard/api/health',
  audit:   '/dashboard/api/audit',
  alerts:  '/dashboard/api/alerts',
};

// ─── helpers ──────────────────────────────────────────────────────────────────
async function apiFetch(url) {
  const res = await fetch(url, { headers: { Accept: 'application/json' } });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

function qs(obj) {
  const p = new URLSearchParams();
  for (const [k, v] of Object.entries(obj)) {
    if (v !== '' && v !== null && v !== undefined) p.append(k, v);
  }
  return p.toString();
}

function fmtDate(iso) {
  if (!iso) return '—';
  return new Date(iso).toLocaleString('es-AR', { dateStyle: 'short', timeStyle: 'short' });
}

// ─── PersonasSection ──────────────────────────────────────────────────────────
const PersonasSection = {
  template: `
    <div>
      <div class="section-header">
        <h2><i class="pi pi-users" style="margin-right:.4rem"></i>Personas</h2>
        <span style="font-size:.8rem;color:#9ca3af">Total: {{ total }}</span>
      </div>

      <!-- Filters -->
      <div class="filter-bar">
        <input v-model="search" placeholder="Buscar DNI o nombre…" @keyup.enter="doSearch"
               style="min-width:200px" />
        <select v-model="typeFilter">
          <option value="">Tipo: Todos</option>
          <option value="student">Estudiante</option>
          <option value="postgraduate">Posgrado</option>
          <option value="civilian">Civil</option>
        </select>
        <select v-model="statusFilter">
          <option value="">Estado: Todos</option>
          <option value="active">Activo</option>
          <option value="suspended">Suspendido</option>
          <option value="deleted">Eliminado</option>
        </select>
        <select v-model="sourceFilter">
          <option value="">Fuente: Todas</option>
          <option value="sial">SIAL</option>
          <option value="form">Formulario</option>
          <option value="api">API</option>
          <option value="cli">CLI</option>
          <option value="import">Import</option>
          <option value="manual">Manual</option>
        </select>
        <button class="btn-primary" @click="doSearch"><i class="pi pi-search"></i> Buscar</button>
        <button class="btn-secondary" @click="clearFilters"><i class="pi pi-times"></i> Limpiar</button>
      </div>

      <!-- Loading -->
      <div v-if="loading" class="loading-overlay"><div class="spinner"></div></div>

      <!-- Table -->
      <table v-else class="persons-table">
        <thead>
          <tr>
            <th>DNI</th><th>Nombre</th><th>Email</th>
            <th>Tipo</th><th>Estado</th><th>Fuente</th><th>Cuentas</th>
          </tr>
        </thead>
        <tbody>
          <template v-for="p in persons" :key="p.id">
            <tr class="clickable"
                :class="{ selected: selected && selected.id === p.id }"
                @click="toggleDetail(p)">
              <td>{{ p.dni }}</td>
              <td>{{ p.nombre }}</td>
              <td style="max-width:180px;overflow:hidden;text-overflow:ellipsis">{{ p.email_personal }}</td>
              <td><span :class="typeChip(p.person_type)" class="chip">{{ p.person_type }}</span></td>
              <td><span :class="statusChip(p.status)" class="chip">{{ p.status }}</span></td>
              <td>{{ p.source }}</td>
              <td>
                <span v-for="a in p.accounts" :key="a.service">
                  <span :class="'chip chip-' + a.service" style="margin-right:2px">{{ a.service }}</span>
                </span>
                <span v-if="!p.accounts?.length" style="color:#9ca3af">—</span>
              </td>
            </tr>
            <!-- Inline detail row -->
            <tr v-if="selected && selected.id === p.id">
              <td colspan="7" style="padding:0;background:#eff6ff">
                <div class="detail-panel" style="margin:.5rem 1rem">
                  <div style="display:flex;justify-content:space-between;align-items:center">
                    <h3>{{ selected.nombre }}</h3>
                    <button class="btn-secondary" style="padding:.2rem .6rem;font-size:.8rem" @click="selected=null">✕ Cerrar</button>
                  </div>
                  <div class="detail-grid">
                    <div class="detail-row"><span>DNI</span>{{ selected.dni }}</div>
                    <div class="detail-row"><span>Email</span>{{ selected.email_personal }}</div>
                    <div class="detail-row"><span>Tipo</span>{{ selected.person_type }}</div>
                    <div class="detail-row"><span>Estado</span>{{ selected.status }}</div>
                    <div class="detail-row"><span>Fuente</span>{{ selected.source }}</div>
                    <div class="detail-row"><span>Creado</span>{{ fmtDate(selected.created_at) }}</div>
                  </div>
                  <div style="font-size:.85rem;font-weight:600;margin-bottom:.5rem;color:#374151">Cuentas externas</div>
                  <table style="width:100%;border-collapse:collapse;font-size:.85rem">
                    <thead><tr style="background:#f1f3f5">
                      <th style="padding:.4rem .75rem;text-align:left">Servicio</th>
                      <th style="padding:.4rem .75rem;text-align:left">Account ID</th>
                      <th style="padding:.4rem .75rem;text-align:left">Estado</th>
                    </tr></thead>
                    <tbody>
                      <tr v-for="a in selected.accounts" :key="a.service" style="border-top:1px solid #f1f3f5">
                        <td style="padding:.4rem .75rem"><span :class="'chip chip-'+a.service">{{ a.service }}</span></td>
                        <td style="padding:.4rem .75rem;font-family:monospace">{{ a.account_id }}</td>
                        <td style="padding:.4rem .75rem"><span :class="a.status === 'active' ? 'chip chip-active' : 'chip chip-suspended'" class="chip">{{ a.status }}</span></td>
                      </tr>
                      <tr v-if="!selected.accounts?.length">
                        <td colspan="3" style="padding:.75rem;text-align:center;color:#9ca3af">Sin cuentas registradas</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </td>
            </tr>
          </template>
          <tr v-if="!loading && persons.length === 0">
            <td colspan="7" class="empty-state"><i class="pi pi-inbox"></i><br>Sin resultados</td>
          </tr>
        </tbody>
      </table>

      <!-- Pagination -->
      <div class="pagination">
        <span>{{ total }} registros</span>
        <div style="display:flex;align-items:center;gap:.5rem">
          <button class="btn-outline" :disabled="page <= 1" @click="page--; load()"
                  style="padding:.3rem .6rem;border-radius:4px">‹</button>
          <span>Pág. {{ page }} / {{ totalPages }}</span>
          <button class="btn-outline" :disabled="page >= totalPages" @click="page++; load()"
                  style="padding:.3rem .6rem;border-radius:4px">›</button>
        </div>
      </div>
    </div>
  `,
  setup() {
    const persons = ref([]);
    const total   = ref(0);
    const loading = ref(false);
    const page    = ref(1);
    const search  = ref('');
    const typeFilter   = ref('');
    const statusFilter = ref('');
    const sourceFilter = ref('');
    const selected = ref(null);

    const totalPages = computed(() => Math.max(1, Math.ceil(total.value / PAGE_SIZE)));

    async function load() {
      loading.value = true;
      try {
        const data = await apiFetch(`${API.persons}?${qs({ page: page.value, search: search.value, type: typeFilter.value, status: statusFilter.value, source: sourceFilter.value })}`);
        persons.value = data.results;
        total.value   = data.count;
      } catch (e) {
        console.error('Persons error:', e);
      } finally {
        loading.value = false;
      }
    }

    function doSearch() { page.value = 1; load(); }
    function clearFilters() {
      search.value = typeFilter.value = statusFilter.value = sourceFilter.value = '';
      page.value = 1;
      load();
    }
    function toggleDetail(p) { selected.value = selected.value?.id === p.id ? null : p; }

    const typeChip   = t => ({ student: 'chip-student', postgraduate: 'chip-postgraduate', civilian: 'chip-civilian' }[t] || '');
    const statusChip = s => ({ active: 'chip-active', suspended: 'chip-suspended', deleted: 'chip-deleted' }[s] || '');

    onMounted(load);
    watch([typeFilter, statusFilter, sourceFilter], () => { page.value = 1; load(); });

    return { persons, total, loading, page, search, typeFilter, statusFilter, sourceFilter, selected, totalPages, load, doSearch, clearFilters, toggleDetail, typeChip, statusChip, fmtDate };
  }
};

// ─── MetricasSection ──────────────────────────────────────────────────────────
const MetricasSection = {
  template: `
    <div>
      <div class="section-header">
        <h2><i class="pi pi-chart-bar" style="margin-right:.4rem"></i>Métricas</h2>
        <button class="btn-secondary" @click="load" style="padding:.3rem .75rem;font-size:.8rem">
          <i class="pi pi-refresh"></i> Actualizar
        </button>
      </div>

      <div v-if="loading" class="loading-overlay"><div class="spinner"></div></div>
      <div v-else>
        <!-- Total + por tipo -->
        <div style="font-size:.8rem;text-transform:uppercase;letter-spacing:.06em;color:#6c757d;margin-bottom:.5rem;font-weight:600">Personas</div>
        <div class="stat-grid">
          <div class="stat-card" style="--card-color:#1565C0">
            <div class="num">{{ fmt(m.total_personas) }}</div>
            <div class="lbl">Total</div>
          </div>
          <div class="stat-card" style="--card-color:#1e40af">
            <div class="num">{{ fmt(m.by_type?.student) }}</div>
            <div class="lbl">Estudiantes</div>
          </div>
          <div class="stat-card" style="--card-color:#92400e">
            <div class="num">{{ fmt(m.by_type?.postgraduate) }}</div>
            <div class="lbl">Posgrado</div>
          </div>
          <div class="stat-card" style="--card-color:#374151">
            <div class="num">{{ fmt(m.by_type?.civilian) }}</div>
            <div class="lbl">Civiles</div>
          </div>
        </div>

        <!-- Cuentas por servicio -->
        <div style="font-size:.8rem;text-transform:uppercase;letter-spacing:.06em;color:#6c757d;margin:1rem 0 .5rem;font-weight:600">Cuentas activas</div>
        <div class="stat-grid">
          <div class="stat-card" style="--card-color:#5b21b6">
            <div class="num">{{ fmt(m.accounts?.teams) }}</div>
            <div class="lbl">Teams</div>
          </div>
          <div class="stat-card" style="--card-color:#9d174d">
            <div class="num">{{ fmt(m.accounts?.moodle) }}</div>
            <div class="lbl">Moodle</div>
          </div>
          <div class="stat-card" style="--card-color:#065f46">
            <div class="num">{{ fmt(m.accounts?.evelia) }}</div>
            <div class="lbl">Evelia</div>
          </div>
        </div>

        <!-- Errores 24h -->
        <div style="font-size:.8rem;text-transform:uppercase;letter-spacing:.06em;color:#6c757d;margin:1rem 0 .5rem;font-weight:600">Errores últimas 24h</div>
        <div class="stat-grid">
          <div class="stat-card" style="--card-color:#dc2626">
            <div class="num">{{ fmt(m.errors_24h?.teams) }}</div>
            <div class="lbl">Teams</div>
          </div>
          <div class="stat-card" style="--card-color:#f59e0b">
            <div class="num">{{ fmt(m.errors_24h?.moodle) }}</div>
            <div class="lbl">Moodle</div>
          </div>
          <div class="stat-card" style="--card-color:#6b7280">
            <div class="num">{{ fmt(m.errors_24h?.sial) }}</div>
            <div class="lbl">SIAL</div>
          </div>
        </div>
      </div>
    </div>
  `,
  setup() {
    const m       = ref({});
    const loading = ref(false);

    async function load() {
      loading.value = true;
      try { m.value = await apiFetch(API.metrics); }
      catch (e) { console.error('Metrics error:', e); }
      finally { loading.value = false; }
    }

    const fmt = v => v !== undefined && v !== null ? v.toLocaleString('es-AR') : '0';

    onMounted(load);
    return { m, loading, load, fmt };
  }
};

// ─── HealthSection ────────────────────────────────────────────────────────────
const HealthSection = {
  template: `
    <div>
      <div class="section-header">
        <h2><i class="pi pi-heart" style="margin-right:.4rem"></i>Estado de servicios</h2>
        <div style="display:flex;align-items:center;gap:.75rem">
          <div class="refresh-indicator">
            <div class="dot-pulse"></div> Auto-refresh 10s ({{ countdown }}s)
          </div>
          <button class="btn-secondary" @click="load" style="padding:.3rem .75rem;font-size:.8rem">
            <i class="pi pi-refresh"></i>
          </button>
        </div>
      </div>

      <div v-if="loading && !services.length" class="loading-overlay"><div class="spinner"></div></div>

      <table class="health-table" v-else>
        <thead><tr><th>Servicio</th><th>Estado</th><th>Detalles</th><th>Actualizado</th></tr></thead>
        <tbody>
          <tr v-for="svc in services" :key="svc.name">
            <td style="font-weight:600">
              <i :class="svcIcon(svc.name)" style="margin-right:.4rem;color:#6c757d"></i>{{ svc.name }}
            </td>
            <td><span :class="statusBadge(svc.status)">{{ svc.status }}</span></td>
            <td style="color:#495057">{{ svc.details }}</td>
            <td style="color:#9ca3af;font-size:.8rem">{{ lastUpdated }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  `,
  setup() {
    const services    = ref([]);
    const loading     = ref(false);
    const lastUpdated = ref('—');
    const countdown   = ref(10);
    let timer = null;
    let tick  = null;

    async function load() {
      loading.value = true;
      try {
        const data = await apiFetch(API.health);
        services.value    = data.services;
        lastUpdated.value = new Date().toLocaleTimeString('es-AR');
        countdown.value   = 10;
      } catch (e) {
        console.error('Health error:', e);
      } finally {
        loading.value = false;
      }
    }

    const statusBadge = s => ({ ok: 'badge-ok', error: 'badge-error', slow: 'badge-slow', unknown: 'badge-unknown' }[s] || 'badge-unknown');
    const svcIcon = n => ({ PostgreSQL: 'pi pi-database', Redis: 'pi pi-server', 'Teams API': 'pi pi-microsoft', 'Moodle API': 'pi pi-book', 'SIAL API': 'pi pi-building' }[n] || 'pi pi-circle');

    onMounted(() => {
      load();
      timer = setInterval(load, 10_000);
      tick  = setInterval(() => { if (countdown.value > 0) countdown.value--; }, 1000);
    });
    onUnmounted(() => { clearInterval(timer); clearInterval(tick); });

    return { services, loading, lastUpdated, countdown, load, statusBadge, svcIcon };
  }
};

// ─── AuditoriaSection ─────────────────────────────────────────────────────────
const AuditoriaSection = {
  template: `
    <div>
      <div class="section-header">
        <h2><i class="pi pi-list" style="margin-right:.4rem"></i>Auditoría</h2>
        <span style="font-size:.8rem;color:#9ca3af">{{ total }} registros</span>
      </div>

      <div class="filter-bar">
        <input v-model="search" placeholder="Buscar DNI…" @keyup.enter="doSearch" style="width:180px"/>
        <input type="date" v-model="dateFrom" title="Desde" />
        <input type="date" v-model="dateTo"   title="Hasta" />
        <button class="btn-primary" @click="doSearch"><i class="pi pi-search"></i> Filtrar</button>
        <button class="btn-secondary" @click="clearFilters"><i class="pi pi-times"></i> Limpiar</button>
      </div>

      <div v-if="loading" class="loading-overlay"><div class="spinner"></div></div>

      <table v-else class="persons-table">
        <thead><tr><th>Hora</th><th>DNI</th><th>Acción</th><th>Resultado</th><th>Error</th></tr></thead>
        <tbody>
          <tr v-for="log in logs" :key="log.id">
            <td style="white-space:nowrap;font-size:.8rem;color:#6c757d">{{ fmtDate(log.timestamp) }}</td>
            <td>{{ log.person?.dni || '—' }}</td>
            <td style="font-family:monospace;font-size:.8rem">{{ log.action }}</td>
            <td>
              <span :class="log.status === 'success' ? 'chip chip-active' : 'chip chip-deleted'" class="chip">
                {{ log.status }}
              </span>
            </td>
            <td style="color:#ef4444;font-size:.8rem;max-width:300px;overflow:hidden;text-overflow:ellipsis">
              {{ log.error_message || '' }}
            </td>
          </tr>
          <tr v-if="!loading && logs.length === 0">
            <td colspan="5" class="empty-state"><i class="pi pi-inbox"></i><br>Sin registros</td>
          </tr>
        </tbody>
      </table>

      <div class="pagination">
        <span>{{ total }} registros</span>
        <div style="display:flex;align-items:center;gap:.5rem">
          <button class="btn-outline" :disabled="page <= 1" @click="page--; load()" style="padding:.3rem .6rem;border-radius:4px">‹</button>
          <span>Pág. {{ page }} / {{ totalPages }}</span>
          <button class="btn-outline" :disabled="page >= totalPages" @click="page++; load()" style="padding:.3rem .6rem;border-radius:4px">›</button>
        </div>
      </div>
    </div>
  `,
  setup() {
    const logs     = ref([]);
    const total    = ref(0);
    const loading  = ref(false);
    const page     = ref(1);
    const search   = ref('');
    const dateFrom = ref('');
    const dateTo   = ref('');

    const totalPages = computed(() => Math.max(1, Math.ceil(total.value / PAGE_SIZE)));

    async function load() {
      loading.value = true;
      try {
        const data = await apiFetch(`${API.audit}?${qs({ page: page.value, search: search.value, date_from: dateFrom.value, date_to: dateTo.value })}`);
        logs.value  = data.results;
        total.value = data.count;
      } catch (e) {
        console.error('Audit error:', e);
      } finally {
        loading.value = false;
      }
    }

    function doSearch() { page.value = 1; load(); }
    function clearFilters() { search.value = dateFrom.value = dateTo.value = ''; page.value = 1; load(); }

    onMounted(load);
    return { logs, total, loading, page, search, dateFrom, dateTo, totalPages, load, doSearch, clearFilters, fmtDate };
  }
};

// ─── AlertasSection ───────────────────────────────────────────────────────────
const AlertasSection = {
  emits: ['count'],
  template: `
    <div>
      <div class="section-header">
        <h2><i class="pi pi-bell" style="margin-right:.4rem"></i>Alertas</h2>
        <div style="display:flex;align-items:center;gap:.75rem">
          <div class="refresh-indicator"><div class="dot-pulse"></div> Auto-refresh 30s</div>
          <button class="btn-secondary" @click="load" style="padding:.3rem .75rem;font-size:.8rem">
            <i class="pi pi-refresh"></i>
          </button>
        </div>
      </div>

      <div v-if="loading && !alerts.length" class="loading-overlay"><div class="spinner"></div></div>

      <div v-if="!loading && alerts.length === 0" class="empty-state">
        <i class="pi pi-check-circle" style="color:#22c55e"></i>
        <br>Sin alertas activas. Todos los servicios operando normalmente.
      </div>

      <div v-for="alert in alerts" :key="alert.timestamp + alert.message" :class="'alert-item ' + alert.severity">
        <i :class="severityIcon(alert.severity)" class="alert-icon"></i>
        <div>
          <div class="alert-msg">{{ alert.message }}</div>
          <div class="alert-ts">{{ fmtDate(alert.timestamp) }}</div>
        </div>
        <span style="margin-left:auto">
          <span :class="severityBadgeClass(alert.severity)" class="chip" style="font-size:.7rem">
            {{ alert.severity.toUpperCase() }}
          </span>
        </span>
      </div>
    </div>
  `,
  setup(_, { emit }) {
    const alerts  = ref([]);
    const loading = ref(false);
    let timer = null;

    async function load() {
      loading.value = true;
      try {
        const data = await apiFetch(API.alerts);
        alerts.value = data.alerts;
        emit('count', alerts.value.filter(a => a.severity === 'critical' || a.severity === 'warning').length);
      } catch (e) {
        console.error('Alerts error:', e);
      } finally {
        loading.value = false;
      }
    }

    const severityIcon = s => ({ critical: 'pi pi-times-circle', warning: 'pi pi-exclamation-triangle', info: 'pi pi-info-circle' }[s] || 'pi pi-info-circle');
    const severityBadgeClass = s => ({ critical: 'chip-deleted', warning: 'chip-suspended', info: 'chip-student' }[s] || '');

    onMounted(() => { load(); timer = setInterval(load, 30_000); });
    onUnmounted(() => clearInterval(timer));

    return { alerts, loading, load, severityIcon, severityBadgeClass, fmtDate };
  }
};

// ─── Root App ─────────────────────────────────────────────────────────────────
const App = {
  components: {
    PersonasSection,
    MetricasSection,
    HealthSection,
    AuditoriaSection,
    AlertasSection,
  },
  setup() {
    const activeTab  = ref('personas');
    const alertCount = ref(0);
    const tabs = [
      { key: 'personas',  label: 'Personas',  icon: 'pi pi-users'       },
      { key: 'metricas',  label: 'Métricas',  icon: 'pi pi-chart-bar'   },
      { key: 'health',    label: 'Health',    icon: 'pi pi-heart'       },
      { key: 'auditoria', label: 'Auditoría', icon: 'pi pi-list'        },
      { key: 'alerts',    label: 'Alertas',   icon: 'pi pi-bell'        },
    ];
    return { activeTab, alertCount, tabs };
  }
};

// ─── Mount ────────────────────────────────────────────────────────────────────
createApp(App).mount('#app');
