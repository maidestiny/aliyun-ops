<template>
  <div class="server-row">
    <div class="server-header">
      <div class="server-info">
        <div class="status-dot" :class="statusClass"></div>
        <span class="server-name">{{ server.InstanceName || server.InstanceId }}</span>
      </div>
      <div class="server-meta">
        <span class="server-region">{{ server.ZoneId || '--' }}</span>
        <span class="server-uptime">{{ uptime }}</span>
      </div>
    </div>
    <div class="server-metrics">
      <div class="metric-item">
        <div class="metric-label">
          <span>CPU</span>
          <span class="metric-value">{{ cpuUsage }}%</span>
        </div>
        <div class="progress-bar">
          <div class="progress-fill" 
               :style="{ width: cpuUsage + '%', background: cpuColor }"
          ></div>
        </div>
      </div>
      <div class="metric-item">
        <div class="metric-label">
          <span>内存</span>
          <span class="metric-value">{{ memoryUsage }}%</span>
        </div>
        <div class="progress-bar">
          <div class="progress-fill" 
               :style="{ width: memoryUsage + '%', background: memoryColor }"
          ></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { formatUptime, getProgressColor } from '../../utils/chart.js'

const props = defineProps({
  server: { type: Object, required: true },
  cpuUsage: { type: Number, default: 0 },
  memoryUsage: { type: Number, default: 0 }
})

const statusClass = computed(() => {
  return props.server.Status === 'Running' ? 'status-running' : 'status-stopped'
})

const uptime = computed(() => {
  return formatUptime(props.server.CreationTime)
})

const cpuColor = computed(() => {
  return getProgressColor(props.cpuUsage)
})

const memoryColor = computed(() => {
  return getProgressColor(props.memoryUsage)
})
</script>

<style scoped>
.server-row {
  padding: 16px 0;
  border-bottom: 1px solid rgba(0, 0, 0, 0.04);
  transition: background 0.15s ease;
}

.server-row:last-child {
  border-bottom: none;
  padding-bottom: 0;
}

.server-row:first-child {
  padding-top: 0;
}

.server-row:hover {
  background: #fafbfc;
  border-radius: 8px;
  padding-left: 8px;
  padding-right: 8px;
}

.server-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}

.server-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.status-running {
  background: #10b981;
}

.status-stopped {
  background: #f97316;
}

.server-name {
  font-size: 14px;
  font-weight: 600;
  color: #1a1a2e;
}

.server-meta {
  display: flex;
  gap: 16px;
  font-size: 12px;
  color: #b0b0b0;
}

.server-metrics {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}

.metric-item {
  min-width: 0;
}

.metric-label {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  font-size: 12px;
  color: #909399;
}

.metric-value {
  font-weight: 600;
  color: #606266;
}

.progress-bar {
  height: 6px;
  background: #f0f0f0;
  border-radius: 3px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  border-radius: 3px;
  transition: width 0.8s ease;
}
</style>
