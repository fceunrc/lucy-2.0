<!-- By Carlos Dagorret (c) - 2026 -->
<script setup>
defineProps({
  search: { type: String, required: true },
  typeFilter: { type: String, required: true },
  statusFilter: { type: String, required: true },
  sourceFilter: { type: String, required: true },
  typeOptions: { type: Array, required: true },
  statusOptions: { type: Array, required: true },
  sourceOptions: { type: Array, required: true },
});

defineEmits([
  'update:search',
  'update:typeFilter',
  'update:statusFilter',
  'update:sourceFilter',
  'filter',
  'clear',
]);
</script>

<template>
  <div class="card space-y-4">
    <div class="grid grid-cols-1 md:grid-cols-5 gap-4">
      <input
        :value="search"
        type="text"
        placeholder="Buscar DNI o nombre"
        class="input-base md:col-span-2"
        @input="$emit('update:search', $event.target.value)"
        @keyup.enter="$emit('filter')"
      />

      <select :value="typeFilter" class="input-base" @change="$emit('update:typeFilter', $event.target.value)">
        <option value="">Todos</option>
        <option v-for="item in typeOptions" :key="item.value" :value="item.value">{{ item.label }}</option>
      </select>

      <select :value="statusFilter" class="input-base" @change="$emit('update:statusFilter', $event.target.value)">
        <option value="">Todos</option>
        <option v-for="item in statusOptions" :key="item.value" :value="item.value">{{ item.label }}</option>
      </select>

      <select :value="sourceFilter" class="input-base" @change="$emit('update:sourceFilter', $event.target.value)">
        <option value="">Todos</option>
        <option v-for="item in sourceOptions" :key="item.value" :value="item.value">{{ item.label }}</option>
      </select>
    </div>

    <div class="flex gap-2">
      <button @click="$emit('filter')" class="btn-primary">Buscar</button>
      <button
        @click="$emit('clear')"
        class="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg font-semibold hover:bg-gray-300 transition-all"
      >
        Limpiar
      </button>
    </div>
  </div>
</template>
