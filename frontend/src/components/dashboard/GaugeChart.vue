<template>
  <div class="gauge-card">
    <svg :viewBox="`0 0 ${size} ${size * 0.55}`" class="gauge-svg">
      <defs>
        <linearGradient :id="gradientId" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" :stop-color="colorStart"/>
          <stop offset="100%" :stop-color="colorEnd"/>
        </linearGradient>
      </defs>
      <path 
        :d="gaugePaths.background" 
        fill="none" 
        stroke="#f5f5f5" 
        :stroke-width="strokeWidth" 
        stroke-linecap="round"
      />
      <path 
        :d="gaugePaths.value" 
        fill="none" 
        :stroke="`url(#${gradientId})`" 
        :stroke-width="strokeWidth" 
        stroke-linecap="round"
        :stroke-dasharray="gaugePaths.circumference"
        :stroke-dashoffset="gaugePaths.circumference * (1 - percentage / 100)"
        class="gauge-value-path"
      />
    </svg>
    <div class="gauge-info">
      <div class="gauge-value">{{ percentage.toFixed(1) }}%</div>
      <div class="gauge-label">{{ label }}</div>
      <div class="gauge-subtitle">{{ subtitle }}</div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { createGaugePath, getGaugeColor } from '../../utils/chart.js'

const props = defineProps({
  percentage: { type: Number, default: 0 },
  label: { type: String, required: true },
  subtitle: { type: String, default: '' },
  size: { type: Number, default: 180 },
  strokeWidth: { type: Number, default: 14 },
  id: { type: String, default: 'gauge' }
})

const gradientId = computed(() => `gauge-gradient-${props.id}`)

const colorStart = computed(() => {
  const colors = getGaugeColor(props.percentage)
  return colors[0]
})

const colorEnd = computed(() => {
  const colors = getGaugeColor(props.percentage)
  return colors[1]
})

const gaugePaths = computed(() => {
  const cx = props.size / 2
  const cy = props.size * 0.5
  const r = props.size * 0.42
  return createGaugePath(cx, cy, r, props.percentage / 100)
})
</script>

<style scoped>
.gauge-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 24px 12px;
  position: relative;
}

.gauge-card::before {
  content: '';
  position: absolute;
  top: 12px;
  left: 0;
  width: 1px;
  height: calc(100% - 24px);
  background: rgba(0, 0, 0, 0.06);
}

.gauge-card:first-child::before {
  display: none;
}

.gauge-svg {
  width: 100%;
  max-width: 200px;
  height: auto;
}

.gauge-value-path {
  transition: stroke-dashoffset 1.2s ease-out;
}

.gauge-info {
  text-align: center;
  margin-top: 4px;
}

.gauge-value {
  font-size: 28px;
  font-weight: 700;
  color: #1a1a2e;
  line-height: 1.2;
  letter-spacing: -0.02em;
}

.gauge-label {
  font-size: 13px;
  color: #606266;
  margin-top: 4px;
  font-weight: 500;
}

.gauge-subtitle {
  font-size: 12px;
  color: #b0b0b0;
  margin-top: 2px;
}
</style>
