<template>
  <div class="dashboard-container">
    <div v-if="errorMessage" class="error-banner">
      <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
        <circle cx="10" cy="10" r="9" stroke="#ef4444" stroke-width="2"/>
        <path d="M10 6V10M10 14V14.01" stroke="#ef4444" stroke-width="2" stroke-linecap="round"/>
      </svg>
      <span>{{ errorMessage }}</span>
      <button @click="errorMessage = ''" class="close-error"></button>
    </div>

    <div class="dashboard-header">
      <div>
        <h1 class="dashboard-title">基础设施仪表盘</h1>
        <p class="dashboard-subtitle">实时监控您的基础设施性能</p>
      </div>
      <div class="header-actions">
        <button class="refresh-btn" @click="refreshData" :disabled="loading">
          <svg width="16" height="16" viewBox="0 0 16 16" fill="none" :class="{ 'spinning': loading }">
            <path d="M13.5 8A5.5 5.5 0 1 1 8 2.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
            <path d="M13.5 2.5V8H8" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          <span>{{ loading ? '刷新中...' : '刷新' }}</span>
        </button>
      </div>
    </div>

    <div v-if="loading && !stats.ecsCount" class="loading-skeleton">
      <div class="skeleton-card" v-for="i in 4" :key="i"></div>
    </div>

    <template v-else>
      <div class="stats-grid">
        <StatCard 
          title="活跃服务器"
          :value="stats.ecsCount"
          :trend="stats.ecsTrend"
          color="#409eff"
          :icon="serverIcon"
        />
        <StatCard 
          title="运行服务"
          :value="stats.rdsCount"
          :trend="stats.rdsTrend"
          color="#10b981"
          :icon="serviceIcon"
        />
        <StatCard 
          title="存储桶"
          :value="stats.ossCount"
          :trend="stats.ossTrend"
          color="#8b5cf6"
          :icon="storageIcon"
        />
        <StatCard 
          title="活跃告警"
          :value="stats.alertCount"
          :trend="stats.alertTrend"
          color="#f97316"
          :icon="alertIcon"
        />
      </div>

      <div class="resource-overview">
        <h2 class="section-title">资源概览</h2>
        <div class="resource-card">
          <GaugeChart 
            :percentage="gauges.cpu"
            label="CPU 使用率"
            :subtitle="`${totalCpuCores} 核平均`"
            id="cpu"
          />
          <GaugeChart 
            :percentage="gauges.memory"
            label="内存使用率"
            :subtitle="totalMemory"
            id="memory"
          />
          <GaugeChart 
            :percentage="gauges.network"
            label="网络带宽"
            :subtitle="totalBandwidth"
            id="network"
          />
        </div>
      </div>

      <div class="charts-grid">
        <AreaChart 
          title="CPU 使用率 (24h)"
          :data="cpuChartData"
          color="#409eff"
          id="cpu-chart"
          :width="500"
          :height="200"
        />
        <AreaChart 
          title="内存使用率 (24h)"
          :data="memoryChartData"
          color="#8b5cf6"
          id="memory-chart"
          :width="500"
          :height="200"
        />
      </div>

      <div class="server-list">
        <h2 class="section-title">服务器状态</h2>
        <div v-if="loading && servers.length === 0" class="skeleton-list">
          <div class="skeleton-row" v-for="i in 4" :key="i"></div>
        </div>
        <template v-else>
          <ServerRow 
            v-for="server in servers.slice(0, maxDisplayServers)" 
            :key="server.InstanceId"
            :server="server"
            :cpu-usage="serverMetrics[server.InstanceId]?.cpu || 0"
            :memory-usage="serverMetrics[server.InstanceId]?.memory || 0"
          />
          <div v-if="servers.length > maxDisplayServers" class="view-more">
            <router-link to="/ecs" class="view-more-link">
              查看全部 {{ servers.length }} 台服务器 →
            </router-link>
          </div>
        </template>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, h } from 'vue'
import { dashboardAPI } from '../api/dashboard.js'
import StatCard from '../components/dashboard/StatCard.vue'
import GaugeChart from '../components/dashboard/GaugeChart.vue'
import AreaChart from '../components/dashboard/AreaChart.vue'
import ServerRow from '../components/dashboard/ServerRow.vue'

const loading = ref(false)
const errorMessage = ref('')
const maxDisplayServers = ref(10)

const stats = ref({
  ecsCount: 0,
  ecsTrend: 0,
  rdsCount: 0,
  rdsTrend: 0,
  ossCount: 0,
  ossTrend: 0,
  alertCount: 0,
  alertTrend: 0
})

const gauges = ref({
  cpu: 0,
  memory: 0,
  network: 0
})

const totalCpuCores = ref(0)
const totalMemory = ref('--')
const totalBandwidth = ref('--')

const cpuChartData = ref([])
const memoryChartData = ref([])

const servers = ref([])
const serverMetrics = ref({})

let refreshTimer = null
let chartRefreshTimer = null

const serverIcon = h('svg', { viewBox: '0 0 24 24', fill: 'none' }, [
  h('rect', { x: '2', y: '3', width: '20', height: '6', rx: '1', stroke: 'currentColor', 'stroke-width': '2' }),
  h('rect', { x: '2', y: '15', width: '20', height: '6', rx: '1', stroke: 'currentColor', 'stroke-width': '2' }),
  h('circle', { cx: '6', cy: '6', r: '1', fill: 'currentColor' }),
  h('circle', { cx: '6', cy: '18', r: '1', fill: 'currentColor' })
])

const serviceIcon = h('svg', { viewBox: '0 0 24 24', fill: 'none' }, [
  h('path', { d: 'M13 2L3 14H12L11 22L21 10H12L13 2Z', stroke: 'currentColor', 'stroke-width': '2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' })
])

const storageIcon = h('svg', { viewBox: '0 0 24 24', fill: 'none' }, [
  h('ellipse', { cx: '12', cy: '6', rx: '8', ry: '3', stroke: 'currentColor', 'stroke-width': '2' }),
  h('path', { d: 'M4 6V12C4 13.66 7.58 15 12 15C16.42 15 20 13.66 20 12V6', stroke: 'currentColor', 'stroke-width': '2' }),
  h('path', { d: 'M4 12V18C4 19.66 7.58 21 12 21C16.42 21 20 19.66 20 18V12', stroke: 'currentColor', 'stroke-width': '2' })
])

const alertIcon = h('svg', { viewBox: '0 0 24 24', fill: 'none' }, [
  h('path', { d: 'M3 3V21H21', stroke: 'currentColor', 'stroke-width': '2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }),
  h('path', { d: 'M7 16L11 12L15 14L21 8', stroke: 'currentColor', 'stroke-width': '2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }),
  h('circle', { cx: '21', cy: '8', r: '2', fill: 'currentColor' })
])

async function fetchDashboardData() {
  try {
    loading.value = true
    
    let ecsData, rdsData, ossData, alertData
    
    try {
      ecsData = await dashboardAPI.getECSList(1, 100)
    } catch (error) {
      console.error('ECS API 调用失败:', error.message)
      ecsData = { data: { instances: [], total_count: 0 } }
    }
    
    try {
      rdsData = await dashboardAPI.getRDSList(1, 100)
    } catch (error) {
      console.error('RDS API 调用失败:', error.message)
      rdsData = { data: { instances: [], total_count: 0 } }
    }
    
    try {
      ossData = await dashboardAPI.getOSSBuckets()
    } catch (error) {
      console.error('OSS API 调用失败:', error.message)
      ossData = { data: { buckets: [], total_count: 0 } }
    }
    
    try {
      alertData = await dashboardAPI.getAlertHistory('firing', 1, 100)
    } catch (error) {
      console.error('Alert API 调用失败:', error.message)
      alertData = { data: { alerts: [], total_count: 0 } }
    }

    const ecsInstances = ecsData.data?.instances || []
    const runningEcs = ecsInstances.filter(i => i.Status === 'Running')
    
    stats.value.ecsCount = runningEcs.length
    stats.value.rdsCount = (rdsData.data?.instances || []).filter(i => i.DBInstanceStatus === 'Running').length
    stats.value.ossCount = ossData.data?.total_count || 0
    stats.value.alertCount = alertData.data?.total_count || 0

    servers.value = ecsInstances

    let totalCPU = 0
    let totalMem = 0
    let totalBW = 0
    
    ecsInstances.forEach(instance => {
      totalCPU += instance.CPU || 0
      totalMem += instance.Memory || 0
      totalBW += instance.InternetMaxBandwidthOut || 0
    })
    
    totalCpuCores.value = totalCPU
    totalMemory.value = totalMem >= 1024 ? `${(totalMem / 1024).toFixed(1)} GB` : `${totalMem} MB`
    totalBandwidth.value = totalBW >= 1000 ? `${(totalBW / 1000).toFixed(1)} Gbps` : `${totalBW} Mbps`

    if (runningEcs.length > 0) {
      const now = Date.now()
      const dayAgo = now - 24 * 60 * 60 * 1000
      
      const instanceIds = runningEcs.slice(0, 10).map(i => i.InstanceId)
      
      try {
        const cpuHistory = await dashboardAPI.getECSMetrics(
          instanceIds, 'CPUUtilization', dayAgo, now, 3600
        )
        processChartData(cpuHistory, cpuChartData)
      } catch (error) {
        console.warn('获取CPU历史数据失败:', error.message)
      }
      
      try {
        const [currentCPU, networkData] = await Promise.all([
          dashboardAPI.getECSMetrics(instanceIds, 'CPUUtilization', now - 300000, now, 60),
          dashboardAPI.getECSMetrics(instanceIds, 'InternetOutRate', now - 300000, now, 60)
        ])
        
        processCurrentMetrics(currentCPU, networkData, instanceIds)
        processServerMetrics(currentCPU, instanceIds)
      } catch (error) {
        console.warn('获取当前监控数据失败:', error.message)
      }
    }
    
  } catch (error) {
    console.error('获取仪表盘数据失败:', error)
    console.error('Error details:', {
      message: error.message,
      response: error.response,
      config: error.config
    })
    
    if (error.response) {
      console.error('API Error:', error.response.status, error.response.data)
      errorMessage.value = `API 错误: ${error.response.status} - ${error.response.data?.detail || error.response.data?.message || '未知错误'}`
    } else if (error.message.includes('timeout')) {
      errorMessage.value = '请求超时，请检查网络连接或稍后重试'
    } else {
      errorMessage.value = `数据加载失败: ${error.message}`
    }
  } finally {
    loading.value = false
  }
}

function processChartData(metricsArray, targetRef) {
  if (!metricsArray || metricsArray.length === 0) return
  
  const allData = []
  
  metricsArray.forEach(response => {
    const metricData = response.data?.metric_data || response.metric_data || []
    metricData.forEach(point => {
      allData.push({
        timestamp: point.timestamp,
        value: point.Average || 0
      })
    })
  })
  
  allData.sort((a, b) => a.timestamp - b.timestamp)
  
  const grouped = {}
  allData.forEach(point => {
    const timeKey = new Date(point.timestamp).toLocaleString('zh-CN', { 
      month: '2-digit', 
      day: '2-digit', 
      hour: '2-digit' 
    })
    
    if (!grouped[timeKey]) {
      grouped[timeKey] = []
    }
    grouped[timeKey].push(point.value)
  })
  
  const result = Object.entries(grouped).map(([time, values]) => {
    const avg = values.reduce((sum, v) => sum + v, 0) / values.length
    const date = new Date(time)
    return {
      time: date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit', hour12: false }),
      value: Math.round(avg * 10) / 10
    }
  })
  
  targetRef.value = result
}

function processCurrentMetrics(cpuData, networkData, instanceIds) {
  const cpuValues = []
  const networkValues = []
  
  cpuData.forEach(response => {
    const metricData = response.data?.metric_data || response.metric_data || []
    if (metricData.length > 0) {
      cpuValues.push(metricData[0].Average || 0)
    }
  })
  
  networkData.forEach(response => {
    const metricData = response.data?.metric_data || response.metric_data || []
    if (metricData.length > 0) {
      networkValues.push(metricData[0].Average || 0)
    }
  })
  
  const avgCPU = cpuValues.length > 0 ? cpuValues.reduce((a, b) => a + b, 0) / cpuValues.length : 0
  const avgNetwork = networkValues.length > 0 ? (networkValues.reduce((a, b) => a + b, 0) / networkValues.length) / 1000000 : 0
  
  gauges.value.cpu = Math.round(avgCPU * 10) / 10
  gauges.value.memory = 0
  gauges.value.network = Math.min(Math.round(avgNetwork * 10) / 10, 100)
}

function processServerMetrics(cpuData, instanceIds) {
  const metrics = {}
  
  instanceIds.forEach((instanceId, index) => {
    const cpuResponse = cpuData[index]
    const cpuMetricData = cpuResponse?.data?.metric_data || cpuResponse?.metric_data || []
    
    metrics[instanceId] = {
      cpu: cpuMetricData[0]?.Average ? Math.round(cpuMetricData[0].Average) : 0,
      memory: 0
    }
  })
  
  serverMetrics.value = metrics
}

async function refreshData() {
  await fetchDashboardData()
}

onMounted(() => {
  fetchDashboardData()
  
  refreshTimer = setInterval(() => {
    fetchDashboardData()
  }, 60000)
  
  chartRefreshTimer = setInterval(() => {
    const now = Date.now()
    const dayAgo = now - 24 * 60 * 60 * 1000
    
    if (servers.value.length > 0) {
      const runningServers = servers.value.filter(s => s.Status === 'Running')
      const instanceIds = runningServers.slice(0, 10).map(i => i.InstanceId)
      
      dashboardAPI.getECSMetrics(instanceIds, 'CPUUtilization', dayAgo, now, 3600)
        .then(data => processChartData(data, cpuChartData))
        .catch(error => console.warn('定时刷新CPU图表失败:', error.message))
    }
  }, 300000)
})

onUnmounted(() => {
  if (refreshTimer) clearInterval(refreshTimer)
  if (chartRefreshTimer) clearInterval(chartRefreshTimer)
})
</script>

<style scoped>
.dashboard-container {
  padding: 0;
}

.error-banner {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 20px;
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: 12px;
  color: #dc2626;
  margin-bottom: 20px;
  font-size: 14px;
}

.close-error {
  margin-left: auto;
  background: none;
  border: none;
  color: #dc2626;
  cursor: pointer;
  padding: 4px;
  opacity: 0.6;
  transition: opacity 0.2s;
}

.close-error:hover {
  opacity: 1;
}

.close-error::before {
  content: '×';
  font-size: 20px;
  line-height: 1;
}

.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 32px;
}

.dashboard-title {
  font-size: 24px;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0 0 8px 0;
  letter-spacing: -0.01em;
}

.dashboard-subtitle {
  font-size: 14px;
  color: #909399;
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.refresh-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: #ffffff;
  border: 1px solid rgba(0, 0, 0, 0.08);
  border-radius: 12px;
  color: #606266;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}

.refresh-btn:hover:not(:disabled) {
  background: rgba(64, 158, 255, 0.08);
  border-color: #409eff;
  color: #409eff;
}

.refresh-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.spinning {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 28px;
}

.resource-overview {
  margin-bottom: 28px;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #1a1a2e;
  margin: 0 0 16px 0;
}

.resource-card {
  background: #ffffff;
  border: 1px solid rgba(0, 0, 0, 0.06);
  border-radius: 20px;
  padding: 24px 0;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
  display: grid;
  grid-template-columns: repeat(3, 1fr);
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-bottom: 28px;
}

.server-list {
  background: #ffffff;
  border: 1px solid rgba(0, 0, 0, 0.06);
  border-radius: 20px;
  padding: 24px 28px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
}

.view-more {
  text-align: center;
  padding-top: 16px;
  margin-top: 8px;
  border-top: 1px solid rgba(0, 0, 0, 0.04);
}

.view-more-link {
  color: #409eff;
  font-size: 14px;
  font-weight: 500;
  text-decoration: none;
  transition: color 0.2s ease;
}

.view-more-link:hover {
  color: #337ecc;
  text-decoration: underline;
}

.loading-skeleton {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 28px;
}

.skeleton-card {
  height: 140px;
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: 16px;
}

.skeleton-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.skeleton-row {
  height: 100px;
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: 14px;
}

@keyframes shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

@media (max-width: 1200px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .charts-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .resource-card {
    grid-template-columns: 1fr;
  }
  
  .dashboard-header {
    flex-direction: column;
    gap: 16px;
  }
}
</style>
