// By Carlos Dagorret (c) - 2026
import { PERSON_TYPES, SERVICES, SOURCES, STATUSES } from './constants';
import { findByValue } from './helpers';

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
