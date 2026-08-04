import { createRouter, createWebHistory } from 'vue-router';
import { useAuthStore } from '@/store/auth.js';
import LoginView from '@/views/login/LoginView.vue';

const routes = [
  { path: '/login', name: 'Login', component: LoginView },
  { path: '/', redirect: '/announcements' },
  { path: '/announcements', component: () => import('@/views/announcement/AnnouncementListView.vue') },
  { path: '/announcements/create', component: () => import('@/views/announcement/AnnouncementFormView.vue') },
  { path: '/announcements/:id', component: () => import('@/views/announcement/AnnouncementDetailView.vue') },
  { path: '/categories', component: () => import('@/views/category/CategoryListView.vue') },
  { path: '/statistics', component: () => import('@/views/statistics/StatisticsDashboardView.vue') },
  { path: '/system/audit-logs', component: () => import('@/views/system/AuditLogView.vue') },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to) => {
  const authStore = useAuthStore();
  if (to.path !== '/login' && !authStore.token) {
    return '/login';
  }
});

export default router;
