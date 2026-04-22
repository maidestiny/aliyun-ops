<template>
  <div class="oss-view page-view">
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon total">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M4 4C4 2.89543 4.89543 2 6 2H18C19.1046 2 20 2.89543 20 4V20C20 21.1046 19.1046 22 18 22H6C4.89543 22 4 21.1046 4 20V4Z" stroke="currentColor" stroke-width="2"/>
            <path d="M8 8H16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <path d="M8 12H16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <path d="M8 16H12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.totalBuckets }}</div>
          <div class="stat-label">存储桶数量</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon running">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M21 16V8C21 6.89543 20.1046 6 19 6H5C3.89543 6 3 6.89543 3 8V16C3 17.1046 3.89543 18 5 18H19C20.1046 18 21 17.1046 21 16Z" stroke="currentColor" stroke-width="2"/>
            <path d="M7 6V4C7 3.44772 7.44772 3 8 3H16C16.5523 3 17 3.44772 17 4V6" stroke="currentColor" stroke-width="2"/>
            <circle cx="12" cy="12" r="3" stroke="currentColor" stroke-width="2"/>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.totalSize }}</div>
          <div class="stat-label">总存储容量</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon warning">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M13 2L3 14H12L11 22L21 10H12L13 2Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.totalObjects }}</div>
          <div class="stat-label">对象数量</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon danger">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 22C17.5228 22 22 17.5228 22 12C22 6.47715 17.5228 2 12 2C6.47715 2 2 6.47715 2 12C2 17.5228 6.47715 22 12 22Z" stroke="currentColor" stroke-width="2"/>
            <path d="M12 8V12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <circle cx="12" cy="16" r="1" fill="currentColor"/>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.publicBuckets }}</div>
          <div class="stat-label">公开存储桶</div>
        </div>
      </div>
    </div>

    <div class="action-bar">
      <div class="left-actions">
        <button class="action-btn primary" @click="handleCreate">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <line x1="12" y1="5" x2="12" y2="19" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <line x1="5" y1="12" x2="19" y2="12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
          创建存储桶
        </button>
        <button class="action-btn" @click="handleRefresh">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M23 4V10H17" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M1 20V14H7" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M3.51 9.00001C4.01717 7.56679 4.87913 6.28542 6.01547 5.27543C7.1518 4.26545 8.52547 3.55977 10.0083 3.22427C11.4911 2.88877 13.0348 2.93436 14.4952 3.35679C15.9556 3.77922 17.2853 4.56473 18.36 5.64001L23 10M1 14L5.64 18.36C6.71475 19.4353 8.04437 20.2208 9.50481 20.6432C10.9652 21.0657 12.5089 21.1113 13.9917 20.7758C15.4745 20.4403 16.8482 19.7346 17.9845 18.7246C19.1209 17.7146 19.9828 16.4332 20.49 15" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          刷新
        </button>
      </div>
      <div class="right-actions">
        <el-select 
          v-model="storageFilter" 
          placeholder="存储类型" 
          class="filter-select"
          clearable
        >
          <el-option label="全部类型" value="" />
          <el-option label="标准存储" value="Standard" />
          <el-option label="低频存储" value="IA" />
          <el-option label="归档存储" value="Archive" />
        </el-select>
      </div>
    </div>

    <div class="table-container">
      <table class="data-table">
        <thead>
          <tr>
            <th class="checkbox-col">
              <input type="checkbox" v-model="selectAll" @change="handleSelectAll" />
            </th>
            <th>存储桶名称</th>
            <th>区域</th>
            <th>存储类型</th>
            <th>访问权限</th>
            <th>存储容量</th>
            <th>对象数量</th>
            <th>创建时间</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="bucket in filteredBuckets" :key="bucket.name">
            <td class="checkbox-col">
              <input type="checkbox" v-model="selectedBuckets" :value="bucket.name" />
            </td>
            <td class="id-col">{{ bucket.name }}</td>
            <td>{{ bucket.region }}</td>
            <td>
              <span class="type-tag">{{ getStorageTypeText(bucket.storageClass) }}</span>
            </td>
            <td>
              <span class="status-badge" :class="getAclClass(bucket.acl)">
                <span class="status-dot"></span>
                {{ bucket.acl }}
              </span>
            </td>
            <td>{{ bucket.size }}</td>
            <td>{{ bucket.objectCount }}</td>
            <td>{{ bucket.creationDate }}</td>
            <td>
              <div class="action-buttons">
                <button class="icon-btn" title="管理" @click="handleManage(bucket)">
                  <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
                    <line x1="12" y1="16" x2="12" y2="12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                    <circle cx="12" cy="8" r="1" fill="currentColor"/>
                  </svg>
                </button>
                <button class="icon-btn success" title="权限设置" @click="handlePermission(bucket)">
                  <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <rect x="3" y="11" width="18" height="11" rx="2" ry="2" stroke="currentColor" stroke-width="2"/>
                    <path d="M7 11V7C7 5.67392 7.52678 4.40215 8.46447 3.46447C9.40215 2.52678 10.6739 2 12 2C13.3261 2 14.5979 2.52678 15.5355 3.46447C16.4732 4.40215 17 5.67392 17 7V11" stroke="currentColor" stroke-width="2"/>
                  </svg>
                </button>
                <button class="icon-btn danger" title="删除" @click="handleDelete(bucket)">
                  <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M3 6H5H21" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    <path d="M8 6V4C8 3.46957 8.21071 2.96086 8.58579 2.58579C8.96086 2.21071 9.46957 2 10 2H14C14.5304 2 15.0391 2.21071 15.4142 2.58579C15.7893 2.96086 16 3.46957 16 4V6M19 6V20C19 20.5304 18.7893 21.0391 18.4142 21.4142C18.0391 21.7893 17.5304 22 17 22H7C6.46957 22 5.96086 21.7893 5.58579 21.4142C5.21071 21.0391 5 20.5304 5 20V6H19Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  </svg>
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>

      <div v-if="filteredBuckets.length === 0" class="empty-state">
        <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M4 4C4 2.89543 4.89543 2 6 2H18C19.1046 2 20 2.89543 20 4V20C20 21.1046 19.1046 22 18 22H6C4.89543 22 4 21.1046 4 20V4Z" stroke="currentColor" stroke-width="2"/>
          <path d="M8 8H16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          <path d="M8 12H16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
        <p>暂无OSS存储桶数据</p>
      </div>
    </div>

    <div class="pagination">
      <span class="pagination-info">共 {{ filteredBuckets.length }} 条记录</span>
      <div class="pagination-controls">
        <button class="page-btn" :disabled="currentPage === 1" @click="currentPage--">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M15 18L9 12L15 6" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </button>
        <span class="page-number">{{ currentPage }} / {{ totalPages }}</span>
        <button class="page-btn" :disabled="currentPage === totalPages" @click="currentPage++">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M9 18L15 12L9 6" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import '../../styles/common.css'
import { globalSearch } from '../../store'

const searchText = ref('')
const storageFilter = ref('')
const selectAll = ref(false)
const selectedBuckets = ref([])
const currentPage = ref(1)
const pageSize = ref(10)

const stats = ref({
  totalBuckets: 6,
  totalSize: '256.8 GB',
  totalObjects: '12.5K',
  publicBuckets: 1
})

const ossBuckets = ref([
  {
    name: 'aliyun-ops-prod',
    region: 'cn-hangzhou',
    storageClass: 'Standard',
    acl: '私有',
    size: '128.5 GB',
    objectCount: 5234,
    creationDate: '2024-01-15'
  },
  {
    name: 'aliyun-ops-backup',
    region: 'cn-shanghai',
    storageClass: 'IA',
    acl: '私有',
    size: '85.2 GB',
    objectCount: 3456,
    creationDate: '2024-02-20'
  },
  {
    name: 'aliyun-ops-static',
    region: 'cn-hangzhou',
    storageClass: 'Standard',
    acl: '公共读',
    size: '12.3 GB',
    objectCount: 1823,
    creationDate: '2024-03-10'
  },
  {
    name: 'aliyun-ops-archive',
    region: 'cn-beijing',
    storageClass: 'Archive',
    acl: '私有',
    size: '30.8 GB',
    objectCount: 2012,
    creationDate: '2024-01-01'
  }
])

const filteredBuckets = computed(() => {
  let result = ossBuckets.value
  
  if (globalSearch.value) {
    const search = globalSearch.value.toLowerCase()
    result = result.filter(item => 
      item.name.toLowerCase().includes(search) ||
      (item.region && item.region.toLowerCase().includes(search)) ||
      (item.acl && item.acl.toLowerCase().includes(search)) ||
      (item.storageClass && item.storageClass.toLowerCase().includes(search))
    )
  }
  
  if (storageFilter.value) {
    result = result.filter(item => item.storageClass === storageFilter.value)
  }
  
  return result
})

const totalPages = computed(() => Math.ceil(filteredBuckets.value.length / pageSize.value))

const getStorageTypeText = (type) => {
  const typeMap = {
    'Standard': '标准存储',
    'IA': '低频存储',
    'Archive': '归档存储'
  }
  return typeMap[type] || type
}

const getAclClass = (acl) => {
  if (acl === '私有') return 'running'
  if (acl === '公共读') return 'warning'
  if (acl === '公共读写') return 'danger'
  return 'stopped'
}

const handleSelectAll = () => {
  if (selectAll.value) {
    selectedBuckets.value = filteredBuckets.value.map(item => item.name)
  } else {
    selectedBuckets.value = []
  }
}

const handleCreate = () => {
  ElMessage.info('创建存储桶功能开发中...')
}

const handleRefresh = () => {
  ElMessage.success('数据已刷新')
}

const handleManage = (bucket) => {
  ElMessage.info(`管理存储桶 ${bucket.name}`)
}

const handlePermission = (bucket) => {
  ElMessage.info(`设置存储桶 ${bucket.name} 权限`)
}

const handleDelete = (bucket) => {
  ElMessage.warning(`确认删除存储桶 ${bucket.name}?`)
}

onMounted(() => {
})
</script>

<style scoped>
.oss-view {
}
</style>
