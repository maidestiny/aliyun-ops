<template>
  <div class="area-chart-card">
    <div class="chart-header">
      <h3 class="chart-title">{{ title }}</h3>
    </div>
    <div v-if="!linePath" class="chart-empty">
      <div class="empty-icon">📊</div>
      <div class="empty-text">暂无数据</div>
    </div>
    <svg v-else :viewBox="`0 0 ${width} ${height}`" class="chart-svg">
      <defs>
        <linearGradient :id="`area-gradient-${id}`" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" :stop-color="color" stop-opacity="0.2"/>
          <stop offset="100%" :stop-color="color" stop-opacity="0.01"/>
        </linearGradient>
      </defs>
      <g class="grid-lines">
        <line v-for="y in gridYs" :key="y" 
              :x1="padding.left" :y1="y" 
              :x2="width - padding.right" :y2="y" 
              stroke="#f5f5f5" stroke-dasharray="2,4"/>
      </g>
      <g class="y-labels">
        <text v-for="(label, index) in yLabels" :key="index"
              :x="padding.left - 8" :y="gridYs[index] + 4"
              text-anchor="end" class="axis-label">{{ label }}</text>
      </g>
      <g class="x-labels">
        <text v-for="(label, index) in xLabels" :key="index"
              :x="padding.left + (index * xStep)" :y="height - 10"
              text-anchor="middle" class="axis-label">{{ label }}</text>
      </g>
      <path v-if="areaPath" :d="areaPath" :fill="`url(#area-gradient-${id})`" class="area-fill"/>
      <path v-if="linePath" :d="linePath" fill="none" :stroke="color" stroke-width="2" stroke-linecap="round" class="line-path"/>
    </svg>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { createSmoothLine, createAreaPath } from '../../utils/chart.js'

const props = defineProps({
  title: { type: String, required: true },
  data: { type: Array, default: () => [] },
  color: { type: String, default: '#409eff' },
  width: { type: Number, default: 500 },
  height: { type: Number, default: 200 },
  id: { type: String, default: 'area' }
})

const padding = { top: 20, right: 20, bottom: 36, left: 36 }

const linePath = computed(() => {
  return createSmoothLine(props.data, props.width, props.height, padding)
})

const areaPath = computed(() => {
  return createAreaPath(linePath.value, props.width, props.height, padding)
})

const xStep = computed(() => {
  const chartWidth = props.width - padding.left - padding.right
  return chartWidth / (props.data.length - 1 || 1)
})

const xLabels = computed(() => {
  if (props.data.length === 0) return []
  const labels = []
  const totalSlots = 7
  const step = Math.max(1, Math.floor(props.data.length / totalSlots))
  
  for (let i = 0; i < props.data.length; i += step) {
    if (props.data[i] && props.data[i].time) {
      labels.push(props.data[i].time)
    } else {
      labels.push('')
    }
  }
  
  return labels
})

const gridYs = computed(() => {
  const chartHeight = props.height - padding.top - padding.bottom
  const positions = []
  
  for (let i = 0; i <= 4; i++) {
    positions.push(padding.top + (chartHeight / 4) * i)
  }
  
  return positions
})

const yLabels = computed(() => {
  if (props.data.length === 0) return [100, 75, 50, 25, 0]
  const maxVal = Math.max(...props.data.map(d => d?.value || 0), 100)
  const roundedMax = Math.ceil(maxVal / 25) * 25
  const step = roundedMax / 4
  const labels = []
  
  for (let i = 4; i >= 0; i--) {
    labels.push(Math.round(i * step))
  }
  
  return labels
})
</script>

<style scoped>
.area-chart-card {
  background: #ffffff;
  border: 1px solid rgba(0, 0, 0, 0.06);
  border-radius: 20px;
  padding: 24px 28px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
}

.chart-header {
  margin-bottom: 16px;
}

.chart-title {
  font-size: 15px;
  font-weight: 600;
  color: #1a1a2e;
  margin: 0;
}

.chart-empty {
  height: 180px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.empty-icon {
  font-size: 32px;
  opacity: 0.5;
}

.empty-text {
  color: #c0c4cc;
  font-size: 13px;
}

.chart-svg {
  width: 100%;
  height: auto;
  display: block;
}

.axis-label {
  font-size: 11px;
  fill: #b0b0b0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

.area-fill {
  transition: d 0.5s ease;
}

.line-path {
  transition: d 0.5s ease;
}
</style>
