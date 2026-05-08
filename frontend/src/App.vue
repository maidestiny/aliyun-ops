<template>
  <router-view v-if="isAuthPage" v-slot="{ Component }">
    <component :is="Component" />
  </router-view>
  
  <div v-else class="app-container" :class="{ 'sidebar-collapsed': isCollapsed }">
    <aside class="sidebar" :class="{ 'collapsed': isCollapsed }">
      <div class="logo-section">
        <div class="logo-icon">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 2L2 7L12 12L22 7L12 2Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M2 17L12 22L22 17" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M2 12L12 17L22 12" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <transition name="fade">
          <span v-show="!isCollapsed" class="logo-text">ZXT运维平台</span>
        </transition>
      </div>

      <nav class="nav-menu">
        <div 
          v-for="item in filteredMenuItems" 
          :key="item.path"
        >
          <div
            class="nav-item"
            :class="{ 
              'active': activeIndex === item.path || (item.children && activeIndex.startsWith(item.path)),
              'has-children': item.children
            }"
            @click="handleMenuClick(item)"
          >
            <div class="nav-icon">
              <component :is="item.icon" />
            </div>
            <transition name="fade">
              <span v-show="!isCollapsed" class="nav-text">{{ item.name }}</span>
            </transition>
            <svg 
              v-if="item.children && !isCollapsed" 
              class="expand-icon"
              :class="{ 'expanded': isMenuExpanded(item.path) }"
              viewBox="0 0 24 24" 
              fill="none" 
              xmlns="http://www.w3.org/2000/svg"
            >
              <path d="M6 9L12 15L18 9" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>
          
          <transition name="submenu">
            <div 
              v-if="item.children && isMenuExpanded(item.path) && !isCollapsed" 
              class="submenu"
            >
              <div
                v-for="child in item.children"
                :key="child.path"
                class="nav-item sub-item"
                :class="{ 'active': activeIndex === child.path }"
                @click="handleMenuClick(child)"
              >
                <div class="nav-icon">
                  <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <circle cx="12" cy="12" r="3" fill="currentColor"/>
                  </svg>
                </div>
                <span class="nav-text">{{ child.name }}</span>
              </div>
            </div>
          </transition>
        </div>
      </nav>

      <div class="collapse-btn" @click="toggleSidebar">
        <svg :class="{ 'rotated': isCollapsed }" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M15 18L9 12L15 6" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </div>
    </aside>

    <div class="main-wrapper">
      <header class="top-header">
        <div class="header-left">
          <h1 class="page-title">{{ currentPageTitle }}</h1>
        </div>
        <div class="header-right">
          <div class="search-box">
            <svg class="search-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <circle cx="11" cy="11" r="8" stroke="currentColor" stroke-width="2"/>
              <path d="M21 21L16.65 16.65" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
            <input 
              :value="globalSearch"
              @input="(e) => setGlobalSearch(e.target.value)"
              @keyup.enter="handleGlobalSearch"
              type="text" 
              placeholder="搜索资源..." 
              class="search-input" 
            />
          </div>

          <div class="notification-btn">
            <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M18 8C18 6.4087 17.3679 4.88258 16.2426 3.75736C15.1174 2.63214 13.5913 2 12 2C10.4087 2 8.88258 2.63214 7.75736 3.75736C6.63214 4.88258 6 6.4087 6 8C6 15 3 17 3 17H21C21 17 18 15 18 8Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M13.73 21C13.5542 21.3031 13.3019 21.5547 12.9982 21.7295C12.6946 21.9044 12.3504 21.9965 12 21.9965C11.6496 21.9965 11.3054 21.9044 11.0018 21.7295C10.6982 21.5547 10.4458 21.3031 10.27 21" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            <span class="notification-badge">3</span>
          </div>

          <el-dropdown trigger="click" @command="handleUserCommand">
            <div class="user-info">
              <div class="user-avatar">
                {{ username ? username.charAt(0).toUpperCase() : 'U' }}
              </div>
              <span class="user-name">{{ username || '用户' }}</span>
              <span class="user-role" :class="userRole">{{ userRole === 'admin' ? '管理员' : '普通用户' }}</span>
              <svg class="dropdown-arrow" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M6 9L12 15L18 9" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M20 21V19C20 17.9391 19.5786 16.9217 18.8284 16.1716C18.0783 15.4214 17.0609 15 16 15H8C6.93913 15 5.92172 15.4214 5.17157 16.1716C4.42143 16.9217 4 17.9391 4 19V21" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    <circle cx="12" cy="7" r="4" stroke="currentColor" stroke-width="2"/>
                  </svg>
                  个人中心
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M9 21H5C4.46957 21 3.96086 20.7893 3.58579 20.4142C3.21071 20.0391 3 19.5304 3 19V5C3 4.46957 3.21071 3.96086 3.58579 3.58579C3.96086 3.21071 4.46957 3 5 3H9" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    <path d="M16 17L21 12L16 7" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    <path d="M21 12H9" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  </svg>
                  退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </header>

      <main class="main-content">
        <router-view v-slot="{ Component }">
          <transition name="slide-fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, h, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { globalSearch, setGlobalSearch } from './store'

const router = useRouter()
const route = useRoute()
const isCollapsed = ref(false)
const username = ref(localStorage.getItem('username') || '')
const userRole = ref(localStorage.getItem('userRole') || 'user')

const isAuthPage = computed(() => {
  return route.path === '/login' || route.path === '/register'
})

const allMenuItems = [
  {
    path: '/dashboard',
    name: '仪表盘',
    icon: h('svg', { viewBox: '0 0 24 24', fill: 'none', xmlns: 'http://www.w3.org/2000/svg' }, [
      h('rect', { x: '3', y: '3', width: '7', height: '7', rx: '1', stroke: 'currentColor', 'stroke-width': '2' }),
      h('rect', { x: '14', y: '3', width: '7', height: '7', rx: '1', stroke: 'currentColor', 'stroke-width': '2' }),
      h('rect', { x: '3', y: '14', width: '7', height: '7', rx: '1', stroke: 'currentColor', 'stroke-width': '2' }),
      h('rect', { x: '14', y: '14', width: '7', height: '7', rx: '1', stroke: 'currentColor', 'stroke-width': '2' })
    ]),
    roles: ['admin', 'user']
  },
  { 
    path: '/ecs', 
    name: 'ECS实例', 
    icon: h('svg', { viewBox: '0 0 24 24', fill: 'none', xmlns: 'http://www.w3.org/2000/svg' }, [
      h('rect', { x: '2', y: '3', width: '20', height: '6', rx: '1', stroke: 'currentColor', 'stroke-width': '2' }),
      h('rect', { x: '2', y: '15', width: '20', height: '6', rx: '1', stroke: 'currentColor', 'stroke-width': '2' }),
      h('circle', { cx: '6', cy: '6', r: '1', fill: 'currentColor' }),
      h('circle', { cx: '6', cy: '18', r: '1', fill: 'currentColor' })
    ]),
    roles: ['admin']
  },
  { 
    path: '/rds', 
    name: 'RDS实例', 
    icon: h('svg', { viewBox: '0 0 24 24', fill: 'none', xmlns: 'http://www.w3.org/2000/svg' }, [
      h('ellipse', { cx: '12', cy: '6', rx: '8', ry: '3', stroke: 'currentColor', 'stroke-width': '2' }),
      h('path', { d: 'M4 6V12C4 13.66 7.58 15 12 15C16.42 15 20 13.66 20 12V6', stroke: 'currentColor', 'stroke-width': '2' }),
      h('path', { d: 'M4 12V18C4 19.66 7.58 21 12 21C16.42 21 20 19.66 20 18V12', stroke: 'currentColor', 'stroke-width': '2' })
    ]),
    roles: ['admin']
  },
  { 
    path: '/oss', 
    name: 'OSS存储', 
    icon: h('svg', { viewBox: '0 0 24 24', fill: 'none', xmlns: 'http://www.w3.org/2000/svg' }, [
      h('path', { d: 'M4 4C4 2.89543 4.89543 2 6 2H18C19.1046 2 20 2.89543 20 4V20C20 21.1046 19.1046 22 18 22H6C4.89543 22 4 21.1046 4 20V4Z', stroke: 'currentColor', 'stroke-width': '2' }),
      h('path', { d: 'M8 8H16', stroke: 'currentColor', 'stroke-width': '2', 'stroke-linecap': 'round' }),
      h('path', { d: 'M8 12H16', stroke: 'currentColor', 'stroke-width': '2', 'stroke-linecap': 'round' }),
      h('path', { d: 'M8 16H12', stroke: 'currentColor', 'stroke-width': '2', 'stroke-linecap': 'round' })
    ]),
    roles: ['admin']
  },
  { 
    path: '/ram', 
    name: 'RAM用户', 
    icon: h('svg', { viewBox: '0 0 24 24', fill: 'none', xmlns: 'http://www.w3.org/2000/svg' }, [
      h('path', { d: 'M17 21V19C17 17.9391 16.5786 16.9217 15.8284 16.1716C15.0783 15.4214 14.0609 15 13 15H5C3.93913 15 2.92172 15.4214 2.17157 16.1716C1.42143 16.9217 1 17.9391 1 19V21', stroke: 'currentColor', 'stroke-width': '2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }),
      h('circle', { cx: '9', cy: '7', r: '4', stroke: 'currentColor', 'stroke-width': '2' }),
      h('path', { d: 'M23 21V19C22.9993 18.1137 22.7044 17.2528 22.1614 16.5523C21.6184 15.8519 20.8581 15.3516 20 15.13', stroke: 'currentColor', 'stroke-width': '2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }),
      h('path', { d: 'M16 3.13C16.8604 3.35031 17.623 3.85071 18.1676 4.55232C18.7122 5.25392 19.0078 6.11683 19.0078 7.005C19.0078 7.89318 18.7122 8.75608 18.1676 9.45769C17.623 10.1593 16.8604 10.6597 16 10.88', stroke: 'currentColor', 'stroke-width': '2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' })
    ]),
    roles: ['admin']
  },
  { 
    path: '/workorders', 
    name: '运维工单', 
    icon: h('svg', { viewBox: '0 0 24 24', fill: 'none', xmlns: 'http://www.w3.org/2000/svg' }, [
      h('path', { d: 'M14 2H6C4.89543 2 4 2.89543 4 4V20C4 21.1046 4.89543 22 6 22H18C19.1046 22 20 21.1046 20 20V8L14 2Z', stroke: 'currentColor', 'stroke-width': '2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }),
      h('path', { d: 'M14 2V8H20', stroke: 'currentColor', 'stroke-width': '2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }),
      h('path', { d: 'M16 13H8', stroke: 'currentColor', 'stroke-width': '2', 'stroke-linecap': 'round' }),
      h('path', { d: 'M16 17H8', stroke: 'currentColor', 'stroke-width': '2', 'stroke-linecap': 'round' }),
      h('path', { d: 'M10 9H8', stroke: 'currentColor', 'stroke-width': '2', 'stroke-linecap': 'round' })
    ]),
    roles: ['admin', 'user']
  },
  { 
    path: '/monitor', 
    name: '云监控', 
    icon: h('svg', { viewBox: '0 0 24 24', fill: 'none', xmlns: 'http://www.w3.org/2000/svg' }, [
      h('path', { d: 'M3 3V21H21', stroke: 'currentColor', 'stroke-width': '2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }),
      h('path', { d: 'M7 16L11 12L15 14L21 8', stroke: 'currentColor', 'stroke-width': '2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }),
      h('circle', { cx: '21', cy: '8', r: '2', fill: 'currentColor' })
    ]),
    roles: ['admin', 'user'],
    children: [
      { path: '/monitor/overview', name: '监控总览' },
      { path: '/monitor/ack', name: 'ACK集群监控' },
      { path: '/monitor/ecs', name: 'ECS监控' },
      { path: '/monitor/rds', name: 'RDS监控' }
    ]
  }
]

const filteredMenuItems = computed(() => {
  return allMenuItems.filter(item => item.roles.includes(userRole.value))
})

const activeIndex = computed(() => route.path)

const currentPageTitle = computed(() => {
  for (const item of allMenuItems) {
    if (item.path === route.path) {
      return item.name
    }
    if (item.children) {
      const child = item.children.find(child => child.path === route.path)
      if (child) {
        return child.name
      }
    }
  }
  return '控制台'
})

const expandedMenus = ref({})

const toggleSidebar = () => {
  isCollapsed.value = !isCollapsed.value
}

const handleMenuClick = (item) => {
  if (item.children) {
    if (!isCollapsed.value) {
      expandedMenus.value[item.path] = !expandedMenus.value[item.path]
    }
  } else {
    router.push(item.path)
  }
}

const isMenuExpanded = (path) => {
  return expandedMenus.value[path] || false
}

const handleUserCommand = (command) => {
  switch (command) {
    case 'profile':
      ElMessage.info('个人中心功能开发中...')
      break
    case 'logout':
      localStorage.removeItem('token')
      localStorage.removeItem('username')
      localStorage.removeItem('userRole')
      localStorage.removeItem('userInfo')
      ElMessage.success('已退出登录')
      router.push('/login')
      break
  }
}

const handleGlobalSearch = () => {
  console.log('全局搜索:', globalSearch.value)
  // 可以根据当前路由或搜索内容自动导航到对应页面
  if (globalSearch.value) {
    // 这里可以添加自动导航逻辑
  }
}

watch(() => route.path, () => {
  username.value = localStorage.getItem('username') || ''
  userRole.value = localStorage.getItem('userRole') || 'user'
})

onMounted(() => {
  username.value = localStorage.getItem('username') || ''
  userRole.value = localStorage.getItem('userRole') || 'user'
})
</script>

<style scoped>
.app-container {
  display: flex;
  height: 100vh;
  background: #f5f7fa;
  color: #606266;
  overflow: hidden;
}

.sidebar {
  width: 260px;
  background: linear-gradient(180deg, #0f1629 0%, #1a2332 100%);
  border-right: 1px solid rgba(255, 255, 255, 0.05);
  display: flex;
  flex-direction: column;
  transition: width 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  z-index: 100;
}

.sidebar.collapsed {
  width: 80px;
}

.logo-section {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 24px 20px;
  margin-bottom: 8px;
}

.logo-icon {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #ffffff;
}

.logo-icon svg {
  width: 32px;
  height: 32px;
}

.logo-text {
  font-size: 16px;
  font-weight: 600;
  color: #ffffff;
  white-space: nowrap;
}

.nav-menu {
  flex: 1;
  padding: 20px 12px;
  overflow-y: auto;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  margin: 4px 8px;
  border-radius: 12px;
  color: #94a3b8;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}

.nav-item:hover {
  background: rgba(255, 255, 255, 0.05);
  color: #e2e8f0;
}

.nav-item.active {
  background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 100%);
  color: #ffffff;
}

.nav-item.active .nav-icon {
  color: #ffffff;
}

.nav-icon {
  width: 20px;
  height: 20px;
  color: #94a3b8;
  flex-shrink: 0;
}

.nav-text {
  margin-left: 12px;
  font-size: 14px;
  white-space: nowrap;
  overflow: hidden;
}

.expand-icon {
  margin-left: auto;
  width: 16px;
  height: 16px;
  color: #c0c4cc;
  transition: transform 0.3s ease;
}

.expand-icon.expanded {
  transform: rotate(180deg);
}

.submenu {
  padding: 4px 0 4px 16px;
}

.sub-item {
  margin: 2px 8px;
  padding: 10px 16px;
  border-radius: 10px;
}

.sub-item .nav-icon {
  width: 6px;
  height: 6px;
}

.sub-item.active {
  background: rgba(255, 255, 255, 0.08);
  color: #ffffff;
}

.submenu-enter-active,
.submenu-leave-active {
  transition: all 0.3s ease;
  max-height: 500px;
  overflow: hidden;
}

.submenu-enter-from,
.submenu-leave-to {
  max-height: 0;
  opacity: 0;
}

.collapse-btn {
  position: absolute;
  bottom: 24px;
  left: 50%;
  transform: translateX(-50%);
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
  color: #94a3b8;
  cursor: pointer;
  transition: all 0.2s ease;
}

.collapse-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #ffffff;
}

.collapse-btn svg {
  width: 20px;
  height: 20px;
  transition: transform 0.3s ease;
}

.collapse-btn svg.rotated {
  transform: rotate(180deg);
}

.main-wrapper {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background: #f5f7fa;
  min-width: 0;
}

.top-header {
  height: 70px;
  background: #ffffff;
  border-bottom: 1px solid #e4e7ed;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 30px;
}

.header-left {
  display: flex;
  align-items: center;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 20px;
}

.search-box {
  position: relative;
  width: 280px;
}

.search-icon {
  position: absolute;
  left: 12px;
  top: 50%;
  transform: translateY(-50%);
  width: 18px;
  height: 18px;
  color: #c0c4cc;
}

.search-input {
  width: 100%;
  height: 40px;
  background: #f5f7fa;
  border: 1px solid #dcdfe6;
  border-radius: 10px;
  padding: 0 16px 0 40px;
  color: #303133;
  font-size: 14px;
  transition: all 0.2s ease;
}

.search-input::placeholder {
  color: #c0c4cc;
}

.search-input:focus {
  outline: none;
  border-color: #409eff;
  background: #ffffff;
}

.notification-btn {
  position: relative;
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
  border: 1px solid #dcdfe6;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.notification-btn:hover {
  background: rgba(64, 158, 255, 0.1);
  border-color: #409eff;
}

.notification-btn svg {
  width: 20px;
  height: 20px;
  color: #909399;
}

.notification-badge {
  position: absolute;
  top: -4px;
  right: -4px;
  width: 18px;
  height: 18px;
  background: #f56c6c;
  border-radius: 50%;
  font-size: 11px;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 16px;
  background: #f5f7fa;
  border: 1px solid #dcdfe6;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.user-info:hover {
  background: rgba(64, 158, 255, 0.1);
  border-color: #409eff;
}

.user-avatar {
  width: 32px;
  height: 32px;
  background: linear-gradient(135deg, #409eff 0%, #337ecc 100%);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 600;
  font-size: 14px;
}

.user-name {
  color: #303133;
  font-size: 14px;
  font-weight: 500;
}

.user-role {
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 4px;
  font-weight: 500;
}

.user-role.admin {
  background: rgba(64, 158, 255, 0.2);
  color: #409eff;
}

.user-role.user {
  background: rgba(103, 194, 58, 0.2);
  color: #67c23a;
}

.dropdown-arrow {
  width: 16px;
  height: 16px;
  color: #c0c4cc;
}

.main-content {
  flex: 1;
  padding: 24px;
  overflow-x: auto;
  overflow-y: auto;
  background: #f5f7fa;
  min-width: 0;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.slide-fade-enter-active {
  transition: all 0.3s ease-out;
}

.slide-fade-leave-active {
  transition: all 0.2s ease-in;
}

.slide-fade-enter-from {
  transform: translateX(20px);
  opacity: 0;
}

.slide-fade-leave-to {
  transform: translateX(-20px);
  opacity: 0;
}

:deep(.el-dropdown-menu) {
  background: #ffffff !important;
  border: 1px solid #e4e7ed !important;
  border-radius: 12px !important;
  padding: 8px !important;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.15) !important;
}

:deep(.el-dropdown-menu__item) {
  color: #606266 !important;
  padding: 10px 16px !important;
  border-radius: 8px !important;
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px !important;
}

:deep(.el-dropdown-menu__item svg) {
  width: 16px;
  height: 16px;
  color: #909399;
}

:deep(.el-dropdown-menu__item:hover) {
  background: rgba(59, 130, 246, 0.1) !important;
  color: #3b82f6 !important;
}

:deep(.el-dropdown-menu__item:hover svg) {
  color: #3b82f6;
}

:deep(.el-dropdown-menu__item--divided) {
  margin-top: 8px !important;
  border-top: 1px solid rgba(148, 163, 184, 0.1) !important;
  padding-top: 16px !important;
}

@media (max-width: 768px) {
  .sidebar {
    position: fixed;
    left: 0;
    top: 0;
    height: 100vh;
    z-index: 1000;
    transform: translateX(-100%);
  }

  .sidebar:not(.collapsed) {
    transform: translateX(0);
  }

  .search-box {
    display: none;
  }

  .user-name {
    display: none;
  }
}
</style>
