// By Carlos Dagorret (c) - 2026
/**
 * LUCY 2.0 - Vue 3 + Tailwind CSS Frontend
 *
 * Entry point para la aplicacion Vue.
 * - Carga Tailwind CSS (style.css)
 * - Monta App.vue en #app
 */

import { createApp } from 'vue';
import App from './App.vue';
import './style.css';

const app = createApp(App);
app.mount('#app');
