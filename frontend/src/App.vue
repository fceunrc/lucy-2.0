<script setup>
import { ref } from 'vue';
import PersonasSection from './components/PersonasSection.vue';
import MetricasSection from './components/MetricasSection.vue';
import HealthSection from './components/HealthSection.vue';
import AuditoriaSection from './components/AuditoriaSection.vue';
import AlertasSection from './components/AlertasSection.vue';

const activeTab = ref('personas');
const alertCount = ref(0);

const tabs = [
  { key: 'personas', label: 'Personas', icon: 'pi pi-users' },
  { key: 'metricas', label: 'Metricas', icon: 'pi pi-chart-bar' },
  { key: 'health', label: 'Health', icon: 'pi pi-heart' },
  { key: 'auditoria', label: 'Auditoria', icon: 'pi pi-list' },
  { key: 'alerts', label: 'Alertas', icon: 'pi pi-bell' },
];
</script>

<template>
  <div>
    <header id="topbar" class="app-header">
      <i class="pi pi-id-card" />
      <div>
        <h1 class="app-logo">LUCY 2.0</h1>
        <div class="subtitle app-subtitle">Panel de administracion de identidades</div>
      </div>
    </header>

    <nav class="tab-nav nav-tabs" aria-label="Secciones del dashboard">
      <button
        v-for="tab in tabs"
        :key="tab.key"
        type="button"
        :class="['nav-tab', { active: activeTab === tab.key }]"
        @click="activeTab = tab.key"
      >
        <i :class="tab.icon" />
        <span>{{ tab.label }}</span>
        <span v-if="tab.key === 'alerts' && alertCount > 0" class="alert-count">
          {{ alertCount }}
        </span>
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
</template>

<style>
* {
  box-sizing: border-box;
}

body {
  margin: 0;
  font-family: var(--font-family);
  background: #f8f9fa;
  color: #212529;
}

#app {
  min-height: 100vh;
}

#topbar {
  background: #1565c0;
  color: #fff;
  padding: 0.75rem 1.5rem;
  display: flex;
  align-items: center;
  gap: 1rem;
  position: sticky;
  top: 0;
  z-index: 100;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
}

.app-header {
  background: linear-gradient(135deg, #1e40af 0%, #1565c0 100%);
  box-shadow: 0 4px 12px rgba(21, 101, 192, 0.3);
}

#topbar > i {
  font-size: 1.4rem;
}

#topbar h1 {
  margin: 0;
  font-size: 1.2rem;
  font-weight: 600;
  letter-spacing: 0.03em;
}

.app-logo {
  font-weight: 700;
  font-size: 1.3rem;
  letter-spacing: 0.05em;
  color: #fff;
}

#topbar .subtitle {
  font-size: 0.8rem;
  opacity: 0.8;
}

.app-subtitle {
  font-size: 0.85rem;
  opacity: 0.9;
  letter-spacing: 0.02em;
}

.main-content {
  padding: 1rem 1.5rem 2rem;
  max-width: 1600px;
  margin: 0 auto;
}

.tab-nav {
  display: flex;
  gap: 0.25rem;
  background: #fff;
  border-bottom: 2px solid #e9ecef;
  padding: 0 1.5rem;
  position: sticky;
  top: 52px;
  z-index: 90;
}

.nav-tabs {
  border-bottom: 2px solid rgba(255, 255, 255, 0.1);
  background: linear-gradient(135deg, #1e3a8a 0%, #1d4ed8 100%);
}

.tab-nav button {
  background: none;
  border: none;
  border-bottom: 2px solid transparent;
  margin-bottom: -2px;
  padding: 0.75rem 1.25rem;
  cursor: pointer;
  font-size: 0.9rem;
  color: #6c757d;
  transition: color 0.15s, border-color 0.15s;
  display: flex;
  align-items: center;
  gap: 0.4rem;
}

.nav-tab {
  color: rgba(255, 255, 255, 0.7);
  border-bottom: 3px solid transparent;
  transition: all 0.2s ease;
}

.tab-nav button:hover {
  color: #1565c0;
}

.nav-tab:hover {
  color: #fff;
  background: rgba(255, 255, 255, 0.05);
}

.tab-nav button.active {
  color: #1565c0;
  border-bottom-color: #1565c0;
  font-weight: 600;
}

.nav-tab.active {
  color: #fff;
  border-bottom-color: #4ade80;
  background: rgba(74, 222, 128, 0.1);
  font-weight: 700;
}

.alert-count {
  background: #dc2626;
  color: #fff;
  border-radius: 999px;
  min-width: 18px;
  height: 18px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 0.7rem;
  padding: 0 0.3rem;
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 1rem;
}

.section-header i {
  margin-right: 0.4rem;
}

.section-header h2 {
  margin: 0;
  font-size: 1.1rem;
  font-weight: 600;
  color: #1e293b;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.muted {
  color: #6c757d;
  font-size: 0.85rem;
}

.strong {
  font-weight: 600;
}

.mono {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 0.82rem;
}

.nowrap {
  white-space: nowrap;
}

.ellipsis {
  display: block;
  max-width: 260px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.filter-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-bottom: 1rem;
  align-items: center;
  background: #fff;
  padding: 0.75rem 1rem;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.07);
}

.filter-bar .p-select,
.filter-bar .p-dropdown {
  min-width: 150px;
}

.filter-search .p-inputtext {
  width: 240px;
}

.filter-search.short .p-inputtext {
  width: 180px;
}

.date-input {
  height: 38px;
  border: 1px solid #ced4da;
  border-radius: 6px;
  padding: 0.4rem 0.65rem;
  font: inherit;
  color: #495057;
}

.dashboard-error {
  margin-bottom: 1rem;
}

.source-chip {
  display: inline-block;
  border: 1px solid;
  border-radius: 4px;
  padding: 0.25rem 0.5rem;
  font-size: 0.78rem;
  font-weight: 600;
  background: #fff;
}

.account-summary {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
  align-items: center;
}

.detail-panel {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 1rem;
}

.detail-head {
  display: flex;
  justify-content: space-between;
  gap: 1rem;
  align-items: flex-start;
  margin-bottom: 1rem;
}

.detail-head h3 {
  margin: 0 0 0.25rem;
  color: #1565c0;
  font-size: 1rem;
}

.detail-tags {
  display: flex;
  gap: 0.4rem;
  flex-wrap: wrap;
  justify-content: flex-end;
}

.detail-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(160px, 1fr));
  gap: 0.75rem 1.25rem;
  margin-bottom: 1rem;
}

.detail-grid span {
  display: block;
  color: #6c757d;
  font-size: 0.78rem;
  margin-bottom: 0.15rem;
}

.accounts-title {
  color: #374151;
  font-size: 0.85rem;
  font-weight: 700;
  margin-bottom: 0.5rem;
}

.accounts-grid {
  display: grid;
  gap: 0.4rem;
}

.account-row {
  display: grid;
  grid-template-columns: 120px minmax(160px, 1fr) 140px;
  align-items: center;
  gap: 0.75rem;
  padding: 0.5rem 0.6rem;
  border: 1px solid #eef2f7;
  border-radius: 6px;
  background: #f8fafc;
}

.metric-grid {
  display: grid;
  grid-template-columns: repeat(6, minmax(150px, 1fr));
  gap: 1rem;
}

.metric-card .p-card-content {
  display: flex;
  align-items: center;
  gap: 0.8rem;
  padding: 0;
}

.metric-icon {
  font-size: 1.25rem;
}

.metric-value {
  font-size: 1.8rem;
  line-height: 1;
  font-weight: 700;
}

.metric-label {
  margin-top: 0.35rem;
  color: #64748b;
  font-size: 0.78rem;
  text-transform: uppercase;
}

.simple-table {
  width: 100%;
  border-collapse: collapse;
  background: #fff;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
}

.simple-table th {
  background: #f1f3f5;
  color: #495057;
  font-size: 0.78rem;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  padding: 0.75rem 1rem;
  text-align: left;
}

.simple-table td {
  padding: 0.75rem 1rem;
  border-top: 1px solid #eef2f7;
  font-size: 0.9rem;
  vertical-align: middle;
}

.simple-table tr:hover td {
  background: #f8f9fa;
}

.health-row td:first-child {
  border-left: 4px solid #94a3b8;
}

.health-ok td:first-child {
  border-left-color: #16a34a;
}

.health-slow td:first-child {
  border-left-color: #d97706;
}

.health-error td:first-child {
  border-left-color: #dc2626;
}

.error-cell {
  color: #dc2626;
  max-width: 360px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.alerts-list {
  display: grid;
  gap: 0.6rem;
}

.alert-item {
  display: flex;
  align-items: flex-start;
  gap: 0.8rem;
  padding: 0.9rem 1rem;
  border-left: 4px solid #2563eb;
  background: #fff;
  border-radius: 6px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.06);
}

.alert-critical {
  border-left-color: #dc2626;
}

.alert-warning {
  border-left-color: #d97706;
}

.alert-info {
  border-left-color: #2563eb;
}

.alert-icon {
  font-size: 1.2rem;
  margin-top: 0.1rem;
}

.alert-critical .alert-icon {
  color: #dc2626;
}

.alert-warning .alert-icon {
  color: #d97706;
}

.alert-info .alert-icon {
  color: #2563eb;
}

.alert-content {
  flex: 1;
  min-width: 0;
}

.alert-message {
  font-size: 0.92rem;
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 0.2rem;
}

.loading-overlay {
  text-align: center;
  padding: 3rem;
  color: #6c757d;
  font-size: 1.4rem;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  text-align: center;
  padding: 2.5rem;
  color: #9ca3af;
}

.empty-state.large {
  min-height: 220px;
}

.empty-state i {
  font-size: 2.5rem;
  margin-bottom: 0.5rem;
}

@media (max-width: 900px) {
  .main-content {
    padding: 1rem;
  }

  .tab-nav {
    overflow-x: auto;
    padding: 0 1rem;
  }

  .metric-grid {
    grid-template-columns: repeat(2, minmax(150px, 1fr));
  }

  .detail-head {
    flex-direction: column;
  }

  .detail-tags {
    justify-content: flex-start;
  }

  .detail-grid {
    grid-template-columns: 1fr;
  }

  .account-row {
    grid-template-columns: 1fr;
  }

  .filter-search .p-inputtext,
  .filter-search.short .p-inputtext {
    width: 100%;
  }

  .filter-search,
  .filter-bar .p-select,
  .filter-bar .p-dropdown {
    width: 100%;
  }
}
</style>
