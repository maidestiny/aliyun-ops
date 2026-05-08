export function createGaugePath(cx, cy, r, percentage) {
  const startAngle = Math.PI
  const endAngle = 0
  const totalAngle = startAngle - endAngle
  const valueAngle = totalAngle * percentage
  
  const startX = cx + r * Math.cos(startAngle)
  const startY = cy + r * Math.sin(startAngle)
  const endX = cx + r * Math.cos(startAngle - valueAngle)
  const endY = cy + r * Math.sin(startAngle - valueAngle)
  
  const largeArc = valueAngle > Math.PI ? 1 : 0
  
  return {
    background: `M ${cx + r} ${cy} A ${r} ${r} 0 0 0 ${cx - r} ${cy}`,
    value: `M ${startX} ${startY} A ${r} ${r} 0 ${largeArc} 0 ${endX} ${endY}`,
    circumference: Math.PI * r
  }
}

export function createSmoothLine(points, width, height, padding = { top: 20, right: 20, bottom: 36, left: 36 }) {
  if (!points || !Array.isArray(points) || points.length < 2) return ''
  
  const chartWidth = width - padding.left - padding.right
  const chartHeight = height - padding.top - padding.bottom
  
  const xStep = chartWidth / (points.length - 1)
  const allValues = points.map(p => p?.value || 0)
  const maxValue = Math.max(...allValues, 100)
  const minValue = Math.min(...allValues, 0)
  const valueRange = maxValue - minValue || 1
  
  const coords = points.map((point, index) => {
    const x = padding.left + index * xStep
    const y = padding.top + chartHeight - ((point.value - minValue) / valueRange) * chartHeight
    return { x, y }
  })
  
  let path = `M ${coords[0].x} ${coords[0].y}`
  
  for (let i = 1; i < coords.length; i++) {
    const prev = coords[i - 1]
    const curr = coords[i]
    const cpx1 = prev.x + (curr.x - prev.x) / 3
    const cpx2 = curr.x - (curr.x - prev.x) / 3
    
    path += ` C ${cpx1} ${prev.y}, ${cpx2} ${curr.y}, ${curr.x} ${curr.y}`
  }
  
  return path
}

export function createAreaPath(linePath, width, height, padding = { top: 20, right: 20, bottom: 36, left: 36 }) {
  if (!linePath || typeof linePath !== 'string' || !linePath.trim() || !linePath.startsWith('M')) return ''
  const chartBottom = height - padding.bottom
  return `${linePath} L ${width - padding.right} ${chartBottom} L ${padding.left} ${chartBottom} Z`
}

export function formatUptime(creationTime) {
  if (!creationTime) return '--'
  
  const created = new Date(creationTime)
  const now = new Date()
  const diffMs = now - created
  const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24))
  const diffHours = Math.floor((diffMs % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60))
  
  if (diffDays > 0) {
    return `${diffDays}天 ${diffHours}小时`
  }
  return `${diffHours}小时`
}

export function formatMemory(mb) {
  if (!mb) return '--'
  const gb = mb / 1024
  if (gb >= 1) {
    return `${gb.toFixed(1)} GB`
  }
  return `${mb} MB`
}

export function formatBandwidth(mbps) {
  if (!mbps) return '--'
  if (mbps >= 1000) {
    return `${(mbps / 1000).toFixed(1)} Gbps`
  }
  return `${mbps} Mbps`
}

export function getProgressColor(percentage) {
  if (percentage < 60) return '#409eff'
  if (percentage < 80) return '#f97316'
  return '#ef4444'
}

export function getGaugeColor(percentage) {
  if (percentage < 60) return ['#10b981', '#34d399']
  if (percentage < 80) return ['#f97316', '#fb923c']
  return ['#ef4444', '#f87171']
}
