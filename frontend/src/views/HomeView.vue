<template>
  <div class="home-container">
    <el-card class="welcome-card">
      <template #header>
        <div class="card-header">
          <span>欢迎使用阿里云运维平台</span>
        </div>
      </template>
      <div class="welcome-content">
        <p>本平台为小团队提供阿里云资源的集中管理功能，包括：</p>
        <el-row :gutter="20" class="feature-grid">
          <el-col :xs="24" :sm="12" :md="8" class="feature-item">
            <el-card shadow="hover" class="feature-card">
              <el-icon class="feature-icon"><Cpu /></el-icon>
              <h3>ECS管理</h3>
              <p>管理云服务器实例，支持启动、停止、重启等操作</p>
            </el-card>
          </el-col>
          <el-col :xs="24" :sm="12" :md="8" class="feature-item">
            <el-card shadow="hover" class="feature-card">
              <el-icon class="feature-icon"><Document /></el-icon>
              <h3>RDS管理</h3>
              <p>管理关系型数据库实例，监控数据库性能</p>
            </el-card>
          </el-col>
          <el-col :xs="24" :sm="12" :md="8" class="feature-item">
            <el-card shadow="hover" class="feature-card">
              <el-icon class="feature-icon"><Folder /></el-icon>
              <h3>OSS管理</h3>
              <p>管理对象存储服务，上传下载文件</p>
            </el-card>
          </el-col>
          <el-col :xs="24" :sm="12" :md="8" class="feature-item">
            <el-card shadow="hover" class="feature-card">
              <el-icon class="feature-icon"><UserFilled /></el-icon>
              <h3>RAM管理</h3>
              <p>管理访问控制，创建用户和角色</p>
            </el-card>
          </el-col>
          <el-col :xs="24" :sm="12" :md="8" class="feature-item">
            <el-card shadow="hover" class="feature-card">
              <el-icon class="feature-icon"><Bell /></el-icon>
              <h3>云监控</h3>
              <p>监控资源状态，配置告警规则</p>
            </el-card>
          </el-col>
          <el-col :xs="24" :sm="12" :md="8" class="feature-item">
            <el-card shadow="hover" class="feature-card">
              <el-icon class="feature-icon"><Wand2 /></el-icon>
              <h3>批量操作</h3>
              <p>支持对多个资源进行批量管理操作</p>
            </el-card>
          </el-col>
        </el-row>
      </div>
    </el-card>

    <el-card class="status-card">
      <template #header>
        <div class="card-header">
          <span>资源状态概览</span>
          <el-button type="primary" size="small" @click="refreshStatus">
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>
      </template>
      <el-row :gutter="20">
        <el-col :xs="24" :sm="12" :md="6" class="status-item">
          <el-statistic
            :value="resourceStatus.ecsCount"
            title="ECS实例"
            class="status-stat"
          >
            <template #suffix>
              <span class="status-badge" :class="resourceStatus.ecsStatus">
                {{ resourceStatus.ecsStatus }}
              </span>
            </template>
          </el-statistic>
        </el-col>
        <el-col :xs="24" :sm="12" :md="6" class="status-item">
          <el-statistic
            :value="resourceStatus.rdsCount"
            title="RDS实例"
            class="status-stat"
          >
            <template #suffix>
              <span class="status-badge" :class="resourceStatus.rdsStatus">
                {{ resourceStatus.rdsStatus }}
              </span>
            </template>
          </el-statistic>
        </el-col>
        <el-col :xs="24" :sm="12" :md="6" class="status-item">
          <el-statistic
            :value="resourceStatus.ossCount"
            title="OSS存储桶"
            class="status-stat"
          >
            <template #suffix>
              <span class="status-badge" :class="resourceStatus.ossStatus">
                {{ resourceStatus.ossStatus }}
              </span>
            </template>
          </el-statistic>
        </el-col>
        <el-col :xs="24" :sm="12" :md="6" class="status-item">
          <el-statistic
            :value="resourceStatus.alertCount"
            title="告警数量"
            class="status-stat"
          >
            <template #suffix>
              <span class="status-badge" :class="resourceStatus.alertStatus">
                {{ resourceStatus.alertStatus }}
              </span>
            </template>
          </el-statistic>
        </el-col>
      </el-row>
    </el-card>

    <el-card class="recent-activities">
      <template #header>
        <div class="card-header">
          <span>最近操作记录</span>
        </div>
      </template>
      <el-table :data="recentActivities" style="width: 100%">
        <el-table-column prop="time" label="时间" width="180" />
        <el-table-column prop="user" label="操作人" width="120" />
        <el-table-column prop="action" label="操作" />
        <el-table-column prop="resource" label="资源" width="200" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="scope.row.status === '成功' ? 'success' : 'danger'">
              {{ scope.row.status }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Cpu, Document, Folder, UserFilled, Bell, Wand2, Refresh } from '@element-plus/icons-vue'

// 资源状态
const resourceStatus = ref({
  ecsCount: 0,
  ecsStatus: '正常',
  rdsCount: 0,
  rdsStatus: '正常',
  ossCount: 0,
  ossStatus: '正常',
  alertCount: 0,
  alertStatus: '正常'
})

// 最近操作记录
const recentActivities = ref([
  {
    time: '2026-02-24 10:00:00',
    user: 'admin',
    action: '启动ECS实例',
    resource: 'ecs-123456',
    status: '成功'
  },
  {
    time: '2026-02-24 09:30:00',
    user: 'admin',
    action: '创建RDS实例',
    resource: 'rds-789012',
    status: '成功'
  }
])

// 刷新状态
const refreshStatus = () => {
  // 模拟刷新操作
  console.log('刷新资源状态')
  // 这里可以调用API获取真实的资源状态
}

// 组件挂载时初始化
onMounted(() => {
  refreshStatus()
})
</script>

<style scoped>
.home-container {
  padding: 20px 0;
}

.welcome-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.welcome-content p {
  margin-bottom: 20px;
  font-size: 16px;
}

.feature-grid {
  margin-top: 20px;
}

.feature-item {
  margin-bottom: 20px;
}

.feature-card {
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 30px 20px;
  text-align: center;
  transition: all 0.3s ease;
}

.feature-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1);
}

.feature-icon {
  font-size: 48px;
  margin-bottom: 20px;
  color: #409EFF;
}

.feature-card h3 {
  margin-bottom: 10px;
  font-size: 18px;
  font-weight: bold;
}

.feature-card p {
  color: #666;
  font-size: 14px;
}

.status-card {
  margin-bottom: 20px;
}

.status-item {
  margin-bottom: 20px;
}

.status-stat {
  background-color: #f5f7fa;
  padding: 20px;
  border-radius: 8px;
}

.status-badge {
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 12px;
  font-weight: bold;
}

.status-badge.正常 {
  background-color: #f0f9eb;
  color: #67c23a;
}

.status-badge.警告 {
  background-color: #fdf6ec;
  color: #e6a23c;
}

.status-badge.异常 {
  background-color: #fef0f0;
  color: #f56c6c;
}

.recent-activities {
  margin-bottom: 20px;
}
</style>