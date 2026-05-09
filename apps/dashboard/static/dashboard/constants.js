/**
 * LUCY 2.0 dashboard constants.
 * Loaded as a browser global because this dashboard runs from Django templates.
 */
(function (window) {
  'use strict';

  const API_BASE_URL = '/dashboard/api';
  const PAGE_SIZE = 20;

  const PERSON_TYPES = [
    { value: 'student', label: 'Estudiante', icon: 'pi pi-graduation-cap', severity: 'info' },
    { value: 'postgraduate', label: 'Posgrado', icon: 'pi pi-book', severity: 'warning' },
    { value: 'civilian', label: 'Civil', icon: 'pi pi-user', severity: 'secondary' },
  ];

  const STATUSES = [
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

  const SOURCES = [
    { value: 'sial', label: 'SIAL', color: '#475569' },
    { value: 'form', label: 'Formulario', color: '#2563eb' },
    { value: 'api', label: 'API', color: '#7c3aed' },
    { value: 'cli', label: 'CLI', color: '#0891b2' },
    { value: 'import', label: 'Import', color: '#db2777' },
    { value: 'manual', label: 'Manual', color: '#4b5563' },
  ];

  const SERVICES = [
    { value: 'teams', label: 'Teams', severity: 'info', color: '#5b5fc7' },
    { value: 'moodle', label: 'Moodle', severity: 'warning', color: '#f97316' },
    { value: 'evelia', label: 'Evelia', severity: 'success', color: '#059669' },
    { value: 'sial', label: 'SIAL', severity: 'secondary', color: '#475569' },
  ];

  const HEALTH_THRESHOLDS = {
    okResponseMs: 500,
    slowResponseMs: 2000,
    staleMetricMinutes: 30,
  };

  window.DashboardConstants = {
    API_BASE_URL,
    PAGE_SIZE,
    PERSON_TYPES,
    STATUSES,
    SOURCES,
    SERVICES,
    HEALTH_THRESHOLDS,
  };
})(window);
