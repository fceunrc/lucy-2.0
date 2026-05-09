export const PAGE_SIZE = 20;

export const PERSON_TYPES = [
  { value: 'student', label: 'Estudiante', icon: 'pi pi-graduation-cap', severity: 'info' },
  { value: 'postgraduate', label: 'Posgrado', icon: 'pi pi-book', severity: 'warning' },
  { value: 'civilian', label: 'Civil', icon: 'pi pi-user', severity: 'secondary' },
];

export const STATUSES = [
  { value: 'active', label: 'Activo', icon: 'pi pi-check-circle', severity: 'success', color: '#16a34a' },
  { value: 'suspended', label: 'Suspendido', icon: 'pi pi-pause-circle', severity: 'warning', color: '#d97706' },
  { value: 'deleted', label: 'Eliminado', icon: 'pi pi-times-circle', severity: 'danger', color: '#dc2626' },
  { value: 'pending', label: 'Pendiente', icon: 'pi pi-clock', severity: 'info', color: '#2563eb' },
  { value: 'success', label: 'Correcto', icon: 'pi pi-check-circle', severity: 'success', color: '#16a34a' },
  { value: 'failed', label: 'Fallido', icon: 'pi pi-times-circle', severity: 'danger', color: '#dc2626' },
  { value: 'warning', label: 'Advertencia', icon: 'pi pi-exclamation-triangle', severity: 'warning', color: '#d97706' },
  { value: 'info', label: 'Info', icon: 'pi pi-info-circle', severity: 'info', color: '#2563eb' },
  { value: 'ok', label: 'OK', icon: 'pi pi-check-circle', severity: 'success', color: '#16a34a' },
  { value: 'error', label: 'Error', icon: 'pi pi-times-circle', severity: 'danger', color: '#dc2626' },
  { value: 'slow', label: 'Lento', icon: 'pi pi-clock', severity: 'warning', color: '#d97706' },
  { value: 'unknown', label: 'Sin datos', icon: 'pi pi-question-circle', severity: 'secondary', color: '#64748b' },
  { value: 'critical', label: 'Critica', icon: 'pi pi-times-circle', severity: 'danger', color: '#dc2626' },
];

export const SOURCES = [
  { value: 'sial', label: 'SIAL', color: '#475569' },
  { value: 'form', label: 'Formulario', color: '#2563eb' },
  { value: 'api', label: 'API', color: '#7c3aed' },
  { value: 'cli', label: 'CLI', color: '#0891b2' },
  { value: 'import', label: 'Import', color: '#db2777' },
  { value: 'manual', label: 'Manual', color: '#4b5563' },
];

export const SERVICES = [
  { value: 'teams', label: 'Teams', severity: 'info', color: '#5b5fc7' },
  { value: 'moodle', label: 'Moodle', severity: 'warning', color: '#f97316' },
  { value: 'evelia', label: 'Evelia', severity: 'success', color: '#059669' },
  { value: 'sial', label: 'SIAL', severity: 'secondary', color: '#475569' },
];

function findByValue(items, value) {
  return items.find((item) => item.value === value);
}

export function formatDate(iso) {
  if (!iso) return '-';

  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return '-';

  return date.toLocaleString('es-AR', {
    dateStyle: 'short',
    timeStyle: 'short',
  });
}

export function formatStatus(status) {
  const meta = findByValue(STATUSES, status);

  return {
    label: meta?.label || status || 'Sin datos',
    severity: meta?.severity || 'secondary',
    icon: meta?.icon || 'pi pi-question-circle',
  };
}

export function formatPersonType(type) {
  return findByValue(PERSON_TYPES, type)?.label || type || '-';
}

export function getPersonTypeMeta(type) {
  return findByValue(PERSON_TYPES, type) || {
    label: type || '-',
    severity: 'secondary',
    icon: 'pi pi-user',
  };
}

export function getServiceMeta(service) {
  return findByValue(SERVICES, service) || {
    label: service || '-',
    severity: 'secondary',
    color: '#64748b',
  };
}

export function getSourceColor(source) {
  return findByValue(SOURCES, source)?.color || '#64748b';
}

export function formatSource(source) {
  return findByValue(SOURCES, source)?.label || source || '-';
}

export function formatNumber(value) {
  return Number(value || 0).toLocaleString('es-AR');
}

export function debounce(fn, wait) {
  let timer = null;

  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), wait);
  };
}
