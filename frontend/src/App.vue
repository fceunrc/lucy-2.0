<!-- By Carlos Dagorret (c) - 2026 -->
<script setup>
/**
 * LUCY 2.0 - App Principal
 *
 * Componente raiz que:
 * - Renderiza header con branding
 * - Tabs de navegacion (Personas, Metricas, Health, Auditoria, Alertas)
 * - Carga componentes dinamicos segun tab activo
 *
 * Layout:
 * - Header: Gradient azul profesional
 * - Tabs: Navegacion sticky con indicador activo (verde)
 * - Main: Contenedor con max-width y padding
 */
import { ref } from 'vue';
import PersonasSection from './components/PersonasSection.vue';
import MetricasSection from './components/MetricasSection.vue';
import HealthSection from './components/HealthSection.vue';
import AuditoriaSection from './components/AuditoriaSection.vue';
import AlertasSection from './components/AlertasSection.vue';

const activeTab = ref('personas');
const tabs = ['personas', 'metricas', 'health', 'auditoria', 'alertas'];

const tabLabels = {
  personas: 'Personas',
  metricas: 'Metricas',
  health: 'Health',
  auditoria: 'Auditoria',
  alertas: 'Alertas',
};

const tabIcons = {
  personas: '👥',
  metricas: '📊',
  health: '❤️',
  auditoria: '📋',
  alertas: '🔔',
};

const tabComponents = {
  personas: PersonasSection,
  metricas: MetricasSection,
  health: HealthSection,
  auditoria: AuditoriaSection,
  alertas: AlertasSection,
};
</script>

<template>
  <div class="min-h-screen bg-gray-50">
    <header class="bg-gradient-to-r from-primary-600 to-primary-800 text-white shadow-lg">
      <div class="max-w-7xl mx-auto px-6 py-4">
        <div class="flex items-center justify-between">
          <div>
            <h1 class="text-2xl font-bold tracking-wide">LUCY 2.0</h1>
            <p class="text-primary-50 text-sm">Panel de administracion de identidades</p>
          </div>
        </div>
      </div>

      <nav class="bg-primary-700 border-t border-primary-600">
        <div class="max-w-7xl mx-auto px-6">
          <div class="flex gap-2 overflow-x-auto">
            <button
              v-for="tab in tabs"
              :key="tab"
              type="button"
              @click="activeTab = tab"
              :class="[
                'px-6 py-3 border-b-2 font-medium transition-all whitespace-nowrap',
                activeTab === tab
                  ? 'border-green-400 text-white'
                  : 'border-transparent text-primary-50 hover:text-white hover:bg-white/5'
              ]"
            >
              <span class="mr-2">{{ tabIcons[tab] }}</span>
              {{ tabLabels[tab] }}
            </button>
          </div>
        </div>
      </nav>
    </header>

    <main class="max-w-7xl mx-auto px-6 py-8">
      <component :is="tabComponents[activeTab]" />
    </main>
  </div>
</template>
