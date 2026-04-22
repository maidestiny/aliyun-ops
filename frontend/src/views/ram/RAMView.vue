<template>
  <div class="ram-view page-view">
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon total">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M17 21V19C17 17.9391 16.5786 16.9217 15.8284 16.1716C15.0783 15.4214 14.0609 15 13 15H5C3.93913 15 2.92172 15.4214 2.17157 16.1716C1.42143 16.9217 1 17.9391 1 19V21" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <circle cx="9" cy="7" r="4" stroke="currentColor" stroke-width="2"/>
            <path d="M23 21V19C22.9993 18.1137 22.7044 17.2528 22.1614 16.5523C21.6184 15.8519 20.8581 15.3516 20 15.13" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M16 3.13C16.8604 3.35031 17.623 3.85071 18.1676 4.55232C18.7122 5.25392 19.0078 6.11683 19.0078 7.005C19.0078 7.89318 18.7122 8.75608 18.1676 9.45769C17.623 10.1593 16.8604 10.6597 16 10.88" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.totalUsers }}</div>
          <div class="stat-label">RAM用户数</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon running">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M22 11.08V12C21.9988 14.1564 21.3005 16.2547 20.0093 17.9818C18.7182 19.709 16.9033 20.9725 14.8354 21.5839C12.7674 22.1953 10.5573 22.1219 8.53447 21.3746C6.51168 20.6273 4.78465 19.2461 3.61096 17.4371C2.43727 15.628 1.87979 13.4881 2.02168 11.3363C2.16356 9.18455 2.99721 7.13631 4.39828 5.49706C5.79935 3.85781 7.69279 2.71537 9.79619 2.24013C11.8996 1.7649 14.1003 1.98232 16.07 2.85999" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M22 4L12 14.01L9 11.01" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.activeUsers }}</div>
          <div class="stat-label">活跃用户</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon warning">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 22C17.5228 22 22 17.5228 22 12C22 6.47715 17.5228 2 12 2C6.47715 2 6.47715 2 12C2 17.5228 6.47715 22 12 22Z" stroke="currentColor" stroke-width="2"/>
            <path d="M12 6V12L16 14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.totalRoles }}</div>
          <div class="stat-label">角色数量</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon danger">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <rect x="3" y="11" width="18" height="11" rx="2" ry="2" stroke="currentColor" stroke-width="2"/>
            <path d="M7 11V7C7 5.67392 7.52678 4.40215 8.46447 3.46447C9.40215 2.52678 10.6739 2 12 2C13.3261 2 14.5979 2.52678 15.5355 3.46447C16.4732 4.40215 17 5.67392 17 7V11" stroke="currentColor" stroke-width="2"/>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.policyCount }}</div>
          <div class="stat-label">权限策略</div>
        </div>
      </div>
    </div>

    <div class="action-bar">
      <div class="left-actions">
        <button class="action-btn primary" @click="handleCreateUser">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <line x1="12" y1="5" x2="12" y2="19" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <line x1="5" y1="12" x2="19" y2="12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
          创建用户
        </button>
        <button class="action-btn" @click="handleCreateRole">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M16 21V19C16 17.9391 15.5786 16.9217 14.8284 16.1716C14.0783 15.4214 13.0609 15 12 15H5C3.93913 15 2.92172 15.4214 2.17157 16.1716C1.42143 16.9217 1 17.9391 1 19V21" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <circle cx="8.5" cy="7" r="4" stroke="currentColor" stroke-width="2"/>
            <line x1="20" y1="8" x2="20" y2="14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <line x1="23" y1="11" x2="17" y2="11" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
          创建角色
        </button>
        <button class="action-btn" @click="handleRefresh">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M23 4V10H17" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M1 20V14H7" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M3.51 9.00001C4.01717 7.56679 4.87913 6.28542 6.01547 5.27543 7.1518 4.26545 8.52547 3.55977 10.0083 3.22427 11.4911 2.88877 13.034 2.93436 14.495 3.35679 15.9556 3.77922 17.2853 4.56473 18.36 5.64001L23 10M1 14L5.64 18.36(6.71475 19.4353 8.04437 20.2208 9.50481 20.6432 10.965 21.0657 12.508 21.1113 13.9917 20.775 15.4745 20.4403 16.8482 19.7146 17.9845 18.7246(19.120 17.7146 19.982 16.433 20.49 15" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          刷新
        </button>
      </div>
      <div class="right-actions">
        <el-select 
          v-model="statusFilter" 
          placeholder="状态筛选" 
          class="filter-select"
          clearable
        >
          <el-option label="全部状态" value="" />
          <el-option label="活跃" value="Active" />
          <el-option label="未激活" value="Inactive" />
        </el-select>
      </div>
    </div>

    <div class="table-container">
      <table class="data-table">
        <thead>
          <tr>
            <th class="checkbox-col">
              <input type="checkbox" v-model="selectAll" @change="handleSelectAll" />
            </th>
            <th>用户名</th>
            <th>显示名称</th>
            <th>状态</th>
            <th>所属组</th>
            <th>权限策略</th>
            <th>最后登录</th>
            <th>创建时间</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="user in filteredUsers" :key="user.userName">
            <td class="checkbox-col">
              <input type="checkbox" v-model="selectedUsers" :value="user.userName" />
            </td>
            <td class="id-col">{{ user.userName }}</td>
            <td>
              <div class="name-cell">
                <span>{{ user.displayName }}</span>
              </div>
            </td>
            <td>
              <span class="status-badge" :class="user.status === 'Active' ? 'active' : 'inactive'">
                <span class="status-dot"></span>
                {{ user.status === 'Active' ? '活跃' : '未激活' }}
              </span>
            </td>
            <td>{{ user.groups.join(', ') || '-' }}</td>
            <td>
              <span class="type-tag">{{ user.policies.length }} 个策略</span>
            </td>
            <td>{{ user.lastLogin || '-' }}</td>
            <td>{{ user.createDate }}</td>
            <td>
              <div class="action-buttons">
                <button class="icon-btn" title="详情" @click="handleDetail(user)">
                  <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
                    <line x1="12" y1="16" x2="12" y2="12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                    <circle cx="12" cy="8" r="1" fill="currentColor"/>
                  </svg>
                </button>
                <button class="icon-btn success" title="权限" @click="handlePermission(user)">
                  <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <rect x="3" y="11" width="18" height="11" rx="2" ry="2" stroke="currentColor" stroke-width="2"/>
                    <path d="M7 11V7C7 5.67392 7.52678 4.40215 8.46447 3.46447C9.40215 2.52678 10.6739 2 12 2C13.3261 2 14.5979 2.52678 15.5355 3.46447C16.4732 4.40215 17 5.67392 17 7V11" stroke="currentColor" stroke-width="2"/>
                  </svg>
                </button>
                <button class="icon-btn warning" title="重置密码" @click="handleResetPassword(user)">
                  <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <rect x="3" y="11" width="18" height="11" rx="2" ry="2" stroke="currentColor" stroke-width="2"/>
                    <path d="M7 11V7C7 5.67392 7.52678 4.40215 8.46447 3.46447C9.40215 2.52678 10.6739 2 12 2C13.3261 2 14.5979 2.52678 15.5355 3.46447C16.4732 4.40215 17 5.67392 17 7V11" stroke="currentColor" stroke-width="2"/>
                  </svg>
                </button>
                <button class="icon-btn danger" title="删除" @click="handleDelete(user)">
                  <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M3 6H5H21" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    <path d="M8 6V4C8 3.46957 8.21071 2.96086 8.58579 2.58579C8.96086 2.21071 9.46957 2 10 2H14C14.5304 2 15.0391 2.21071 15.4142 2.58579(15.7893 2.96086 16 3.46957 16 4V6M19 6V20C19 20.5304 18.7893 21.0391 18.4142 21.4142(18.0391 21.7893 17.5304 22 17 22H7C6.46957 22 5.96086 21.7893 5.58579 21.4142(5.21071 21.0391 5 20.5304 5 20V6H19Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  </svg>
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>

      <div v-if="filteredUsers.length === 0" class="empty-state">
        <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M17 21V19C17 17.9391 16.5786 16.9217 15.8284 16.1716C15.0783 15.4214 14.0609 15 13 15H5C3.93913 15 2.92172 15.4214 2.17157 16.1716C1.42143 16.9217 1 17.9391 1 19V21" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          <circle cx="9" cy="7" r="4" stroke="currentColor" stroke-width="2"/>
        </svg>
        <p>暂无RAM用户数据</p>
      </div>
    </div>

    <div class="pagination">
      <span class="pagination-info">共 {{ filteredUsers.length }} 条记录</span>
      <div class="pagination-controls">
        <button class="page-btn" :disabled="currentPage === 1" @click="currentPage--">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M15 18L9 12L15 6" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </button>
        <span class="page-number">{{ currentPage }} / {{ totalPages }}</span>
        <button class="page-btn" :disabled="currentPage === totalPages" @click="currentPage++">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M9 18L15 12L9 6" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import '../../styles/common.css'
import { globalSearch } from '../../store'

const searchText = ref('')
const statusFilter = ref('')
const selectAll = ref(false)
const selectedUsers = ref([])
const currentPage = ref(1)
const pageSize = ref(10)

const stats = ref({
  totalUsers: 12,
  activeUsers: 8,
  totalRoles: 5,
  policyCount: 15
})

const ramUsers = ref([
  {
    userName: 'ops-admin',
    displayName: '运维管理员',
    status: 'Active',
    groups: ['AdminGroup'],
    policies: ['AdministratorAccess'],
    lastLogin: '2024-03-15 10:30',
    createDate: '2024-01-01'
  },
  {
    userName: 'ops-developer',
    displayName: '开发工程师',
    status: 'Active',
    groups: ['DevGroup'],
    policies: ['ECSReadOnlyAccess', 'RDSReadOnlyAccess'],
    lastLogin: '2024-03-14 16:45',
    createDate: '2024-01-15'
  },
  {
    userName: 'ops-monitor',
    displayName: '监控专员',
    status: 'Active',
    groups: ['MonitorGroup'],
    policies: ['CloudMonitorFullAccess'],
    lastLogin: '2024-03-15 09:20',
    createDate: '2024-02-01'
  },
  {
    userName: 'ops-db',
    displayName: '数据库管理员',
    status: 'Active',
    groups: ['DBAGroup'],
    policies: ['RDSFullAccess', 'OSSReadOnlyAccess'],
    lastLogin: '2024-03-13 14:30',
    createDate: '2024-02-10'
  },
  {
    userName: 'test-user',
    displayName: '测试用户',
    status: 'Inactive',
    groups: [],
    policies: ['ECSReadOnlyAccess'],
    lastLogin: '-',
    createDate: '2024-03-01'
  }
])

const filteredUsers = computed(() => {
  let result = ramUsers.value
  
  if (globalSearch.value) {
    const search = globalSearch.value.toLowerCase()
    result = result.filter(item => 
      item.userName.toLowerCase().includes(search) ||
      item.displayName.toLowerCase().includes(search) ||
      (item.groups && item.groups.some(group => group.toLowerCase().includes(search))) ||
      (item.policies && item.policies.some(policy => policy.toLowerCase().includes(search)))
    )
  }
  
  if (statusFilter.value) {
    result = result.filter(item => item.status === statusFilter.value)
  }
  
  return result
})

const totalPages = computed(() => Math.ceil(filteredUsers.value.length / pageSize.value))

const handleSelectAll = () => {
  if (selectAll.value) {
    selectedUsers.value = filteredUsers.value.map(item => item.userName)
  } else {
    selectedUsers.value = []
  }
}

const handleCreateUser = () => {
  ElMessage.info('创建RAM用户功能开发中...')
}

const handleCreateRole = () => {
  ElMessage.info('创建RAM角色功能开发中...')
}

const handleRefresh = () => {
  ElMessage.success('数据已刷新')
}

const handleDetail = (user) => {
  ElMessage.info(`查看用户 ${user.displayName} 详情`)
}

const handlePermission = (user) => {
  ElMessage.info(`设置用户 ${user.displayName} 权限`)
}

const handleResetPassword = (user) => {
  ElMessage.success(`已重置用户 ${user.displayName} 的密码`)
}

const handleDelete = (user) => {
  ElMessage.warning(`确认删除用户 ${user.displayName}?`)
}
</script>

<style scoped>
.ram-view {
}
</style>
