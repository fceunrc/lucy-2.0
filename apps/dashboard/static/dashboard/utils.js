/**
 * Formatting helpers for dashboard components.
 */
(function (window) {
  'use strict';

  const {
    PERSON_TYPES,
    STATUSES,
    SOURCES,
    SERVICES,
  } = window.DashboardConstants;

  function findByValue(items, value) {
    return items.find((item) => item.value === value);
  }

  function formatDate(iso) {
    if (!iso) return '-';

    const date = new Date(iso);
    if (Number.isNaN(date.getTime())) return '-';

    return date.toLocaleString('es-AR', {
      dateStyle: 'short',
      timeStyle: 'short',
    });
  }

  function formatStatus(status) {
    const meta = findByValue(STATUSES, status);

    return meta || {
      value: status || 'unknown',
      label: status || 'Sin datos',
      icon: 'pi pi-question-circle',
      severity: 'secondary',
      color: '#64748b',
    };
  }

  function formatPersonType(type) {
    return findByValue(PERSON_TYPES, type) || {
      value: type || '',
      label: type || '-',
      icon: 'pi pi-user',
      severity: 'secondary',
    };
  }

  function formatService(service) {
    return findByValue(SERVICES, service) || {
      value: service || '',
      label: service || '-',
      severity: 'secondary',
      color: '#64748b',
    };
  }

  function getSourceColor(source) {
    return (findByValue(SOURCES, source) || { color: '#64748b' }).color;
  }

  function formatSource(source) {
    return findByValue(SOURCES, source) || {
      value: source || '',
      label: source || '-',
      color: '#64748b',
    };
  }

  function formatNumber(value) {
    return Number(value || 0).toLocaleString('es-AR');
  }

  function debounce(fn, wait) {
    let timer = null;

    return function debounced(...args) {
      clearTimeout(timer);
      timer = setTimeout(() => fn.apply(this, args), wait);
    };
  }

  window.DashboardUtils = {
    formatDate,
    formatStatus,
    formatPersonType,
    formatService,
    getSourceColor,
    formatSource,
    formatNumber,
    debounce,
  };
})(window);
