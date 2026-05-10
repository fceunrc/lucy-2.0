/**
 * Metrics tab.
 */
(function (window) {
  'use strict';

  const { ref, computed, onMounted, onUnmounted } = Vue;
  const { getMetrics } = window.DashboardApi;
  const { formatNumber } = window.DashboardUtils;

  window.MetricasSection = {
    name: 'MetricasSection',
    template: `
      <section>
        <div class="section-header">
          <h2><i class="pi pi-chart-bar"></i> Métricas</h2>
          <div class="header-actions">
            <span class="muted">Refresh 60s</span>
            <Button icon="pi pi-refresh" label="Actualizar" severity="secondary" outlined :loading="loading" @click="load" />
          </div>
        </div>

        <div class="metric-grid">
          <Card v-for="card in cards" :key="card.key" class="metric-card">
            <template #content>
              <div class="metric-icon" :style="{ color: card.color }">
                <i :class="card.icon"></i>
              </div>
              <div>
                <div class="metric-value" :style="{ color: card.color }">{{ formatNumber(card.value) }}</div>
                <div class="metric-label">{{ card.label }}</div>
              </div>
            </template>
          </Card>
        </div>
      </section>
    `,
    setup() {
      const metrics = ref({});
      const loading = ref(false);
      let timer = null;

      const activeAccounts = computed(() => {
        const accounts = metrics.value.accounts || {};
        return Object.values(accounts).reduce((sum, value) => sum + Number(value || 0), 0);
      });

      const errors24h = computed(() => {
        const errors = metrics.value.errors_24h || {};
        return Object.values(errors).reduce((sum, value) => sum + Number(value || 0), 0);
      });

      const cards = computed(() => [
        { key: 'total', label: 'Personas', value: metrics.value.total_personas, color: '#1565c0', icon: 'pi pi-users' },
        { key: 'student', label: 'Estudiantes', value: metrics.value.by_type?.student, color: '#2563eb', icon: 'pi pi-graduation-cap' },
        { key: 'postgraduate', label: 'Posgrado', value: metrics.value.by_type?.postgraduate, color: '#d97706', icon: 'pi pi-book' },
        { key: 'civilian', label: 'Civiles', value: metrics.value.by_type?.civilian, color: '#4b5563', icon: 'pi pi-user' },
        { key: 'accounts', label: 'Cuentas activas', value: activeAccounts.value, color: '#059669', icon: 'pi pi-id-card' },
        { key: 'errors', label: 'Errores 24h', value: errors24h.value, color: '#dc2626', icon: 'pi pi-exclamation-triangle' },
      ]);

      async function load() {
        loading.value = true;

        try {
          metrics.value = await getMetrics();
        } catch (err) {
          console.error('Metrics error:', err);
        } finally {
          loading.value = false;
        }
      }

      onMounted(() => {
        load();
        timer = setInterval(load, 60_000);
      });
      onUnmounted(() => clearInterval(timer));

      return {
        cards,
        loading,
        load,
        formatNumber,
      };
    },
  };
})(window);
