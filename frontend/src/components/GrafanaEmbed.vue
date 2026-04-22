<template>
  <div class="grafana-embed">
    <div v-if="loading" class="loading-container">
      <div class="loading-spinner"></div>
      <p>正在加载 Grafana Dashboard...</p>
    </div>
    <div v-if="error" class="error-container">
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
        <line x1="12" y1="8" x2="12" y2="12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        <circle cx="12" cy="16" r="1" fill="currentColor"/>
      </svg>
      <p>{{ error }}</p>
      <button class="retry-btn" @click="reload">重新加载</button>
    </div>
    <iframe
      v-show="!loading && !error"
      ref="iframe"
      :src="dashboardUrl"
      width="100%"
      height="100%"
      frameborder="0"
      @load="onLoad"
      @error="onError"
    ></iframe>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const props = defineProps({
  dashboardId: {
    type: String,
    required: true
  },
  dashboardName: {
    type: String,
    default: 'dashboard'
  },
  orgId: {
    type: Number,
    default: 1
  },
  theme: {
    type: String,
    default: 'dark'
  },
  kiosk: {
    type: Boolean,
    default: true
  },
  refresh: {
    type: String,
    default: '30s'
  },
  authToken: {
    type: String,
    default: '<REDACTED>'
  }
})

const emit = defineEmits(['loaded', 'error'])

const iframe = ref(null)
const loading = ref(true)
const error = ref(null)

const grafanaBaseUrl = 'http://<INTERNAL_HOST>:3000'

// 注意：iframe 无法设置 HTTP headers，因此无法使用 Bearer token 认证
// 需要在 Grafana 服务器上启用匿名访问
// 配置方法：在 grafana.ini 中设置：
// [auth.anonymous]
// enabled = true
// org_name = Main Org.
const dashboardUrl = computed(() => {
  // Grafana dashboard URL 格式: /d/{dashboard-uid}/{dashboard-name}
  // dashboard-name 可以是任意字符串，通常使用 dashboard 的标题
  let url = `${grafanaBaseUrl}/d/${props.dashboardId}/${props.dashboardName}?orgId=${props.orgId}&theme=${props.theme}`
  
  if (props.kiosk) {
    url += '&kiosk'
  }
  
  if (props.refresh) {
    url += `&refresh=${props.refresh}`
  }
  
  return url
})

const onLoad = () => {
  loading.value = false
  error.value = null
  emit('loaded')
}

const onError = () => {
  loading.value = false
  error.value = '无法加载 Grafana Dashboard，请检查网络连接或 Grafana 服务状态'
  emit('error', error.value)
}

const reload = () => {
  loading.value = true
  error.value = null
  if (iframe.value) {
    iframe.value.src = dashboardUrl.value
  }
}

onMounted(() => {
  setTimeout(() => {
    if (loading.value) {
      loading.value = false
      error.value = '加载超时，请检查 Grafana 服务是否正常运行'
    }
  }, 10000)
})
</script>

<style scoped>
.grafana-embed {
  width: 100%;
  height: 100%;
  position: relative;
  background: rgba(15, 23, 42, 0.6);
  border-radius: 16px;
  overflow: hidden;
}

.loading-container,
.error-container {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #94a3b8;
  gap: 16px;
}

.loading-spinner {
  width: 48px;
  height: 48px;
  border: 3px solid rgba(59, 130, 246, 0.2);
  border-top-color: #3b82f6;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.error-container svg {
  width: 64px;
  height: 64px;
  color: #ef4444;
}

.error-container p {
  font-size: 14px;
  text-align: center;
  max-width: 400px;
}

.retry-btn {
  padding: 10px 20px;
  background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
  border: none;
  border-radius: 10px;
  color: white;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}

.retry-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(59, 130, 246, 0.4);
}

iframe {
  display: block;
}
</style>
