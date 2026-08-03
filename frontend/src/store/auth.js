import { defineStore } from 'pinia';
import { login as loginApi, getCurrentUser } from '@/api/auth.js';

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    user: null,
  }),
  actions: {
    async login(credentials) {
      const res = await loginApi(credentials);
      this.token = res.data.token;
      localStorage.setItem('token', this.token);
      return res;
    },
    async fetchUser() {
      const res = await getCurrentUser();
      this.user = res.data;
      return res;
    },
    logout() {
      this.token = '';
      this.user = null;
      localStorage.removeItem('token');
    },
  },
});
