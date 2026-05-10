<!-- By Carlos Dagorret (c) - 2026 -->
<script setup>
import { formatPersonType, formatStatus } from '../../utils/formatters';
import PersonasExpanded from './PersonasExpanded.vue';

defineProps({
  persons: { type: Array, required: true },
  loading: { type: Boolean, required: true },
  expandedRows: { type: Object, required: true },
});

defineEmits(['toggle-row', 'change-status']);

function getTypeSeverity(type) {
  if (type === 'student') return 'primary';
  if (type === 'postgraduate') return 'warning';
  return 'danger';
}

function getStatusSeverity(status) {
  if (status === 'active') return 'success';
  if (status === 'suspended') return 'warning';
  return 'danger';
}
</script>

<template>
  <div class="card overflow-hidden">
    <div v-if="loading" class="py-10 text-center text-gray-500">Cargando...</div>

    <table v-else class="w-full">
      <thead class="bg-gray-100 border-b border-gray-300">
        <tr>
          <th class="px-6 py-3 text-left text-sm font-semibold text-gray-700"></th>
          <th class="px-6 py-3 text-left text-sm font-semibold text-gray-700">DNI</th>
          <th class="px-6 py-3 text-left text-sm font-semibold text-gray-700">Nombre</th>
          <th class="px-6 py-3 text-left text-sm font-semibold text-gray-700">Email</th>
          <th class="px-6 py-3 text-left text-sm font-semibold text-gray-700">Tipo</th>
          <th class="px-6 py-3 text-left text-sm font-semibold text-gray-700">Status</th>
          <th class="px-6 py-3 text-left text-sm font-semibold text-gray-700">Cuentas</th>
        </tr>
      </thead>
      <tbody class="divide-y divide-gray-200">
        <template v-for="person in persons" :key="person.id">
          <tr class="hover:bg-gray-50 transition-colors cursor-pointer" @click="$emit('toggle-row', person.id)">
            <td class="px-6 py-4 text-gray-500">
              {{ expandedRows[person.id] ? '▾' : '▸' }}
            </td>
            <td class="px-6 py-4 text-sm text-gray-900 font-medium">{{ person.dni }}</td>
            <td class="px-6 py-4 text-sm text-gray-900">{{ person.nombre }}</td>
            <td class="px-6 py-4 text-sm text-gray-600">{{ person.email_personal || '-' }}</td>
            <td class="px-6 py-4">
              <span :class="['badge', `badge-${getTypeSeverity(person.person_type)}`]">
                {{ formatPersonType(person.person_type) }}
              </span>
            </td>
            <td class="px-6 py-4">
              <span :class="['badge', `badge-${getStatusSeverity(person.status)}`]">
                {{ formatStatus(person.status).label }}
              </span>
            </td>
            <td class="px-6 py-4 text-sm">
              <div class="flex gap-2 flex-wrap">
                <span v-for="account in person.accounts" :key="account.id" class="badge badge-primary">
                  {{ account.service.toUpperCase() }}
                </span>
              </div>
            </td>
          </tr>

          <tr v-if="expandedRows[person.id]" class="bg-gray-50">
            <td colspan="7" class="px-6 py-6">
              <PersonasExpanded
                :person="person"
                @change-status="(accountId, newStatus) => $emit('change-status', accountId, newStatus)"
              />
            </td>
          </tr>
        </template>
      </tbody>
    </table>
  </div>
</template>
