<template>
  <div class="rds-monitor page-view">
    <div class="monitor-header">
      <h2>RDS数据库监控</h2>
      <p>实时监控RDS数据库的性能指标和运行状态</p>
    </div>

    <div class="dashboard-container">
      <GrafanaEmbed 
        dashboard-id="rds-monitoring"
        :org-id="1"
        theme="dark"
        :kiosk="true"
        refresh="30s"
      />
    </div>
  </div>
</template>

<script setup>
import GrafanaEmbed from '@/components/GrafanaEmbed.vue'
</script>

<style scoped>
.rds-monitor {
  height: calc(100vh - 118px);
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.monitor-header {
  padding: 20px 0;
}

.monitor-header h2 {
  font-size: 24px;
  font-weight: 600;
  color: #f1f5f9;
  margin: 0 0 8px 0;
}

.monitor-header p {
  font-size: 14px;
  color: #94a3b8;
  margin: 0;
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
