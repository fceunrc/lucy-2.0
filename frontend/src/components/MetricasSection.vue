<!-- By Carlos Dagorret (c) - 2026 -->
<template>
  <div class="space-y-4">
    <div class="flex items-center justify-between">
      <h2 class="text-2xl font-bold text-gray-900">Metricas</h2>
      <button @click="refresh" class="text-blue-600 hover:text-blue-800">Actualizar</button>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      <div class="card">
        <div class="flex items-center gap-4">
          <div class="text-4xl text-blue-600">👥</div>
          <div>
            <div class="text-3xl font-bold text-gray-900">{{ metrics.total_personas || 0 }}</div>
            <div class="text-sm text-gray-600">Personas</div>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="flex items-center gap-4">
          <div class="text-4xl text-blue-600">🎓</div>
          <div>
            <div class="text-3xl font-bold text-gray-900">{{ metrics.by_type?.student || 0 }}</div>
            <div class="text-sm text-gray-600">Estudiantes</div>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="flex items-center gap-4">
          <div class="text-4xl text-orange-600">📘</div>
          <div>
            <div class="text-3xl font-bold text-gray-900">{{ metrics.by_type?.postgraduate || 0 }}</div>
            <div class="text-sm text-gray-600">Postgrado</div>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="flex items-center gap-4">
          <div class="text-4xl text-blue-600">💬</div>
          <div>
            <div class="text-3xl font-bold text-gray-900">{{ metrics.accounts?.teams || 0 }}</div>
            <div class="text-sm text-gray-600">Teams Activos</div>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="flex items-center gap-4">
          <div class="text-4xl text-orange-600">📚</div>
          <div>
            <div class="text-3xl font-bold text-gray-900">{{ metrics.accounts?.moodle || 0 }}</div>
            <div class="text-sm text-gray-600">Moodle Activos</div>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="flex items-center gap-4">
          <div class="text-4xl text-red-600">⚠️</div>
          <div>
            <div class="text-3xl font-bold text-gray-900">{{ metrics.errors_24h?.teams || 0 }}</div>
            <div class="text-sm text-gray-600">Errores 24h</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, onUnmounted, ref } from 'vue';
import { getMetrics } from '../api/dashboard';

const metrics = ref({});
let timer = null;

async function loadMetrics() {
  try {
    metrics.value = await getMetrics();
  } catch {
    metrics.value = {};
  }
}

function refresh() {
  loadMetrics();
}

onMounted(() => {
  loadMetrics();
  timer = setInterval(loadMetrics, 60_000);
});

onUnmounted(() => {
  clearInterval(timer);
});
</script>
