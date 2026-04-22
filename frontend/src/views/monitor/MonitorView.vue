<template>
  <div class="monitor-view page-view">
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon total">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M3 3V21H21" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M7 16L11 12L15 14L21 8" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <circle cx="21" cy="8" r="2" fill="currentColor"/>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.totalResources }}</div>
          <div class="stat-label">监控资源</div>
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
          <div class="stat-value">{{ stats.normalCount }}</div>
          <div class="stat-label">正常资源</div>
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
          <div class="stat-value">{{ stats.warningCount }}</div>
          <div class="stat-label">告警资源</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon danger">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
            <line x1="12" y1="8" x2="12" y2="12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <line x1="12" y1="16" x2="12.01" y2="16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.criticalCount }}</div>
          <div class="stat-label">严重告警</div>
        </div>
      </div>
    </div>

    <div class="action-bar">
      <div class="left-actions">
        <button class="action-btn primary" @click="handleCreateAlarm">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <line x1="12" y1="5" x2="12" y2="19" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <line x1="5" y1="12" x2="19" y2="12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
          创建告警规则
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
          v-model="typeFilter" 
          placeholder="资源类型" 
          class="filter-select"
          clearable
        >
          <el-option label="全部类型" value="" />
          <el-option label="ECS" value="ECS" />
          <el-option label="RDS" value="RDS" />
          <el-option label="OSS" value="OSS" />
        </el-select>
        <el-select 
          v-model="statusFilter" 
          placeholder="告警状态" 
          class="filter-select"
          clearable
        >
          <el-option label="全部状态" value="" />
          <el-option label="正常" value="normal" />
          <el-option label="告警" value="warning" />
          <el-option label="严重" value="critical" />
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
            <th>资源ID</th>
            <th>资源名称</th>
            <th>资源类型</th>
            <th>监控指标</th>
            <th>当前值</th>
            <th>阈值</th>
            <th>状态</th>
            <th>更新时间</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="metric in filteredMetrics" :key="metric.resourceId + metric.metricName">
            <td class="checkbox-col">
              <input type="checkbox" v-model="selectedMetrics" :value="metric.resourceId" />
            </td>
            <td class="id-col">{{ metric.resourceId }}</td>
            <td>
              <div class="name-cell">
                <span>{{ metric.resourceName }}</span>
              </div>
            </td>
            <td>
              <span class="type-tag">{{ metric.resourceType }}</span>
            </td>
            <td>{{ metric.metricName }}</td>
            <td>
              <div class="usage-bar">
                <div class="usage-fill" :style="{ width: Math.min(metric.value, 100) + '%' }" :class="getUsageClass(metric.value, metric.threshold)"></div>
                <span class="usage-text">{{ metric.value }}{{ metric.unit }}</span>
              </div>
            </td>
            <td>{{ metric.threshold }}{{ metric.unit }}</td>
            <td>
              <span class="status-badge" :class="getStatusClass(metric.status)">
                <span class="status-dot"></span>
                {{ getStatusText(metric.status) }}
              </span>
            </td>
            <td>{{ metric.timestamp }}</td>
            <td>
              <div class="action-buttons">
                <button class="icon-btn" title="详情" @click="handleDetail(metric)">
                  <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
                    <line x1="12" y1="16" x2="12" y2="12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                    <circle cx="12" cy="8" r="1" fill="currentColor"/>
                  </svg>
                </button>
                <button class="icon-btn success" title="历史" @click="handleHistory(metric)">
                  <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M3 3V21H21" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    <path d="M7 16L11 12L15 14L21 8" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  </svg>
                </button>
                <button class="icon-btn warning" title="设置" @click="handleSetting(metric)">
                  <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <circle cx="12" cy="12" r="3" stroke="currentColor" stroke-width="2"/>
                    <path d="M19.4 15C19.2669 15.3016 19.2272 15.6362 19.286 15.9606C19.3448 16.285 19.4995 16.5843 19.73 16.82L19.79 16.88C19.976 17.0657 20.1235 17.2863 20.2241 17.5291C20.3248 17.7719 20.3766 18.0322 20.3766 18.295C20.3766 18.5578 20.3248 18.8181 20.2241 19.0609C20.1235 19.3037 19.976 19.5243 19.79 19.71C19.6043 19.896 19.3837 20.0435 19.1409 20.1441C18.8981 20.2448 18.6378 20.2966 18.375 20.2966C18.1122 20.2966 17.8519 20.2448 17.6091 20.1441C17.3663 20.0435 17.1457 19.896 16.96 19.71L16.9 19.65C16.6643 19.4195 16.365 19.2648 16.0406 19.206C15.7162 19.1472 15.3816 19.1869 15.08 19.32C14.7842 19.4468 14.532 19.6572 14.3543 19.9255C14.1766 20.1938 14.0813 20.5082 14.08 20.83V21C14.08 21.5304 13.8693 22.0391 13.4942 22.4142C13.1191 22.7893 12.6104 23 12.08 23C11.5496 23 11.0409 22.7893 10.6658 22.4142C10.2907 22.0391 10.08 21.5304 10.08 21V20.91C10.0723 20.579 9.96512 20.258 9.77251 19.9887C9.5799 19.7194 9.31074 19.5143 9 19.4C8.69838 19.2669 8.36381 19.2272 8.03941 19.286C7.71502 19.3448 7.41568 19.4995 7.18 19.73L7.12 19.79C6.93425 19.976 6.71368 20.1235 6.47088 20.2241C6.22808 20.3248 5.96783 20.3766 5.705 20.3766C5.44217 20.3766 5.18192 20.3248 4.93912 20.2241C4.69632 20.1235 4.47575 19.976 4.29 19.79C4.10405 19.6043 3.95653 19.3837 3.85588 19.1409C3.75523 18.8981 3.70343 18.6378 3.70343 18.375C3.70343 18.1122 3.75523 17.8519 3.85588 17.6091C3.95653 17.3663 4.10405 17.1457 4.29 16.96L4.35 16.9C4.58054 16.6643 4.73519 16.365 4.794 16.0406C4.85282 15.7162 4.81312 15.3816 4.68 15.08C4.55324 14.7842 4.34276 14.532 4.07447 14.3543C3.80618 14.1766 3.49179 14.0813 3.17 14.08H3C2.46957 14.08 1.96086 13.8693 1.58579 13.4942C1.21071 13.1191 1 12.6104 1 12.08C1 11.5496 1.21071 11.0409 1.58579 10.6658C1.96086 10.2907 2.46957 10.08 3 10.08H3.09C3.42099 10.0723 3.742 9.96512 4.0113 9.77251C4.28059 9.5799 4.48572 9.31074 4.6 9C4.73312 8.69838 4.77282 8.36381 4.714 8.03941C4.65519 7.71502 4.50054 7.41568 4.27 7.18L4.21 7.12C4.02405 6.93425 3.87653 6.71368 3.77588 6.47088C3.67523 6.22808 3.62343 5.96783 3.62343 5.705C3.62343 5.44217 3.67523 5.18192 3.77588 4.93912C3.87653 4.69632 4.02405 4.47575 4.21 4.29C4.39575 4.10405 4.61632 3.95653 4.85912 3.85588C5.10192 3.75523 5.36217 3.70343 5.625 3.70343C5.88783 3.70343 6.14808 3.75523 6.39088 3.85588C6.63368 3.95653 6.85425 4.10405 7.04 4.29L7.1 4.35C7.33568 4.58054 7.63502 4.73519 7.95941 4.794C8.28381 4.85282 8.61838 4.81312 8.92 4.68H9C9.29577 4.55324 9.54802 4.34276 9.72569 4.07447C9.90337 3.80618 9.99872 3.49179 10 3.17V3C10 2.46957 10.2107 1.96086 10.5858 1.58579C10.9609 1.21071 11.4696 1 12 1C12.5304 1 13.0391 1.21071 13.4142 1.58579C13.7893 1.96086 14 2.46957 14 3V3.09C14.0013 3.41179 14.0966 3.72618 14.2743 3.99447C14.452 4.26276 14.7042 4.47324 15 4.6C15.3016 4.73312 15.6362 4.77282 15.9606 4.714C16.285 4.65519 16.5843 4.50054 16.82 4.27L16.88 4.21C17.0657 4.02405 17.2863 3.87653 17.5291 3.77588C17.7719 3.67523 18.0322 3.62343 18.295 3.62343C18.5578 3.62343 18.8181 3.67523 19.0609 3.77588C19.3037 3.87653 19.5243 4.02405 19.71 4.21C19.896 4.39575 20.0435 4.61632 20.1441 4.85912C20.2448 5.10192 20.2966 5.36217 20.2966 5.625C20.2966 5.88783 20.2448 6.14808 20.1441 6.39088C20.0435 6.63368 19.896 6.85425 19.71 7.04L19.65 7.1C19.4195 7.33568 19.2648 7.63502 19.206 7.95941C19.1472 8.28381 19.1869 8.61838 19.32 8.92V9C19.4468 9.29577 19.6572 9.54802 19.9255 9.72569C20.1938 9.90337 20.5082 9.99872 20.83 10H21C21.5304 10 22.0391 10.2107 22.4142 10.5858C22.7893 10.9609 23 11.4696 23 12C23 12.5304 22.7893 13.0391 22.4142 13.4142C22.0391 13.7893 21.5304 14 21 14H20.91C20.5882 14.0013 20.2738 14.0966 20.0055 14.2743C19.7372 14.452 19.5268 14.7042 19.4 15Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  </svg>
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>

      <div v-if="filteredMetrics.length === 0" class="empty-state">
        <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M3 3V21H21" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M7 16L11 12L15 14L21 8" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <p>暂无监控数据</p>
      </div>
    </div>

    <div class="pagination">
      <span class="pagination-info">共 {{ filteredMetrics.length }} 条记录</span>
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
const typeFilter = ref('')
const statusFilter = ref('')
const selectAll = ref(false)
const selectedMetrics = ref([])
const currentPage = ref(1)
const pageSize = ref(10)

const stats = ref({
  totalResources: 24,
  normalCount: 18,
  warningCount: 4,
  criticalCount: 2
})

const monitorMetrics = ref([
  {
    resourceId: 'i-bp1a2c3d4e5f6g7h8',
    resourceName: 'Web服务器-生产环境',
    resourceType: 'ECS',
    metricName: 'CPU使用率',
    value: 45,
    threshold: 80,
    unit: '%',
    status: 'normal',
    timestamp: '2024-03-15 10:30:00'
  },
  {
    resourceId: 'i-bp1a2c3d4e5f6g7h8',
    resourceName: 'Web服务器-生产环境',
    resourceType: 'ECS',
    metricName: '内存使用率',
    value: 85,
    threshold: 80,
    unit: '%',
    status: 'warning',
    timestamp: '2024-03-15 10:30:00'
  },
  {
    resourceId: 'i-bp2b3c4d5e6f7g8h9',
    resourceName: '数据库服务器-主库',
    resourceType: 'ECS',
    metricName: 'CPU使用率',
    value: 92,
    threshold: 80,
    unit: '%',
    status: 'critical',
    timestamp: '2024-03-15 10:30:00'
  },
  {
    resourceId: 'rm-bp1a2c3d4e5f6g',
    resourceName: '生产数据库-MySQL主库',
    resourceType: 'RDS',
    metricName: '连接数',
    value: 156,
    threshold: 200,
    unit: '',
    status: 'normal',
    timestamp: '2024-03-15 10:30:00'
  },
  {
    resourceId: 'rm-bp1a2c3d4e5f6g',
    resourceName: '生产数据库-MySQL主库',
    resourceType: 'RDS',
    metricName: '磁盘使用率',
    value: 78,
    threshold: 80,
    unit: '%',
    status: 'warning',
    timestamp: '2024-03-15 10:30:00'
  },
  {
    resourceId: 'oss-prod-bucket',
    resourceName: '生产环境存储桶',
    resourceType: 'OSS',
    metricName: '请求数',
    value: 12500,
    threshold: 20000,
    unit: '',
    status: 'normal',
    timestamp: '2024-03-15 10:30:00'
  }
])

const filteredMetrics = computed(() => {
  let result = monitorMetrics.value
  
  if (globalSearch.value) {
    const search = globalSearch.value.toLowerCase()
    result = result.filter(item => 
      item.resourceId.toLowerCase().includes(search) ||
      item.resourceName.toLowerCase().includes(search) ||
      item.resourceType.toLowerCase().includes(search) ||
      item.metricName.toLowerCase().includes(search)
    )
  }
  
  if (typeFilter.value) {
    result = result.filter(item => item.resourceType === typeFilter.value)
  }
  
  if (statusFilter.value) {
    result = result.filter(item => item.status === statusFilter.value)
  }
  
  return result
})

const totalPages = computed(() => Math.ceil(filteredMetrics.value.length / pageSize.value))

const getUsageClass = (value, threshold) => {
  const ratio = value / threshold
  if (ratio >= 1) return 'danger'
  if (ratio >= 0.8) return 'warning'
  return 'normal'
}

const getStatusClass = (status) => {
  const statusMap = {
    'normal': 'running',
    'warning': 'warning',
    'critical': 'danger'
  }
  return statusMap[status] || ''
}

const getStatusText = (status) => {
  const statusMap = {
    'normal': '正常',
    'warning': '告警',
    'critical': '严重'
  }
  return statusMap[status] || status
}

const handleSelectAll = () => {
  if (selectAll.value) {
    selectedMetrics.value = filteredMetrics.value.map(item => item.resourceId)
  } else {
    selectedMetrics.value = []
  }
}

const handleCreateAlarm = () => {
  ElMessage.info('创建告警规则功能开发中...')
}

const handleRefresh = () => {
  ElMessage.success('数据已刷新')
}

const handleDetail = (metric) => {
  ElMessage.info(`查看 ${metric.resourceName} - ${metric.metricName} 详情`)
}

const handleHistory = (metric) => {
  ElMessage.info(`查看 ${metric.resourceName} - ${metric.metricName} 历史数据`)
}

const handleSetting = (metric) => {
  ElMessage.info(`设置 ${metric.resourceName} - ${metric.metricName} 告警规则`)
}

onMounted(() => {
})
</script>

<style scoped>
.monitor-view {
}
</style>
