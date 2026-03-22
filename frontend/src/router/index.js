import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', name: 'Dashboard', component: () => import('@/views/Dashboard.vue') },
  { path: '/departments/:id', name: 'DepartmentDetail', component: () => import('@/views/DepartmentDetail.vue') },
  { path: '/tasks', name: 'Tasks', component: () => import('@/views/Tasks.vue') },
  { path: '/settings', name: 'Settings', component: () => import('@/views/Settings.vue') },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
