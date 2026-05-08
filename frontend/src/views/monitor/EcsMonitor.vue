<template>
  <div class="ecs-monitor page-view">
    <div class="dashboard-container">
      <GrafanaEmbed 
        dashboard-id="1440-1f8a4f-cmee-ecs-instance-info"
        dashboard-name="ecse5ae9e-e4be8b-e8afa6-e68385"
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
.ecs-monitor {
  height: calc(100vh - 118px);
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.dashboard-container {
  flex: 1;
  min-height: 0;
  background: #ffffff;
  border: 1px solid #e4e7ed;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}
</style>
