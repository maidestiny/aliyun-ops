<template>
  <div class="stat-card">
    <div class="stat-top">
      <span class="stat-label">{{ title }}</span>
      <div class="stat-icon-wrap" :style="{ background: iconBg }">
        <component :is="icon" />
      </div>
    </div>
    <div class="stat-number">{{ displayValue }}</div>
    <div class="stat-bottom">
      <div class="stat-change" :class="trend >= 0 ? 'up' : 'down'">
        <svg v-if="trend >= 0" width="10" height="10" viewBox="0 0 10 10" fill="none">
          <path d="M5 2L8 6H2L5 2Z" fill="currentColor"/>
        </svg>
        <svg v-else width="10" height="10" viewBox="0 0 10 10" fill="none">
          <path d="M5 8L2 4H8L5 8Z" fill="currentColor"/>
        </svg>
        <span>{{ Math.abs(trend).toFixed(1) }}%</span>
      </div>
      <svg class="mini-chart" :viewBox="`0 0 64 28`" preserveAspectRatio="none">
        <path :d="sparkPath" fill="none" :stroke="sparkColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  title: { type: String, required: true },
  value: { type: [Number, String], required: true },
  trend: { type: Number, default: 0 },
  color: { type: String, default: '#409eff' },
  icon: { type: Object, required: true }
})

const colorMap = {
  '#409eff': { bg: 'rgba(64,158,255,0.06)', iconBg: 'linear-gradient(135deg, #409eff 0%, #66b1ff 100%)' },
  '#10b981': { bg: 'rgba(16,185,129,0.06)', iconBg: 'linear-gradient(135deg, #10b981 0%, #34d399 100%)' },
  '#8b5cf6': { bg: 'rgba(139,92,246,0.06)', iconBg: 'linear-gradient(135deg, #8b5cf6 0%, #a78bfa 100%)' },
  '#f97316': { bg: 'rgba(249,115,22,0.06)', iconBg: 'linear-gradient(135deg, #f97316 0%, #fb923c 100%)' },
}

const colorInfo = computed(() => colorMap[props.color] || colorMap['#409eff'])
const cardBg = computed(() => colorInfo.value.bg)
const iconBg = computed(() => colorInfo.value.iconBg)
const sparkColor = computed(() => props.color)

const displayValue = computed(() => {
  if (typeof props.value === 'number' && props.value >= 1000) {
    return (props.value / 1000).toFixed(1) + 'K'
  }
  return String(props.value)
})

const sparkPath = computed(() => {
  const pts = []
  for (let i = 0; i <= 7; i++) {
    const x = (i / 7) * 64
    const y = 14 + Math.sin(i * 1.2 + props.trend) * 8 - (props.trend / 100) * (i / 7) * 6
    pts.push({ x, y: Math.max(3, Math.min(25, y)) })
  }
  if (pts.length < 2) return ''
  let p = `M${pts[0].x},${pts[0].y}`
  for (let i = 1; i < pts.length; i++) {
    const prev = pts[i - 1]
    const curr = pts[i]
    const cpx = (prev.x + curr.x) / 2
    p += `Q${cpx},${prev.y},${curr.x},${curr.y}`
  }
  return p
})
</script>

<style scoped>
.stat-card {
  border-radius: 16px;
  padding: 22px 24px;
  border: 1px solid rgba(0, 0, 0, 0.04);
  transition: all 0.25s ease;
  background: #ffffff;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.06);
}

.stat-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.stat-label {
  font-size: 13px;
  color: #8a8a8a;
  font-weight: 500;
}

.stat-icon-wrap {
  width: 40px;
  height: 40px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.stat-icon-wrap :deep(svg) {
  width: 20px;
  height: 20px;
}

.stat-number {
  font-size: 32px;
  font-weight: 700;
  color: #1a1a2e;
  letter-spacing: -0.02em;
  line-height: 1.1;
  margin-bottom: 14px;
}

.stat-bottom {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.stat-change {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  font-weight: 600;
}

.stat-change.up {
  color: #10b981;
}

.stat-change.down {
  color: #ef4444;
}

.mini-chart {
  width: 56px;
  height: 24px;
}
</style>
