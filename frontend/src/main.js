import { createApp } from 'vue';
import PrimeVue from 'primevue/config';
import Aura from '@primeuix/themes/aura';
import App from './App.vue';

import DataTable from 'primevue/datatable';
import Column from 'primevue/column';
import Tag from 'primevue/tag';
import Button from 'primevue/button';
import InputText from 'primevue/inputtext';
import Message from 'primevue/message';
import Select from 'primevue/select';
import Paginator from 'primevue/paginator';
import Card from 'primevue/card';

import 'primeicons/primeicons.css';

const app = createApp(App);

app.use(PrimeVue, {
  theme: {
    preset: Aura,
  },
});

app.component('DataTable', DataTable);
app.component('Column', Column);
app.component('Tag', Tag);
app.component('Button', Button);
app.component('InputText', InputText);
app.component('Message', Message);
app.component('Select', Select);
app.component('Paginator', Paginator);
app.component('Card', Card);

app.mount('#app');
