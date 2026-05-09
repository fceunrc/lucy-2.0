/**
 * Fetch wrapper for dashboard APIs.
 */
(function (window) {
  'use strict';

  const { API_BASE_URL, PAGE_SIZE } = window.DashboardConstants;

  function buildUrl(path, params) {
    const query = new URLSearchParams();

    Object.entries(params || {}).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== '') {
        query.append(key, value);
      }
    });

    const qs = query.toString();
    return `${API_BASE_URL}${path}${qs ? `?${qs}` : ''}`;
  }

  async function requestJson(url) {
    const response = await fetch(url, {
      headers: { Accept: 'application/json' },
      credentials: 'same-origin',
    });

    if (!response.ok) {
      throw new Error(`Dashboard API error: HTTP ${response.status}`);
    }

    return response.json();
  }

  function getPersons(page, search, type, status, source) {
    return requestJson(buildUrl('/persons', {
      page,
      page_size: PAGE_SIZE,
      search,
      type,
      status,
      source,
    }));
  }

  function getMetrics() {
    return requestJson(buildUrl('/metrics'));
  }

  function getHealth() {
    return requestJson(buildUrl('/health'));
  }

  function getAudit(page, search, dateFrom, dateTo) {
    return requestJson(buildUrl('/audit', {
      page,
      page_size: PAGE_SIZE,
      search,
      date_from: dateFrom,
      date_to: dateTo,
    }));
  }

  function getAlerts() {
    return requestJson(buildUrl('/alerts'));
  }

  window.DashboardApi = {
    getPersons,
    getMetrics,
    getHealth,
    getAudit,
    getAlerts,
  };
})(window);
