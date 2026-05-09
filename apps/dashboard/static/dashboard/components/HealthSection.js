/**
 * Health tab.
 */
(function (window) {
  'use strict';

  const { ref, onMounted } = Vue;
  const { getHealth } = window.DashboardApi;
  const { formatStatus } = window.DashboardUtils;

  window.HealthSection = {
    name: 'HealthSection',
    template: `
      <section>
        <div class="section-header">
          <h2><i class="pi pi-heart"></i> Health</h2>
          <Button icon="pi pi-refresh" label="Actualizar" severity="secondary" outlined :loading="loading" @click="load" />
        </div>

        <div v-if="loading && !services.length" class="loading-overlay">
          <i class="pi pi-spin pi-spinner"></i>
        </div>

        <table v-else class="simple-table health-table">
          <thead>
            <tr>
              <th>Servicio</th>
              <th>Estado</th>
              <th>Detalles</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="service in services" :key="service.name" :class="'health-row health-' + service.status">
              <td class="strong">
                <i :class="serviceIcon(service.name)"></i>
                {{ service.name }}
              </td>
              <td>
                <Tag
                  :icon="formatStatus(service.status).icon"
                  :severity="formatStatus(service.status).severity"
                  :value="formatStatus(service.status).label"
                />
              </td>
              <td>{{ service.details || '-' }}</td>
            </tr>
            <tr v-if="!services.length">
              <td colspan="3" class="empty-state">Sin datos de health</td>
            </tr>
          </tbody>
        </table>
      </section>
    `,
    setup() {
      const services = ref([]);
      const loading = ref(false);

      async function load() {
        loading.value = true;

        try {
          const data = await getHealth();
          services.value = data.services || [];
        } catch (err) {
          services.value = [];
          console.error('Health error:', err);
        } finally {
          loading.value = false;
        }
      }

      function serviceIcon(name) {
        return {
          PostgreSQL: 'pi pi-database',
          Redis: 'pi pi-server',
          'Teams API': 'pi pi-microsoft',
          'Moodle API': 'pi pi-book',
          'SIAL API': 'pi pi-building',
        }[name] || 'pi pi-circle';
      }

      onMounted(load);

      return {
        services,
        loading,
        load,
        serviceIcon,
        formatStatus,
      };
    },
  };
})(window);
