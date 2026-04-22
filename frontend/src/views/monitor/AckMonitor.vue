<template>
  <div class="ack-monitor page-view">
    <div class="dashboard-tabs">
      <button 
        v-for="dashboard in dashboards" 
        :key="dashboard.id"
        :class="['tab-btn', { active: activeDashboard === dashboard.id }]"
        @click="activeDashboard = dashboard.id"
      >
        <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2"/>
          <line x1="3" y1="9" x2="21" y2="9" stroke="currentColor" stroke-width="2"/>
          <line x1="9" y1="21" x2="9" y2="9" stroke="currentColor" stroke-width="2"/>
        </svg>
        {{ dashboard.name }}
      </button>
    </div>

    <div class="dashboard-container">
      <GrafanaEmbed 
        :dashboard-id="currentDashboard.dashboardId"
        :dashboard-name="currentDashboard.dashboardName"
        :org-id="1"
        theme="dark"
        :kiosk="true"
        refresh="30s"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import GrafanaEmbed from '@/components/GrafanaEmbed.vue'

const activeDashboard = ref('kubernetes-cluster')

const dashboards = [
  {
    id: 'kubernetes-cluster',
    name: 'K8S Dashboard test-ack',
    dashboardId: 'StarsL_cn_K8S',
    dashboardName: 'k8s-dashboard-test-ack'
  },
  {
    id: 'kubernetes-ack-prod',
    name: 'K8S Dashboard ack prod',
    dashboardId: 'StarsL_cn_K8S_ack_prod',
    dashboardName: 'k8s-dashboard-ack-prod'
  }
]

const currentDashboard = computed(() => {
  return dashboards.find(d => d.id === activeDashboard.value) || dashboards[0]
})
</script>

<style scoped>
.ack-monitor {
  height: calc(100vh - 118px);
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.dashboard-tabs {
  display: flex;
  gap: 12px;
  padding: 0 0 16px 0;
  border-bottom: 1px solid rgba(148, 163, 184, 0.1);
}

.tab-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 24px;
  background: rgba(30, 41, 59, 0.6);
  border: 1px solid rgba(148, 163, 184, 0.2);
  border-radius: 12px;
  color: #94a3b8;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}

.tab-btn svg {
  width: 18px;
  height: 18px;
}

.tab-btn:hover {
  background: rgba(59, 130, 246, 0.1);
  border-color: rgba(59, 130, 246, 0.3);
  color: #3b82f6;
}

.tab-btn.active {
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.2) 0%, rgba(59, 130, 246, 0.1) 100%);
  border-color: #3b82f6;
  color: #3b82f6;
}

.dashboard-container {
  flex: 1;
  min-height: 0;
  background: rgba(30, 41, 59, 0.6);
  border: 1px solid rgba(148, 163, 184, 0.1);
  border-radius: 16px;
  overflow: hidden;
}
</style>
