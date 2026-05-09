/**
 * Alerts tab.
 */
(function (window) {
  'use strict';

  const { ref, onMounted, onUnmounted } = Vue;
  const { getAlerts } = window.DashboardApi;
  const { formatDate, formatStatus } = window.DashboardUtils;

  window.AlertasSection = {
    name: 'AlertasSection',
    emits: ['count'],
    template: `
      <section>
        <div class="section-header">
          <h2><i class="pi pi-bell"></i> Alertas</h2>
          <div class="header-actions">
            <span class="muted">Refresh 30s</span>
            <Button icon="pi pi-refresh" label="Actualizar" severity="secondary" outlined :loading="loading" @click="load" />
          </div>
        </div>

        <div v-if="loading && !alerts.length" class="loading-overlay">
          <i class="pi pi-spin pi-spinner"></i>
        </div>

        <div v-else-if="!alerts.length" class="empty-state large">
          <i class="pi pi-check-circle"></i>
          <span>Sin alertas activas</span>
        </div>

        <div v-else class="alerts-list">
          <article v-for="alert in alerts" :key="alert.timestamp + alert.message" :class="'alert-item alert-' + alert.severity">
            <i :class="formatStatus(alert.severity).icon" class="alert-icon"></i>
            <div class="alert-content">
              <div class="alert-message">{{ alert.message }}</div>
              <div class="muted">{{ formatDate(alert.timestamp) }}</div>
            </div>
            <Tag
              :severity="formatStatus(alert.severity).severity"
              :value="formatStatus(alert.severity).label"
            />
          </article>
        </div>
      </section>
    `,
    setup(_, { emit }) {
      const alerts = ref([]);
      const loading = ref(false);
      let timer = null;

      function emitCount() {
        const count = alerts.value.filter((alert) => ['critical', 'warning'].includes(alert.severity)).length;
        emit('count', count);
      }

      async function load() {
        loading.value = true;

        try {
          const data = await getAlerts();
          alerts.value = data.alerts || [];
          emitCount();
        } catch (err) {
          alerts.value = [];
          emitCount();
          console.error('Alerts error:', err);
        } finally {
          loading.value = false;
        }
      }

      onMounted(() => {
        load();
        timer = setInterval(load, 30_000);
      });
      onUnmounted(() => clearInterval(timer));

      return {
        alerts,
        loading,
        load,
        formatDate,
        formatStatus,
      };
    },
  };
})(window);
