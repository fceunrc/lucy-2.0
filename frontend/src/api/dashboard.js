// By Carlos Dagorret (c) - 2026
import axios from 'axios';
import { PAGE_SIZE } from '../utils/formatters';

const client = axios.create({
  baseURL: '/dashboard/api',
  withCredentials: true,
  headers: {
    Accept: 'application/json',
  },
});

function compactParams(params) {
  return Object.fromEntries(
    Object.entries(params).filter(([, value]) => value !== '' && value !== null && value !== undefined),
  );
}

export async function getPersons(page = 1, search = '', type = '', status = '', source = '') {
  const response = await client.get('/persons', {
    params: compactParams({
      page,
      page_size: PAGE_SIZE,
      search,
      type,
      status,
      source,
    }),
  });

  return response.data;
}

export async function getMetrics() {
  const response = await client.get('/metrics');
  return response.data;
}

export async function getHealth() {
  const response = await client.get('/health');
  return response.data;
}

export async function getAudit(page = 1, search = '', dateFrom = '', dateTo = '') {
  const response = await client.get('/audit', {
    params: compactParams({
      page,
      page_size: PAGE_SIZE,
      search,
      date_from: dateFrom,
      date_to: dateTo,
    }),
  });

  return response.data;
}

export async function getAlerts() {
  const response = await client.get('/alerts');
  return response.data;
}
