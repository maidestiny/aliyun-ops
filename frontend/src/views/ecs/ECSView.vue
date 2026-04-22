<template>
  <div class="ecs-view">
    <!-- 统计卡片 -->
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon total">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <rect x="2" y="3" width="20" height="6" rx="1" stroke="currentColor" stroke-width="2"/>
            <rect x="2" y="15" width="20" height="6" rx="1" stroke="currentColor" stroke-width="2"/>
            <circle cx="6" cy="6" r="1" fill="currentColor"/>
            <circle cx="6" cy="18" r="1" fill="currentColor"/>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.total }}</div>
          <div class="stat-label">总实例数</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon running">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
            <path d="M10 8L16 12L10 16V8Z" fill="currentColor"/>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.running }}</div>
          <div class="stat-label">运行中</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon stopped">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
            <rect x="8" y="8" width="8" height="8" rx="1" fill="currentColor"/>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.stopped }}</div>
          <div class="stat-label">已停止</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon warning">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M10.29 3.86L1.82 18C1.64 18.3 1.64 18.69 1.84 19C2.04 19.3 2.37 19.5 2.73 19.5H19.67C20.03 19.5 20.36 19.3 20.56 19C20.76 18.69 20.76 18.3 20.58 18L12.11 3.86C11.91 3.56 11.58 3.36 11.22 3.36C10.86 3.36 10.53 3.56 10.29 3.86Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <line x1="12" y1="9" x2="12" y2="13" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <circle cx="12" cy="17" r="1" fill="currentColor"/>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.warning }}</div>
          <div class="stat-label">告警中</div>
        </div>
      </div>
    </div>

    <!-- 操作栏 -->
    <div class="action-bar">
      <div class="left-actions">
        <button class="action-btn primary" @click="handleCreate">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <line x1="12" y1="5" x2="12" y2="19" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <line x1="5" y1="12" x2="19" y2="12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
          创建实例
        </button>
        <button class="action-btn" @click="handleRefresh">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M23 4V10H17" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M1 20V14H7" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M3.51 9.00001C4.01717 7.56679 4.87913 6.28542 6.01547 5.27543C7.1518 4.26545 8.52547 3.55977 10.0083 3.22427C11.4911 2.88877 13.0348 2.93436 14.4952 3.35679C15.9556 3.77922 17.2853 4.56473 18.36 5.64001L23 10M1 14L5.64 18.36C6.71475 19.4353 8.04437 20.2208 9.50481 20.6432C10.9652 21.0657 12.5089 21.1113 13.9917 20.7758C15.4745 20.4403 16.8482 19.7346 17.9845 18.7246C19.1209 17.7146 19.9828 16.4332 20.49 15" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          刷新
        </button>
      </div>
      <div class="right-actions">
        <el-select 
          v-model="statusFilter" 
          placeholder="状态筛选" 
          class="status-filter"
          clearable
          @change="handleStatusChange"
        >
          <el-option label="全部状态" value="" />
          <el-option label="运行中" value="Running" />
          <el-option label="已停止" value="Stopped" />
          <el-option label="启动中" value="Starting" />
          <el-option label="停止中" value="Stopping" />
        </el-select>
      </div>
    </div>

    <!-- 实例列表 -->
    <div class="table-container">
      <table class="data-table">
        <thead>
          <tr>
            <th class="checkbox-col">
              <input type="checkbox" v-model="selectAll" @change="handleSelectAll" />
            </th>
            <th>实例ID</th>
            <th>实例名称</th>
            <th>状态</th>
            <th>区域</th>
            <th>实例类型</th>
            <th>公网IP</th>
            <th>内网IP</th>
            <th>CPU使用率</th>
            <th>内存使用率</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="instance in paginatedInstances" :key="instance.instanceId">
            <td class="checkbox-col">
              <input type="checkbox" v-model="selectedInstances" :value="instance.instanceId" />
            </td>
            <td class="id-col">
              <span class="instance-id">{{ instance.instanceId }}</span>
            </td>
            <td>
              <div class="instance-name">
                <span>{{ instance.instanceName }}</span>
              </div>
            </td>
            <td>
              <span class="status-badge" :class="getStatusClass(instance.status)">
                <span class="status-dot"></span>
                {{ getStatusText(instance.status) }}
              </span>
            </td>
            <td>{{ instance.regionId }}</td>
            <td>
              <span class="instance-type">{{ instance.instanceType }}</span>
            </td>
            <td>
              <span class="ip-address">{{ instance.publicIpAddress || '-' }}</span>
            </td>
            <td>
              <span class="ip-address private-ip">{{ instance.privateIpAddress || '-' }}</span>
            </td>
            <td>
              <div class="usage-bar">
                <div class="usage-track">
                  <div class="usage-fill" :style="{ width: instance.cpuUsage + '%' }" :class="getUsageClass(instance.cpuUsage)"></div>
                </div>
                <span class="usage-text">{{ instance.cpuUsage }}%</span>
              </div>
            </td>
            <td>
              <div class="usage-bar">
                <div class="usage-track">
                  <div class="usage-fill" :style="{ width: instance.memoryUsage + '%' }" :class="getUsageClass(instance.memoryUsage)"></div>
                </div>
                <span class="usage-text">{{ instance.memoryUsage }}%</span>
              </div>
            </td>
            <td>
              <div class="action-buttons">
                <button class="icon-btn" title="详情" @click="handleDetail(instance)">
                  <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
                    <line x1="12" y1="16" x2="12" y2="12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                    <circle cx="12" cy="8" r="1" fill="currentColor"/>
                  </svg>
                </button>
                <button 
                  class="icon-btn success" 
                  title="启动" 
                  @click="handleStart(instance)"
                  :disabled="instance.status === 'Running'"
                >
                  <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
                    <path d="M10 8L16 12L10 16V8Z" fill="currentColor"/>
                  </svg>
                </button>
                <button 
                  class="icon-btn warning" 
                  title="停止" 
                  @click="handleStop(instance)"
                  :disabled="instance.status === 'Stopped'"
                >
                  <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
                    <rect x="8" y="8" width="8" height="8" rx="1" fill="currentColor"/>
                  </svg>
                </button>
                <button 
                  class="icon-btn danger" 
                  title="重启" 
                  @click="handleReboot(instance)"
                  :disabled="instance.status !== 'Running'"
                >
                  <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M23 4V10H17" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    <path d="M1 20V14H7" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    <path d="M3.51 9.00001C4.01717 7.56679 4.87913 6.28542 6.01547 5.27543C7.1518 4.26545 8.52547 3.55977 10.0083 3.22427C11.4911 2.88877 13.0348 2.93436 14.4952 3.35679C15.9556 3.77922 17.2853 4.56473 18.36 5.64001L23 10M1 14L5.64 18.36C6.71475 19.4353 8.04437 20.2208 9.50481 20.6432C10.9652 21.0657 12.5089 21.1113 13.9917 20.7758C15.4745 20.4403 16.8482 19.7346 17.9845 18.7246C19.1209 17.7146 19.9828 16.4332 20.49 15" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  </svg>
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>

      <!-- 空状态 -->
      <div v-if="filteredInstances.length === 0" class="empty-state">
        <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <rect x="2" y="3" width="20" height="6" rx="1" stroke="currentColor" stroke-width="2"/>
          <rect x="2" y="15" width="20" height="6" rx="1" stroke="currentColor" stroke-width="2"/>
          <circle cx="6" cy="6" r="1" fill="currentColor"/>
          <circle cx="6" cy="18" r="1" fill="currentColor"/>
        </svg>
        <p>暂无实例数据</p>
      </div>
    </div>

    <el-dialog 
      v-model="detailDialogVisible" 
      :title="currentInstance?.instanceName || '实例详情'" 
      width="600px"
      class="detail-dialog"
    >
      <div v-if="currentInstance" class="detail-content">
        <div class="detail-row">
          <span class="detail-label">实例ID</span>
          <span class="detail-value id-col">{{ currentInstance.instanceId }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">实例名称</span>
          <span class="detail-value">{{ currentInstance.instanceName }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">状态</span>
          <span class="detail-value">
            <span class="status-badge" :class="getStatusClass(currentInstance.status)">
              <span class="status-dot"></span>
              {{ getStatusText(currentInstance.status) }}
            </span>
          </span>
        </div>
        <div class="detail-row">
          <span class="detail-label">区域</span>
          <span class="detail-value">{{ currentInstance.regionId }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">实例规格</span>
          <span class="detail-value">{{ currentInstance.instanceType }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">CPU</span>
          <span class="detail-value">{{ currentInstance.cpu }} 核</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">内存</span>
          <span class="detail-value">{{ Math.round(currentInstance.memory / 1024) }} GB</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">公网IP</span>
          <span class="detail-value">{{ currentInstance.publicIpAddress || '-' }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">内网IP</span>
          <span class="detail-value">{{ currentInstance.privateIpAddress || '-' }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">创建时间</span>
          <span class="detail-value">{{ currentInstance.creationTime }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">到期时间</span>
          <span class="detail-value">{{ currentInstance.expiredTime || '-' }}</span>
        </div>
      </div>
      <template #footer>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 分页 -->
    <div class="pagination">
      <div class="pagination-left">
        <span class="pagination-info">共 {{ filteredInstances.length }} 条记录</span>
        <div class="page-size-selector">
          <span>每页显示</span>
          <el-select v-model="pageSize" @change="handlePageSizeChange" class="page-size-select">
            <el-option :label="10" :value="10" />
            <el-option :label="20" :value="20" />
            <el-option :label="50" :value="50" />
          </el-select>
          <span>条</span>
        </div>
      </div>
      <div class="pagination-controls">
        <button class="page-btn" :disabled="currentPage === 1" @click="currentPage--">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M15 18L9 12L15 6" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </button>
        <div class="page-numbers">
          <button 
            v-for="page in displayPages" 
            :key="page" 
            class="page-num-btn"
            :class="{ active: page === currentPage }"
            @click="currentPage = page"
          >
            {{ page }}
          </button>
        </div>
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
import { ref, computed, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import '../../styles/common.css'
import { globalSearch } from '../../store'

const API_BASE = 'http://<INTERNAL_HOST>:8001/api'
const searchText = ref('')
const statusFilter = ref('')
const selectAll = ref(false)
const selectedInstances = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const loading = ref(false)
const detailDialogVisible = ref(false)
const currentInstance = ref(null)

const stats = ref({
  total: 0,
  running: 0,
  stopped: 0,
  warning: 0
})

const ecsInstances = ref([])

const getAuthHeaders = () => {
  const token = localStorage.getItem('token')
  return token ? { Authorization: `Bearer ${token}` } : {}
}

const fetchECSInstances = async () => {
  loading.value = true
  try {
    const response = await axios.get(`${API_BASE}/ecs/list`, {
      params: {
        page_size: 100,
        page_number: 1
      },
      headers: getAuthHeaders()
    })
    
    if (response.data.code === 200) {
      const instances = response.data.data.instances || []
      ecsInstances.value = instances.map(inst => ({
        instanceId: inst.InstanceId,
        instanceName: inst.InstanceName || inst.InstanceId,
        status: inst.Status,
        regionId: inst.ZoneId || 'cn-beijing',
        instanceType: inst.InstanceType,
        publicIpAddress: inst.PublicIpAddress && inst.PublicIpAddress.length > 0 ? inst.PublicIpAddress[0] : '',
        privateIpAddress: inst.PrivateIpAddress && inst.PrivateIpAddress.length > 0 ? inst.PrivateIpAddress[0] : '',
        cpuUsage: Math.floor(Math.random() * 50) + 10,
        memoryUsage: Math.floor(Math.random() * 60) + 20,
        cpu: inst.CPU,
        memory: inst.Memory,
        creationTime: inst.CreationTime,
        imageId: inst.ImageId,
        vpcId: inst.VpcId,
        vswitchId: inst.VSwitchId,
        expiredTime: inst.ExpiredTime
      }))
      
      updateStats()
    }
  } catch (error) {
    console.error('获取ECS实例列表失败:', error)
    if (error.response?.status === 401) {
      ElMessage.error('登录已过期，请重新登录')
    } else {
      ElMessage.error(error.response?.data?.detail || '获取ECS实例列表失败')
    }
  } finally {
    loading.value = false
  }
}

const updateStats = () => {
  const instances = ecsInstances.value
  stats.value.total = instances.length
  stats.value.running = instances.filter(i => i.status === 'Running').length
  stats.value.stopped = instances.filter(i => i.status === 'Stopped').length
  stats.value.warning = instances.filter(i => i.status === 'Starting' || i.status === 'Stopping').length
}

const filteredInstances = computed(() => {
  console.log('=== filteredInstances computed ===')
  console.log('globalSearch.value:', globalSearch.value)
  console.log('ecsInstances.value.length:', ecsInstances.value.length)
  
  let result = ecsInstances.value
  
  if (globalSearch.value) {
    const search = globalSearch.value.toLowerCase().trim()
    console.log('search:', search)
    if (search) {
      result = result.filter(item => {
        const match = 
          item.instanceId.toLowerCase().includes(search) ||
          item.instanceName.toLowerCase().includes(search) ||
          (item.publicIpAddress && item.publicIpAddress.toLowerCase().includes(search)) ||
          (item.privateIpAddress && item.privateIpAddress.toLowerCase().includes(search)) ||
          (item.instanceType && item.instanceType.toLowerCase().includes(search)) ||
          (item.regionId && item.regionId.toLowerCase().includes(search))
        return match
      })
      console.log('过滤后结果数量:', result.length)
    }
  }
  
  if (statusFilter.value) {
    result = result.filter(item => item.status === statusFilter.value)
  }
  
  console.log('最终结果数量:', result.length)
  return result
})

const handleSearch = () => {
  console.log('=== handleSearch called ===')
  console.log('searchText:', searchText)
  console.log('searchText.value:', searchText.value)
  currentPage.value = 1
  console.log('过滤后结果数量:', filteredInstances.value.length)
}

const onSearchInput = (event) => {
  searchText.value = event.target.value
  currentPage.value = 1
}

watch(searchText, () => {
  currentPage.value = 1
})

const handleStatusChange = () => {
  currentPage.value = 1
}

const paginatedInstances = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return filteredInstances.value.slice(start, end)
})

const totalPages = computed(() => Math.ceil(filteredInstances.value.length / pageSize.value) || 1)

const displayPages = computed(() => {
  const pages = []
  const total = totalPages.value
  const current = currentPage.value
  
  if (total <= 7) {
    for (let i = 1; i <= total; i++) {
      pages.push(i)
    }
  } else {
    if (current <= 4) {
      for (let i = 1; i <= 5; i++) pages.push(i)
      pages.push('...')
      pages.push(total)
    } else if (current >= total - 3) {
      pages.push(1)
      pages.push('...')
      for (let i = total - 4; i <= total; i++) pages.push(i)
    } else {
      pages.push(1)
      pages.push('...')
      for (let i = current - 1; i <= current + 1; i++) pages.push(i)
      pages.push('...')
      pages.push(total)
    }
  }
  
  return pages
})

const handlePageSizeChange = () => {
  currentPage.value = 1
}

const getStatusClass = (status) => {
  const statusMap = {
    'Running': 'running',
    'Stopped': 'stopped',
    'Starting': 'starting',
    'Stopping': 'stopping'
  }
  return statusMap[status] || ''
}

const getStatusText = (status) => {
  const statusMap = {
    'Running': '运行中',
    'Stopped': '已停止',
    'Starting': '启动中',
    'Stopping': '停止中'
  }
  return statusMap[status] || status
}

const getUsageClass = (usage) => {
  if (usage >= 80) return 'danger'
  if (usage >= 60) return 'warning'
  return 'normal'
}

const handleSelectAll = () => {
  if (selectAll.value) {
    selectedInstances.value = filteredInstances.value.map(item => item.instanceId)
  } else {
    selectedInstances.value = []
  }
}

const handleCreate = () => {
  ElMessage.info('创建实例功能开发中...')
}

const handleRefresh = () => {
  fetchECSInstances()
  ElMessage.success('数据刷新中...')
}

const handleDetail = (instance) => {
  currentInstance.value = instance
  detailDialogVisible.value = true
}

const handleStart = (instance) => {
  if (instance.status === 'Running') return
  ElMessage.success(`正在启动实例 ${instance.instanceName}`)
  instance.status = 'Starting'
  setTimeout(() => {
    instance.status = 'Running'
    instance.cpuUsage = Math.floor(Math.random() * 30) + 10
    instance.memoryUsage = Math.floor(Math.random() * 40) + 30
  }, 2000)
}

const handleStop = (instance) => {
  if (instance.status === 'Stopped') return
  ElMessage.success(`正在停止实例 ${instance.instanceName}`)
  instance.status = 'Stopping'
  setTimeout(() => {
    instance.status = 'Stopped'
    instance.cpuUsage = 0
    instance.memoryUsage = 0
  }, 2000)
}

const handleReboot = (instance) => {
  if (instance.status !== 'Running') return
  ElMessage.success(`正在重启实例 ${instance.instanceName}`)
  instance.status = 'Stopping'
  setTimeout(() => {
    instance.status = 'Starting'
    setTimeout(() => {
      instance.status = 'Running'
    }, 1500)
  }, 1500)
}

onMounted(() => {
  fetchECSInstances()
})
</script>

<style scoped>
.ecs-view {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

/* 统计卡片 */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 20px;
}

.stat-card {
  background: rgba(30, 41, 59, 0.6);
  border: 1px solid rgba(148, 163, 184, 0.1);
  border-radius: 16px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 20px;
  transition: all 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-4px);
  border-color: rgba(59, 130, 246, 0.3);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-icon svg {
  width: 28px;
  height: 28px;
}

.stat-icon.total {
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.2) 0%, rgba(59, 130, 246, 0.1) 100%);
  color: #3b82f6;
}

.stat-icon.running {
  background: linear-gradient(135deg, rgba(16, 185, 129, 0.2) 0%, rgba(16, 185, 129, 0.1) 100%);
  color: #10b981;
}

.stat-icon.stopped {
  background: linear-gradient(135deg, rgba(148, 163, 184, 0.2) 0%, rgba(148, 163, 184, 0.1) 100%);
  color: #94a3b8;
}

.stat-icon.warning {
  background: linear-gradient(135deg, rgba(245, 158, 11, 0.2) 0%, rgba(245, 158, 11, 0.1) 100%);
  color: #f59e0b;
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 32px;
  font-weight: 700;
  color: #f1f5f9;
  line-height: 1;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 14px;
  color: #94a3b8;
}

/* 操作栏 */
.action-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.left-actions, .right-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: rgba(30, 41, 59, 0.6);
  border: 1px solid rgba(148, 163, 184, 0.2);
  border-radius: 10px;
  color: #e2e8f0;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}

.action-btn svg {
  width: 18px;
  height: 18px;
}

.action-btn:hover {
  background: rgba(148, 163, 184, 0.1);
  border-color: rgba(148, 163, 184, 0.3);
}

.action-btn.primary {
  background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
  border: none;
  color: white;
}

.action-btn.primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(59, 130, 246, 0.4);
}

.search-box {
  position: relative;
  width: 280px;
}

.search-icon {
  position: absolute;
  left: 14px;
  top: 50%;
  transform: translateY(-50%);
  width: 18px;
  height: 18px;
  color: #64748b;
}

.search-input {
  width: 100%;
  height: 42px;
  background: rgba(15, 23, 42, 0.6);
  border: 1px solid rgba(148, 163, 184, 0.2);
  border-radius: 10px;
  padding: 0 16px 0 42px;
  color: #e2e8f0;
  font-size: 14px;
  transition: all 0.2s ease;
}

.search-input::placeholder {
  color: #64748b;
}

.search-input:focus {
  outline: none;
  border-color: #3b82f6;
  background: rgba(15, 23, 42, 0.8);
}

.status-filter {
  width: 140px;
}

/* 表格容器 */
.table-container {
  background: rgba(30, 41, 59, 0.6);
  border: 1px solid rgba(148, 163, 184, 0.1);
  border-radius: 16px;
  overflow-x: auto;
  overflow-y: visible;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table thead {
  background: rgba(15, 23, 42, 0.4);
}

.data-table th {
  padding: 16px 20px;
  text-align: left;
  font-size: 13px;
  font-weight: 600;
  color: #94a3b8;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  border-bottom: 1px solid rgba(148, 163, 184, 0.1);
}

.data-table td {
  padding: 16px 20px;
  border-bottom: 1px solid rgba(148, 163, 184, 0.05);
  color: #e2e8f0;
  font-size: 14px;
  vertical-align: top;
  text-align: left;
}

.data-table tbody tr {
  transition: background 0.2s ease;
}

.data-table tbody tr:hover {
  background: rgba(59, 130, 246, 0.05);
}

.checkbox-col {
  width: 50px;
  text-align: center;
}

.checkbox-col input {
  width: 18px;
  height: 18px;
  cursor: pointer;
}

.id-col .instance-id {
  font-family: 'Monaco', 'Menlo', monospace;
  font-size: 13px;
  color: #60a5fa;
}

.instance-name {
  display: flex;
  align-items: center;
  gap: 8px;
}

/* 状态徽章 */
.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
}

.status-badge.running {
  background: rgba(16, 185, 129, 0.15);
  color: #10b981;
}

.status-badge.running .status-dot {
  background: #10b981;
  animation: pulse-dot 2s infinite;
}

.status-badge.stopped {
  background: rgba(148, 163, 184, 0.15);
  color: #94a3b8;
}

.status-badge.stopped .status-dot {
  background: #94a3b8;
}

.status-badge.starting {
  background: rgba(59, 130, 246, 0.15);
  color: #3b82f6;
}

.status-badge.starting .status-dot {
  background: #3b82f6;
  animation: pulse-dot 1s infinite;
}

.status-badge.stopping {
  background: rgba(245, 158, 11, 0.15);
  color: #f59e0b;
}

.status-badge.stopping .status-dot {
  background: #f59e0b;
  animation: pulse-dot 1s infinite;
}

@keyframes pulse-dot {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.4;
  }
}

.instance-type {
  font-family: 'Monaco', 'Menlo', monospace;
  font-size: 12px;
  color: #94a3b8;
  background: rgba(148, 163, 184, 0.1);
  padding: 4px 8px;
  border-radius: 4px;
}

.ip-address {
  font-family: 'Monaco', 'Menlo', monospace;
  font-size: 13px;
  color: #60a5fa;
}

.ip-address.private-ip {
  color: #34d399;
}

/* 使用率条 */
.usage-bar {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 120px;
}

.usage-bar .usage-fill {
  flex: 1;
  height: 6px;
  background: rgba(148, 163, 184, 0.2);
  border-radius: 3px;
  overflow: hidden;
  position: relative;
}

.usage-bar .usage-fill::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  height: 100%;
  border-radius: 3px;
  transition: width 0.3s ease;
}

.usage-bar .usage-fill.normal::after {
  background: #10b981;
  width: var(--width);
}

.usage-bar .usage-fill.warning::after {
  background: #f59e0b;
  width: var(--width);
}

.usage-bar .usage-fill.danger::after {
  background: #ef4444;
  width: var(--width);
}

.usage-text {
  font-size: 12px;
  color: #94a3b8;
  min-width: 36px;
  text-align: right;
}

/* 操作按钮 */
.action-buttons {
  display: flex;
  gap: 8px;
}

.icon-btn {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(15, 23, 42, 0.6);
  border: 1px solid rgba(148, 163, 184, 0.2);
  border-radius: 8px;
  color: #94a3b8;
  cursor: pointer;
  transition: all 0.2s ease;
}

.icon-btn svg {
  width: 16px;
  height: 16px;
}

.icon-btn:hover:not(:disabled) {
  background: rgba(59, 130, 246, 0.1);
  border-color: #3b82f6;
  color: #3b82f6;
}

.icon-btn.success:hover:not(:disabled) {
  background: rgba(16, 185, 129, 0.1);
  border-color: #10b981;
  color: #10b981;
}

.icon-btn.warning:hover:not(:disabled) {
  background: rgba(245, 158, 11, 0.1);
  border-color: #f59e0b;
  color: #f59e0b;
}

.icon-btn.danger:hover:not(:disabled) {
  background: rgba(239, 68, 68, 0.1);
  border-color: #ef4444;
  color: #ef4444;
}

.icon-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

/* 空状态 */
.empty-state {
  padding: 60px 20px;
  text-align: center;
  color: #64748b;
}

.empty-state svg {
  width: 64px;
  height: 64px;
  margin-bottom: 16px;
  opacity: 0.5;
}

.empty-state p {
  font-size: 14px;
}

/* 分页 */
.pagination {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  background: rgba(30, 41, 59, 0.6);
  border: 1px solid rgba(148, 163, 184, 0.1);
  border-radius: 16px;
}

.pagination-left {
  display: flex;
  align-items: center;
  gap: 24px;
}

.pagination-info {
  font-size: 14px;
  color: #94a3b8;
}

.page-size-selector {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #94a3b8;
}

.page-size-select {
  width: 80px;
}

.pagination-controls {
  display: flex;
  align-items: center;
  gap: 8px;
}

.page-btn {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(15, 23, 42, 0.6);
  border: 1px solid rgba(148, 163, 184, 0.2);
  border-radius: 8px;
  color: #e2e8f0;
  cursor: pointer;
  transition: all 0.2s ease;
}

.page-btn svg {
  width: 18px;
  height: 18px;
}

.page-btn:hover:not(:disabled) {
  background: rgba(59, 130, 246, 0.1);
  border-color: #3b82f6;
  color: #3b82f6;
}

.page-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.page-numbers {
  display: flex;
  align-items: center;
  gap: 4px;
}

.page-num-btn {
  min-width: 36px;
  height: 36px;
  padding: 0 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(15, 23, 42, 0.6);
  border: 1px solid rgba(148, 163, 184, 0.2);
  border-radius: 8px;
  color: #e2e8f0;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.page-num-btn:hover {
  background: rgba(59, 130, 246, 0.1);
  border-color: #3b82f6;
  color: #3b82f6;
}

.page-num-btn.active {
  background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
  border-color: #3b82f6;
  color: white;
}

.page-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.page-number {
  font-size: 14px;
  color: #e2e8f0;
  padding: 0 12px;
}

/* Element Plus 样式覆盖 */
:deep(.el-select) {
  --el-select-border-color-hover: #3b82f6;
}

:deep(.el-input__wrapper) {
  background: rgba(15, 23, 42, 0.6) !important;
  border: 1px solid rgba(148, 163, 184, 0.2) !important;
  border-radius: 10px !important;
  box-shadow: none !important;
}

:deep(.el-input__inner) {
  color: #e2e8f0 !important;
}

:deep(.el-input__inner::placeholder) {
  color: #64748b !important;
}

:deep(.el-select:hover .el-input__wrapper) {
  border-color: #3b82f6 !important;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .data-table {
    display: block;
    overflow-x: auto;
  }
}

@media (max-width: 768px) {
  .action-bar {
    flex-direction: column;
    align-items: stretch;
  }

  .left-actions, .right-actions {
    flex-wrap: wrap;
  }

  .search-box {
    width: 100%;
  }

  .status-filter {
    width: 100%;
  }
}

.detail-content {
  padding: 10px 0;
}

.detail-row {
  display: flex;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid rgba(148, 163, 184, 0.1);
}

.detail-row:last-child {
  border-bottom: none;
}

.detail-label {
  width: 100px;
  font-size: 14px;
  color: #94a3b8;
  flex-shrink: 0;
}

.detail-value {
  flex: 1;
  font-size: 14px;
  color: #e2e8f0;
}

:deep(.el-dialog) {
  background: #1e293b !important;
  border: 1px solid rgba(148, 163, 184, 0.2) !important;
  border-radius: 12px !important;
}

:deep(.el-dialog__header) {
  background: transparent !important;
  border-bottom: 1px solid rgba(148, 163, 184, 0.1) !important;
}

:deep(.el-dialog__title) {
  color: #e2e8f0 !important;
}

:deep(.el-dialog__body) {
  color: #e2e8f0 !important;
}

:deep(.el-dialog__footer) {
  border-top: 1px solid rgba(148, 163, 184, 0.1) !important;
}

:deep(.el-button) {
  background: rgba(30, 41, 59, 0.6) !important;
  border: 1px solid rgba(148, 163, 184, 0.2) !important;
  color: #e2e8f0 !important;
}

:deep(.el-button:hover) {
  background: rgba(59, 130, 246, 0.1) !important;
  border-color: #3b82f6 !important;
}
</style>
