<!-- By Carlos Dagorret (c) - 2026 -->
<script setup>
import { formatDate } from '../../utils/formatters';

defineProps({
  person: { type: Object, required: true },
});

defineEmits(['change-status']);
</script>

<template>
  <div class="card">
    <h3 class="text-lg font-bold text-gray-900 mb-2">{{ person.nombre }}</h3>
    <p class="text-sm text-gray-600 mb-4">DNI {{ person.dni }} · {{ formatDate(person.created_at) }}</p>

    <div class="space-y-4">
      <div
        v-for="account in person.accounts"
        :key="account.id"
        class="flex items-center justify-between bg-white border border-gray-300 rounded-lg p-4 hover:border-gray-400 transition-colors"
      >
        <div class="flex items-center gap-4">
          <span
            :class="[
              'badge font-bold',
              account.service === 'teams'
                ? 'bg-blue-100 text-blue-800'
                : account.service === 'moodle'
                  ? 'bg-orange-100 text-orange-800'
                  : 'bg-slate-100 text-slate-800'
            ]"
          >
            {{ account.service.toUpperCase() }}
          </span>
          <span class="text-sm font-mono text-gray-600">{{ account.account_id || '-' }}</span>
          <span :class="['badge', account.status === 'active' ? 'badge-success' : 'badge-danger']">
            {{ account.status }}
          </span>
        </div>

        <div class="flex gap-2">
          <button
            v-if="account.service === 'teams' && account.status === 'active'"
            @click.stop="$emit('change-status', account.id, 'blocked')"
            class="btn-danger"
          >
            🔒 Block
          </button>
          <button
            v-if="account.service === 'teams' && account.status === 'active'"
            @click.stop="$emit('change-status', account.id, 'suspended')"
            class="btn-warning"
          >
            ⏸️ Suspend
          </button>
          <button
            v-if="account.service === 'teams' && (account.status === 'blocked' || account.status === 'suspended')"
            @click.stop="$emit('change-status', account.id, 'active')"
            class="btn-success"
          >
            🔓 Unblock
          </button>

          <button
            v-if="account.service === 'moodle' && account.status === 'active'"
            @click.stop="$emit('change-status', account.id, 'inactive')"
            class="btn-warning"
          >
            ❌ Deactivate
          </button>
          <button
            v-if="account.service === 'moodle' && account.status === 'inactive'"
            @click.stop="$emit('change-status', account.id, 'active')"
            class="btn-success"
          >
            ✅ Activate
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
