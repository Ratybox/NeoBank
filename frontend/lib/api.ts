import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Intercepteur pour ajouter le token JWT
api.interceptors.request.use(
  (config) => {
    const token = typeof window !== 'undefined' ? localStorage.getItem('access_token') : null;
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Fonction pour retry avec backoff exponentiel
const retryRequest = async (
  config: { url?: string; method?: string; [key: string]: unknown },
  retries = 3,
  delay = 1000
): Promise<unknown> => {
  try {
    return await api(config);
  } catch (error: unknown) {
    const axiosError = error as { response?: { status?: number } };
    if (axiosError.response?.status === 429 && retries > 0) {
      // Rate limit - attendre avec backoff exponentiel
      const waitTime = delay * Math.pow(2, 3 - retries);
      await new Promise(resolve => setTimeout(resolve, waitTime));
      return retryRequest(config, retries - 1, delay);
    }
    throw error;
  }
};

// Intercepteur pour gérer les erreurs 401 (token expiré) et 429 (rate limit)
api.interceptors.response.use(
  (response) => response,
  async (error: unknown) => {
    const axiosError = error as { 
      response?: { status?: number };
      config?: { 
        url?: string; 
        method?: string; 
        headers?: Record<string, string>; 
        _retry?: boolean;
        [key: string]: unknown;
      };
    };
    const originalRequest = axiosError.config;

    if (!originalRequest) {
      return Promise.reject(error);
    }

    // Gestion du rate limiting (429)
    if (axiosError.response?.status === 429 && !originalRequest._retry) {
      originalRequest._retry = true;
      
      // Retry avec backoff exponentiel
      try {
        return await retryRequest(originalRequest);
      } catch (retryError) {
        console.error('Rate limit exceeded after retries');
        return Promise.reject(retryError);
      }
    }

    // Gestion du token expiré (401)
    if (axiosError.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = typeof window !== 'undefined' ? localStorage.getItem('refresh_token') : null;
        if (refreshToken) {
          const response = await axios.post(`${API_URL}/auth/refresh/`, {
            refresh: refreshToken,
          });

          const { access } = response.data as { access: string };
          localStorage.setItem('access_token', access);

          if (originalRequest.headers) {
            originalRequest.headers.Authorization = `Bearer ${access}`;
          }
          return api(originalRequest);
        }
      } catch (refreshError) {
        // Refresh token invalide, déconnexion
        if (typeof window !== 'undefined') {
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
          localStorage.removeItem('user');
          window.location.href = '/login';
        }
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  register: (data: {
    username: string;
    email: string;
    password: string;
    password_confirm: string;
    user_type?: string;
    phone?: string;
    first_name?: string;
    last_name?: string;
  }) => api.post('/auth/register/', data),

  login: (username: string, password: string) =>
    api.post('/auth/login/', { username, password }),

  logout: (refresh: string) => api.post('/auth/logout/', { refresh }),

  changePassword: (data: {
    old_password: string;
    new_password: string;
    new_password_confirm: string;
  }) => api.post('/auth/change-password/', data),
};

// Users API
export const usersAPI = {
  getAll: () => api.get('/users/'),
  getById: (id: number) => api.get(`/users/${id}/`),
  create: (data: any) => api.post('/users/', data),
  update: (id: number, data: any) => api.put(`/users/${id}/`, data),
  delete: (id: number) => api.delete(`/users/${id}/`),
  getProfile: () => api.get('/users/profile/'),
  updateProfile: (data: any) => api.put('/users/profile/', data),
};

// Comptes API
export const comptesAPI = {
  getAll: (params?: any) => api.get('/comptes/', { params }),
  getById: (id: number) => api.get(`/comptes/${id}/`),
  create: (data: any) => api.post('/comptes/', data),
  update: (id: number, data: any) => api.put(`/comptes/${id}/`, data),
  delete: (id: number) => api.delete(`/comptes/${id}/`),
};

// Cartes API
export const cartesAPI = {
  getAll: (params?: any) => api.get('/cartes/', { params }),
  getById: (id: number) => api.get(`/cartes/${id}/`),
  create: (data: any) => api.post('/cartes/', data),
  update: (id: number, data: any) => api.put(`/cartes/${id}/`, data),
  block: (id: number) => api.post(`/cartes/${id}/bloquer/`),
  unblock: (id: number) => api.post(`/cartes/${id}/debloquer/`),
  bloquer: (id: number) => api.post(`/cartes/${id}/bloquer/`),
  debloquer: (id: number) => api.post(`/cartes/${id}/debloquer/`),
};

// Transactions API
export const transactionsAPI = {
  getAll: (params?: any) => api.get('/transactions/', { params }),
  getById: (id: number) => api.get(`/transactions/${id}/`),
  create: (data: any) => api.post('/transactions/', data),
  update: (id: number, data: any) => api.put(`/transactions/${id}/`, data),
  delete: (id: number) => api.delete(`/transactions/${id}/`),
  mesTransactions: () => api.get('/transactions/mes_transactions/'),
  approve: (id: number) => api.post(`/transactions/${id}/approuver/`),
  reject: (id: number, raison?: string) => api.post(`/transactions/${id}/rejeter/`, { raison }),
  approuver: (id: number) => api.post(`/transactions/${id}/approuver/`),
  rejeter: (id: number, raison?: string) =>
    api.post(`/transactions/${id}/rejeter/`, { raison }),
  export: (params?: any) =>
    api.get('/transactions/export_csv/', { params, responseType: 'blob' }),
  exportCSV: (params?: any) =>
    api.get('/transactions/export_csv/', { params, responseType: 'blob' }),
};

// Notifications API
export const notificationsAPI = {
  getAll: (params?: any) => api.get('/notifications/', { params }),
  getById: (id: number) => api.get(`/notifications/${id}/`),
  markAsRead: (id: number) => api.post(`/notifications/${id}/marquer_lu/`),
  archive: (id: number) => api.post(`/notifications/${id}/archiver/`),
  marquerLu: (id: number) => api.post(`/notifications/${id}/marquer_lu/`),
  archiver: (id: number) => api.post(`/notifications/${id}/archiver/`),
};

// Decisions API
export const decisionsAPI = {
  getAll: (params?: any) => api.get('/decisions/', { params }),
  getById: (id: number) => api.get(`/decisions/${id}/`),
  create: (data: any) => api.post('/decisions/', data),
};

// Dashboard API
export const dashboardAPI = {
  getStats: () => api.get('/dashboard/stats/'),
};

export default api;
