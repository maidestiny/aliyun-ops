<template>
  <div class="workorder-view page-view">
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon total">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2" /></svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.total }}</div>
          <div class="stat-label">全部工单</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon pending">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10" /><polyline points="12 6 12 12 16 14" /></svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.pending }}</div>
          <div class="stat-label">待分派</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon processing">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z" /></svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.processing }}</div>
          <div class="stat-label">处理中</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon closed">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" /><polyline points="22 4 12 14.01 9 11.01" /></svg>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.closed }}</div>
          <div class="stat-label">已关闭</div>
        </div>
      </div>
    </div>

    <div class="tab-bar">
      <div v-for="t in tabs" :key="t.key" class="tab-item" :class="{ active: activeTab === t.key }" @click="activeTab = t.key; page = 1; loadOrders()">
        {{ t.label }}
      </div>
    </div>

    <div class="action-bar">
      <div class="left-actions">
        <button class="action-btn primary create-btn" @click="showCreateDialog = true">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" width="16" height="16"><line x1="12" y1="5" x2="12" y2="19" /><line x1="5" y1="12" x2="19" y2="12" /></svg>
          创建工单
        </button>
        <el-select v-model="filterCategory" placeholder="分类" clearable @change="page = 1; loadOrders()">
          <el-option label="全部分类" value="" />
          <el-option label="故障" value="fault" />
          <el-option label="变更" value="change" />
          <el-option label="咨询" value="consult" />
          <el-option label="其他" value="other" />
        </el-select>
        <el-select v-model="filterPriority" placeholder="优先级" clearable @change="page = 1; loadOrders()">
          <el-option label="全部优先级" value="" />
          <el-option label="紧急" value="urgent" />
          <el-option label="高" value="high" />
          <el-option label="中" value="medium" />
          <el-option label="低" value="low" />
        </el-select>
      </div>
      <div class="right-actions">
        <div class="search-box">
          <input v-model="keyword" class="search-input" placeholder="搜索工单..." @keyup.enter="page = 1; loadOrders()" />
          <button class="search-btn" @click="page = 1; loadOrders()">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8" /><line x1="21" y1="21" x2="16.65" y2="16.65" /></svg>
          </button>
        </div>
      </div>
    </div>

    <div class="table-container">
      <table class="data-table">
        <thead>
          <tr>
            <th>工单编号</th>
            <th>标题</th>
            <th>分类</th>
            <th>优先级</th>
            <th>状态</th>
            <th>提单人</th>
            <th>负责人</th>
            <th>创建时间</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="order in orders" :key="order.id">
            <td class="id-col"><span class="order-id" @click="showDetail(order)">WO-{{ String(order.id).padStart(3, '0') }}</span></td>
            <td><span class="order-title" @click="showDetail(order)">{{ order.title }}</span></td>
            <td><span :class="'tag tag-category tag-' + order.category">{{ getCategoryLabel(order.category) }}</span></td>
            <td><span :class="'priority priority-' + order.priority">{{ getPriorityLabel(order.priority) }}</span></td>
            <td><span :class="'status-badge wo-' + order.status">{{ getStatusLabel(order.status) }}</span></td>
            <td>{{ order.creator_name }}</td>
            <td>{{ order.assignee_name || '-' }}</td>
            <td>{{ formatTime(order.created_at) }}</td>
            <td>
              <div class="action-buttons">
                <button v-if="order.status === 'pending'" class="icon-btn success" @click="claimOrder(order)" title="认领">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" /><circle cx="8.5" cy="7" r="4" /><line x1="20" y1="8" x2="20" y2="14" /><line x1="23" y1="11" x2="17" y2="11" /></svg>
                </button>
                <button v-if="order.status === 'pending' && currentUser.role === 'admin'" class="icon-btn" @click="showAssignDialog(order)" title="分派">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" /><circle cx="8.5" cy="7" r="4" /><polyline points="17 11 19 13 23 9" /></svg>
                </button>
                <button v-if="order.status === 'processing' && (order.assignee_id === currentUser.id || currentUser.role === 'admin')" class="icon-btn" @click="completeOrder(order)" title="标记完成">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" /><polyline points="22 4 12 14.01 9 11.01" /></svg>
                </button>
                <button v-if="order.status === 'closed' && currentUser.role === 'admin'" class="icon-btn warning" @click="reopenOrder(order)" title="重新打开">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="23 4 23 10 17 10" /><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10" /></svg>
                </button>
              </div>
            </td>
          </tr>
          <tr v-if="orders.length === 0">
            <td colspan="9" class="empty-state">暂无工单数据</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="pagination" v-if="total > 0">
      <div class="pagination-left">
        <span class="pagination-info">共 {{ total }} 条</span>
      </div>
      <div class="pagination-right">
        <button class="page-btn" :disabled="page === 1" @click="page--; loadOrders()">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="15 18 9 12 15 6" /></svg>
        </button>
        <span class="page-info">{{ page }} / {{ totalPages }}</span>
        <button class="page-btn" :disabled="page === totalPages" @click="page++; loadOrders()">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="9 18 15 12 9 6" /></svg>
        </button>
      </div>
    </div>

    <!-- 创建工单弹窗 -->
    <el-dialog v-model="showCreateDialog" title="创建工单" width="550px">
      <el-form :model="createForm" label-position="top">
        <el-form-item label="标题" required>
          <el-input v-model="createForm.title" placeholder="请输入工单标题" />
        </el-form-item>
        <el-form-item label="分类" required>
          <el-select v-model="createForm.category" placeholder="请选择分类" style="width: 100%">
            <el-option label="故障" value="fault" />
            <el-option label="变更" value="change" />
            <el-option label="咨询" value="consult" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="优先级" required>
          <el-select v-model="createForm.priority" placeholder="请选择优先级" style="width: 100%">
            <el-option label="紧急" value="urgent" />
            <el-option label="高" value="high" />
            <el-option label="中" value="medium" />
            <el-option label="低" value="low" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述" required>
          <el-input v-model="createForm.description" type="textarea" :rows="4" placeholder="请详细描述问题或需求" />
        </el-form-item>
        <el-form-item label="关联资源（可选）">
          <div style="display: flex; gap: 12px">
            <el-select v-model="createForm.resourceType" placeholder="资源类型" style="width: 120px">
              <el-option label="ECS" value="ecs" />
              <el-option label="RDS" value="rds" />
              <el-option label="OSS" value="oss" />
            </el-select>
            <el-input v-model="createForm.resourceId" placeholder="资源ID（如 i-bp1xxx）" />
          </div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="createOrder">创建</el-button>
      </template>
    </el-dialog>

    <!-- 工单详情弹窗 -->
    <el-dialog v-model="showDetailDialog" :title="detailOrder ? '工单详情 WO-' + String(detailOrder.id).padStart(3, '0') : ''" width="700px">
      <div v-if="detailOrder" class="detail-content">
        <div class="detail-section">
          <div class="detail-row">
            <span class="detail-label">标题</span>
            <span class="detail-value">{{ detailOrder.title }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">分类</span>
            <span class="detail-value">{{ getCategoryLabel(detailOrder.category) }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">优先级</span>
            <span class="detail-value" :class="'priority-' + detailOrder.priority">{{ getPriorityLabel(detailOrder.priority) }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">状态</span>
            <span class="detail-value"><span :class="'status-badge wo-' + detailOrder.status">{{ getStatusLabel(detailOrder.status) }}</span></span>
          </div>
          <div class="detail-row">
            <span class="detail-label">提单人</span>
            <span class="detail-value">{{ detailOrder.creator_name }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">负责人</span>
            <span class="detail-value">{{ detailOrder.assignee_name || '未分派' }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">关联资源</span>
            <span class="detail-value">{{ detailOrder.resource_type ? detailOrder.resource_type.toUpperCase() + ': ' + detailOrder.resource_id : '无' }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">创建时间</span>
            <span class="detail-value">{{ detailOrder.created_at }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">描述</span>
            <span class="detail-value" style="white-space: pre-wrap">{{ detailOrder.description }}</span>
          </div>
        </div>
        <div class="comments-section">
          <h4 class="comments-title">处理日志</h4>
          <div v-for="c in detailComments" :key="c.id" class="comment-item">
            <div class="comment-header">
              <span class="comment-user">{{ c.user_name }}</span>
              <span class="comment-time">{{ c.created_at }}</span>
            </div>
            <div class="comment-body">{{ c.content }}</div>
          </div>
          <div class="comment-input">
            <el-input v-model="newComment" type="textarea" :rows="3" placeholder="添加处理日志..." />
            <el-button type="primary" style="margin-top: 8px" @click="addComment">提交</el-button>
          </div>
        </div>
      </div>
    </el-dialog>

    <!-- 分派弹窗 -->
    <el-dialog v-model="showAssignDialogFlag" title="分派工单" width="400px">
      <el-select v-model="assignUserId" placeholder="选择处理人" style="width: 100%">
        <el-option label="admin" :value="1" />
        <el-option label="user" :value="2" />
      </el-select>
      <template #footer>
        <el-button @click="showAssignDialogFlag = false">取消</el-button>
        <el-button type="primary" @click="assignOrder">分派</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import '../../styles/common.css'
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const API_BASE = 'http://<INTERNAL_HOST>:8001'

const currentUser = computed(() => {
  try {
    return JSON.parse(localStorage.getItem('userInfo') || '{}')
  } catch { return {} }
})

const orders = ref([])
const stats = ref({ total: 0, pending: 0, processing: 0, closed: 0 })
const activeTab = ref('all')
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)
const filterCategory = ref('')
const filterPriority = ref('')
const keyword = ref('')
const showCreateDialog = ref(false)
const showAssignDialogFlag = ref(false)
const createForm = ref({ title: '', description: '', category: 'other', priority: 'medium', resourceType: '', resourceId: '' })
const showDetailDialog = ref(false)
const detailOrder = ref(null)
const detailComments = ref([])
const newComment = ref('')
const assignUserId = ref(null)
const assignOrderId = ref(null)

const tabs = [
  { key: 'all', label: '全部工单' },
  { key: 'pending', label: '待分派' },
  { key: 'processing', label: '处理中' },
  { key: 'assigned_to_me', label: '我负责的' },
  { key: 'created_by_me', label: '我提交的' },
  { key: 'closed', label: '已关闭' },
]

const totalPages = computed(() => Math.max(1, Math.ceil(total.value / pageSize.value)))

const categoryMap = { fault: '故障', change: '变更', consult: '咨询', other: '其他' }
const priorityMap = { urgent: '紧急', high: '高', medium: '中', low: '低' }
const statusMap = { pending: '待分派', processing: '处理中', closed: '已关闭' }

const getCategoryLabel = (v) => categoryMap[v] || v
const getPriorityLabel = (v) => priorityMap[v] || v
const getStatusLabel = (v) => statusMap[v] || v

const formatTime = (t) => {
  if (!t) return '-'
  const d = new Date(t)
  const now = new Date()
  const diff = (now - d) / 1000
  if (diff < 60) return '刚刚'
  if (diff < 3600) return Math.floor(diff / 60) + '分钟前'
  if (diff < 86400) return Math.floor(diff / 3600) + '小时前'
  return d.toLocaleDateString('zh-CN')
}

async function getToken() {
  return localStorage.getItem('token') || ''
}

async function apiGet(url) {
  const token = await getToken()
  const res = await fetch(API_BASE + url, { headers: { Authorization: 'Bearer ' + token } })
  return res.json()
}

async function apiPost(url, body) {
  const token = await getToken()
  const res = await fetch(API_BASE + url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + token },
    body: JSON.stringify(body),
  })
  return res.json()
}

async function loadStats() {
  const res = await apiGet('/api/workorders/list?page=1&page_size=1')
  if (res.code === 200) stats.value.total = res.data.total
  const [pendingRes, processingRes, closedRes] = await Promise.all([
    apiGet('/api/workorders/list?page=1&page_size=1&status=pending'),
    apiGet('/api/workorders/list?page=1&page_size=1&status=processing'),
    apiGet('/api/workorders/list?page=1&page_size=1&status=closed'),
  ])
  if (pendingRes.code === 200) stats.value.pending = pendingRes.data.total
  if (processingRes.code === 200) stats.value.processing = processingRes.data.total
  if (closedRes.code === 200) stats.value.closed = closedRes.data.total
}

async function loadOrders() {
  let url = `/api/workorders/list?page=${page.value}&page_size=${pageSize.value}`
  if (filterCategory.value) url += `&category=${filterCategory.value}`
  if (filterPriority.value) url += `&priority=${filterPriority.value}`
  if (keyword.value) url += `&keyword=${encodeURIComponent(keyword.value)}`

  if (['pending', 'processing', 'closed'].includes(activeTab.value)) {
    url += `&status=${activeTab.value}`
  } else if (activeTab.value === 'assigned_to_me') {
    url += '&tab=assigned_to_me'
  } else if (activeTab.value === 'created_by_me') {
    url += '&tab=created_by_me'
  }

  const res = await apiGet(url)
  if (res.code === 200) {
    orders.value = res.data.items
    total.value = res.data.total
    page.value = res.data.page
  } else {
    ElMessage.error(res.message || '加载工单失败')
  }
}

function refresh() {
  loadOrders()
  loadStats()
}

async function claimOrder(order) {
  try {
    await ElMessageBox.confirm('确认认领此工单？', '认领工单', { type: 'info' })
  } catch { return }
  const res = await apiPost(`/api/workorders/${order.id}/claim`)
  if (res.code === 200) {
    ElMessage.success('认领成功')
    refresh()
  } else {
    ElMessage.error(res.message)
  }
}

async function completeOrder(order) {
  try {
    await ElMessageBox.confirm('确认完成此工单？', '完成工单', { type: 'success' })
  } catch { return }
  const res = await apiPost(`/api/workorders/${order.id}/complete`)
  if (res.code === 200) {
    ElMessage.success('工单已关闭')
    refresh()
  } else {
    ElMessage.error(res.message)
  }
}

async function reopenOrder(order) {
  try {
    await ElMessageBox.confirm('确认重新打开此工单？', '重新打开', { type: 'warning' })
  } catch { return }
  const res = await apiPost(`/api/workorders/${order.id}/reopen`)
  if (res.code === 200) {
    ElMessage.success('工单已重新打开')
    refresh()
  } else {
    ElMessage.error(res.message)
  }
}

async function createOrder() {
  if (!createForm.value.title || !createForm.value.description) {
    ElMessage.warning('请填写标题和描述')
    return
  }
  const body = {
    title: createForm.value.title,
    description: createForm.value.description,
    category: createForm.value.category,
    priority: createForm.value.priority,
  }
  if (createForm.value.resourceType) body.resource_type = createForm.value.resourceType
  if (createForm.value.resourceId) body.resource_id = createForm.value.resourceId

  const res = await apiPost('/api/workorders/create', body)
  if (res.code === 200) {
    ElMessage.success('工单创建成功')
    showCreateDialog.value = false
    createForm.value = { title: '', description: '', category: 'other', priority: 'medium', resourceType: '', resourceId: '' }
    refresh()
  } else {
    ElMessage.error(res.message)
  }
}

async function showDetail(order) {
  const res = await apiGet(`/api/workorders/${order.id}`)
  if (res.code === 200) {
    detailOrder.value = res.data
    detailComments.value = res.data.comments || []
    showDetailDialog.value = true
  } else {
    ElMessage.error(res.message || '获取工单详情失败')
  }
}

async function addComment() {
  if (!newComment.value.trim()) return
  const res = await apiPost(`/api/workorders/${detailOrder.value.id}/comments`, { content: newComment.value })
  if (res.code === 200) {
    ElMessage.success('评论成功')
    newComment.value = ''
    detailComments.value.push(res.data)
    refresh()
  } else {
    ElMessage.error(res.message)
  }
}

function showAssignDialog(order) {
  assignOrderId.value = order.id
  assignUserId.value = null
  showAssignDialogFlag.value = true
}

async function assignOrder() {
  if (!assignUserId.value) {
    ElMessage.warning('请选择处理人')
    return
  }
  const res = await apiPost(`/api/workorders/${assignOrderId.value}/assign`, { assignee_id: assignUserId.value })
  if (res.code === 200) {
    ElMessage.success('分派成功')
    showAssignDialogFlag.value = false
    refresh()
  } else {
    ElMessage.error(res.message)
  }
}

onMounted(() => {
  loadStats()
  loadOrders()
})
</script>

<style scoped>
/* Workorder-specific stat icon colors */
.stat-icon.total { background: linear-gradient(135deg, rgba(64, 158, 255, 0.2) 0%, rgba(64, 158, 255, 0.1) 100%); color: #409eff; }
.stat-icon.pending { background: linear-gradient(135deg, rgba(230, 162, 60, 0.2) 0%, rgba(230, 162, 60, 0.1) 100%); color: #e6a23c; }
.stat-icon.processing { background: linear-gradient(135deg, rgba(64, 158, 255, 0.2) 0%, rgba(64, 158, 255, 0.1) 100%); color: #409eff; }
.stat-icon.closed { background: linear-gradient(135deg, rgba(103, 194, 58, 0.2) 0%, rgba(103, 194, 58, 0.1) 100%); color: #67c23a; }

/* Tab bar - underline style */
.tab-bar {
  display: flex;
  gap: 0;
  padding: 0 0 16px 0;
  border-bottom: 1px solid #e4e7ed;
  overflow-x: auto;
}

.tab-item {
  padding: 10px 20px;
  color: #606266;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  white-space: nowrap;
  border-bottom: 2px solid transparent;
  margin-bottom: -1px;
}

.tab-item:hover {
  color: #409eff;
}

.tab-item.active {
  color: #409eff;
  border-bottom-color: #409eff;
}

/* Tags */
.tag { padding: 4px 10px; border-radius: 6px; font-size: 12px; font-weight: 500; }
.tag-category.fault { background: rgba(245, 108, 108, 0.1); color: #f56c6c; }
.tag-category.change { background: rgba(64, 158, 255, 0.1); color: #409eff; }
.tag-category.consult { background: rgba(103, 194, 58, 0.1); color: #67c23a; }
.tag-category.other { background: rgba(192, 196, 204, 0.1); color: #909399; }

/* Priority */
.priority-urgent { color: #f56c6c; font-weight: 600; }
.priority-high { color: #e6a23c; font-weight: 600; }
.priority-medium { color: #409eff; }
.priority-low { color: #909399; }

/* Workorder status badges */
.wo-pending { background: rgba(230, 162, 60, 0.15); color: #e6a23c; }
.wo-processing { background: rgba(64, 158, 255, 0.15); color: #409eff; }
.wo-closed { background: rgba(192, 196, 204, 0.15); color: #909399; }

/* Table cells */
.id-col .order-id { font-family: 'Monaco', 'Menlo', monospace; font-size: 13px; color: #409eff; cursor: pointer; }
.order-title { cursor: pointer; }
.order-title:hover { color: #409eff; }

/* Pagination & misc */
.pagination-right { display: flex; align-items: center; gap: 12px; }
.page-info { font-size: 14px; color: #606266; }
.empty-state { text-align: center; padding: 40px; color: #c0c4cc; }

/* Create button - compact style */
.create-btn {
  padding: 0 16px !important;
  font-size: 13px !important;
  display: inline-flex !important;
  align-items: center !important;
  justify-content: center !important;
  gap: 6px !important;
  height: 36px !important;
  white-space: nowrap !important;
  min-width: auto !important;
  width: auto !important;
  flex-shrink: 0 !important;
}

.create-btn svg {
  width: 16px !important;
  height: 16px !important;
  flex-shrink: 0 !important;
}

/* Detail dialog */
.detail-section { margin-bottom: 16px; }
.detail-row { display: flex; padding: 10px 0; border-bottom: 1px solid #ebeef5; }
.detail-label { width: 90px; font-size: 14px; color: #909399; flex-shrink: 0; }
.detail-value { flex: 1; font-size: 14px; color: #303133; }

/* Comments */
.comments-section { margin-top: 20px; }
.comments-title { font-size: 16px; font-weight: 600; color: #303133; margin-bottom: 12px; }
.comment-item { padding: 12px 0; border-bottom: 1px solid #ebeef5; }
.comment-header { display: flex; justify-content: space-between; margin-bottom: 6px; }
.comment-user { font-weight: 600; color: #409eff; font-size: 13px; }
.comment-time { color: #c0c4cc; font-size: 12px; }
.comment-body { font-size: 14px; color: #606266; white-space: pre-wrap; }
.comment-input { margin-top: 16px; }
</style>
