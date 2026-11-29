import axios from 'axios';

/*
 * API client (Extract Class): the one place that knows the backend URL,
 * how the bearer token is attached, and the shape of server responses.
 * Pages call the named functions below instead of building requests.
 */

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

const http = axios.create({ baseURL: `${BACKEND_URL}/api` });

// The token is the one App.js stores at login and removes at logout.
http.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Hide Delegate: callers get the payload, not the Axios response envelope.
const data = (request) => request.then((response) => response.data);

// Hide Delegate: callers ask for "the server's message", not error.response.data.detail.
export const errorMessage = (error, fallback) => error.response?.data?.detail || fallback;

export const authApi = {
  login: (username, password) => data(http.post('/auth/login', { username, password })),
};

export const usersApi = {
  list: () => data(http.get('/users')),
  create: (teacher) => data(http.post('/users', teacher)),
  remove: (userId) => data(http.delete(`/users/${userId}`)),
};

export const schedulesApi = {
  list: () => data(http.get('/schedules')),
  create: (entry) => data(http.post('/schedules', entry)),
  update: (scheduleId, changes) => data(http.put(`/schedules/${scheduleId}`, changes)),
  remove: (scheduleId) => data(http.delete(`/schedules/${scheduleId}`)),
};

export const settingsApi = {
  breakAfter: () => data(http.get('/settings/break-period')).then((settings) => settings.break_after_period),
  setBreakAfter: (period) => data(http.put(`/settings/break-period?break_after=${period}`, {})),
};

export const changelogsApi = {
  list: () => data(http.get('/changelogs')),
};

export const demoApi = {
  loadSchedules: () => data(http.post('/demo/load-schedules', {})),
  clearSchedules: () => data(http.post('/demo/clear-schedules', {})),
};
