/**
 * LUCY 2.0 dashboard root.
 */
(function (window) {
  'use strict';

  const { createApp, ref } = Vue;

  const App = {
    name: 'DashboardApp',
    components: {
      PersonasSection: window.PersonasSection,
      MetricasSection: window.MetricasSection,
      HealthSection: window.HealthSection,
      AuditoriaSection: window.AuditoriaSection,
      AlertasSection: window.AlertasSection,
    },
    template: `
      <div>
        <header id="topbar">
          <i class="pi pi-id-card"></i>
          <div>
            <h1>LUCY 2.0</h1>
            <div class="subtitle">Panel de administración de identidades</div>
          </div>
        </header>

        <nav class="tab-nav" aria-label="Secciones del dashboard">
          <button
            v-for="tab in tabs"
            :key="tab.key"
            type="button"
            :class="{ active: activeTab === tab.key }"
            @click="activeTab = tab.key"
          >
            <i :class="tab.icon"></i>
            <span>{{ tab.label }}</span>
            <span v-if="tab.key === 'alerts' && alertCount > 0" class="alert-count">{{ alertCount }}</span>
          </button>
        </nav>

        <main class="main-content">
          <PersonasSection v-if="activeTab === 'personas'" />
          <MetricasSection v-if="activeTab === 'metricas'" />
          <HealthSection v-if="activeTab === 'health'" />
          <AuditoriaSection v-if="activeTab === 'auditoria'" />
          <AlertasSection v-if="activeTab === 'alerts'" @count="alertCount = $event" />
        </main>
      </div>
    `,
    setup() {
      const activeTab = ref('personas');
      const alertCount = ref(0);
      const tabs = [
        { key: 'personas', label: 'Personas', icon: 'pi pi-users' },
        { key: 'metricas', label: 'Métricas', icon: 'pi pi-chart-bar' },
        { key: 'health', label: 'Health', icon: 'pi pi-heart' },
        { key: 'auditoria', label: 'Auditoría', icon: 'pi pi-list' },
        { key: 'alerts', label: 'Alertas', icon: 'pi pi-bell' },
      ];

      return {
        activeTab,
        alertCount,
        tabs,
      };
    },
  };

  function primeComponent(name, fallbackName) {
    const component = window.primevue && (window.primevue[name] || window.primevue[fallbackName]);
    return component && (component.default || component);
  }

  const app = createApp(App);

  if (window.primevue?.config?.default) {
    app.use(window.primevue.config.default);
  }

  function registerPrimeComponent(alias, name, fallbackName) {
    const component = primeComponent(name, fallbackName);
    if (component) {
      app.component(alias, component);
    } else {
      console.warn(`PrimeVue component not available: ${alias}`);
    }
  }

  registerPrimeComponent('DataTable', 'datatable');
  registerPrimeComponent('Column', 'column');
  registerPrimeComponent('Tag', 'tag');
  registerPrimeComponent('Button', 'button');
  registerPrimeComponent('InputText', 'inputtext');
  registerPrimeComponent('Message', 'message');
  registerPrimeComponent('Select', 'select', 'dropdown');
  registerPrimeComponent('Dropdown', 'dropdown');
  registerPrimeComponent('Paginator', 'paginator');
  registerPrimeComponent('Card', 'card');
  registerPrimeComponent('Panel', 'panel');

  app.mount('#app');
})(window);
