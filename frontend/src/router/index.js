import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      redirect: () => {
        const token = localStorage.getItem('token')
        const role = localStorage.getItem('userRole')
        if (!token) return '/login'
        return role === 'admin' ? '/dashboard' : '/dashboard'
      }
    },
    {
      path: '/dashboard',
      name: 'dashboard',
      component: () => import('../views/DashboardView.vue'),
      meta: { requiresAuth: true, roles: ['admin', 'user'] }
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/LoginView.vue'),
      meta: { requiresAuth: false }
    },
    {
      path: '/register',
      name: 'register',
      component: () => import('../views/RegisterView.vue'),
      meta: { requiresAuth: false }
    },
    {
      path: '/ecs',
      name: 'ecs',
      component: () => import('../views/ecs/ECSView.vue'),
      meta: { requiresAuth: true, roles: ['admin'] }
    },
    {
      path: '/rds',
      name: 'rds',
      component: () => import('../views/rds/RDSView.vue'),
      meta: { requiresAuth: true, roles: ['admin'] }
    },
    {
      path: '/oss',
      name: 'oss',
      component: () => import('../views/oss/OSSView.vue'),
      meta: { requiresAuth: true, roles: ['admin'] }
    },
    {
      path: '/ram',
      name: 'ram',
      component: () => import('../views/ram/RAMView.vue'),
      meta: { requiresAuth: true, roles: ['admin'] }
    },
    {
      path: '/workorders',
      name: 'workorders',
      component: () => import('../views/workorder/WorkOrderView.vue'),
      meta: { requiresAuth: true, roles: ['admin', 'user'] }
    },
    {
      path: '/monitor',
      name: 'monitor',
      redirect: '/monitor/overview',
      meta: { requiresAuth: true, roles: ['admin', 'user'] },
      children: [
        {
          path: 'overview',
          name: 'monitor-overview',
          component: () => import('../views/monitor/Overview.vue'),
          meta: { requiresAuth: true, roles: ['admin', 'user'] }
        },
        {
          path: 'ack',
          name: 'monitor-ack',
          component: () => import('../views/monitor/AckMonitor.vue'),
          meta: { requiresAuth: true, roles: ['admin', 'user'] }
        },
        {
          path: 'ecs',
          name: 'monitor-ecs',
          component: () => import('../views/monitor/EcsMonitor.vue'),
          meta: { requiresAuth: true, roles: ['admin', 'user'] }
        },
        {
          path: 'rds',
          name: 'monitor-rds',
          component: () => import('../views/monitor/RdsMonitor.vue'),
          meta: { requiresAuth: true, roles: ['admin', 'user'] }
        }
      ]
    }
  ]
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  const userRole = localStorage.getItem('userRole')
  
  if (to.meta.requiresAuth === false) {
    if (token && (to.path === '/login' || to.path === '/register')) {
      next(userRole === 'admin' ? '/ecs' : '/monitor')
      return
    }
    next()
    return
  }
  
  if (!token) {
    next('/login')
    return
  }
  
  if (to.meta.roles && !to.meta.roles.includes(userRole)) {
    next(userRole === 'admin' ? '/ecs' : '/monitor')
    return
  }
  
  next()
})

export default router
