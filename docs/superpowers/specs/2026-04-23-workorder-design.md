# 运维工单功能设计文档

## 1. 概述

### 1.1 目标

在 ZXT 运维平台中新增"运维工单"模块，为运维团队提供工单流程管理能力，覆盖从提单到关闭的完整生命周期。

### 1.2 核心决策

| 决策项 | 选择 | 理由 |
|--------|------|------|
| 资源关联 | 弱关联 | 工单可选关联 ECS/RDS/OSS，也支持纯文本工单（咨询、流程审批等） |
| 分派方式 | 自动+手动 | 支持认领（自动分派）和 admin 手动指派两种模式 |
| 审核环节 | 无审核 | 处理人标记完成即关闭，适合小团队高效场景 |
| 告警联动 | 仅手动创建 | 不与监控告警自动联动，降低实现复杂度 |
| 页面结构 | 单页面+Tab切换 | 与 ECS/RDS 页面风格一致，5 个 Tab 是同一列表的 5 种过滤视图 |

### 1.3 生命周期

```
提单 → 分派 → 处理 → 关闭
 ↓       ↓       ↓
待分派  处理中   已关闭
```

4 阶段精简流程：待分派 → 处理中 → 已关闭

---

## 2. 架构设计

### 2.1 整体架构

遵循现有项目分层架构：

```
前端 (Vue 3 + Element Plus)
  ├── views/workorder/WorkOrderView.vue  — 工单页面
  ├── router/index.js                    — 添加 /workorders 路由
  └── App.vue                            — 侧边栏添加菜单项

后端 (FastAPI + SQLAlchemy)
  ├── models/workorder.py                — WorkOrder + WorkOrderComment 模型
  ├── routers/workorder.py               — 工单 API 路由
  ├── services/workorder_service.py      — 工单业务逻辑
  └── main.py                            — 注册路由
```

### 2.2 权限模型

基于现有 admin/user 两角色体系：

| 操作 | admin | 普通用户 | 说明 |
|------|-------|---------|------|
| 创建工单 | ✅ | ✅ | 所有登录用户 |
| 认领工单 | ✅ | ✅ | 认领待分派工单，自己成为负责人 |
| 分派工单 | ✅ | ❌ | 手动指派给指定用户 |
| 标记完成 | ✅ | ✅(仅负责人) | 关闭自己负责的工单 |
| 重新打开 | ✅ | ❌ | 仅 admin 可重新打开已关闭工单 |
| 添加评论 | ✅ | ✅ | 所有登录用户可对任何工单添加评论 |
| 编辑工单 | ✅ | ✅(仅提单人) | 修改标题/描述/优先级等 |

---

## 3. 数据模型

### 3.1 WorkOrder 表 (work_orders)

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | Integer | PK, 自增 | 主键 |
| title | String(200) | NOT NULL | 工单标题 |
| description | Text | NOT NULL | 工单详细描述 |
| category | String(50) | NOT NULL, 默认 'other' | 分类：fault/change/consult/other |
| priority | String(20) | NOT NULL, 默认 'medium' | 优先级：urgent/high/medium/low |
| status | String(20) | NOT NULL, 默认 'pending' | 状态：pending/processing/closed |
| creator_id | Integer | FK→users.id, NOT NULL | 提单人 |
| assignee_id | Integer | FK→users.id, nullable | 负责人，待分派时为 null |
| resource_type | String(20) | nullable | 关联资源类型：ecs/rds/oss/null |
| resource_id | String(100) | nullable | 关联资源实例 ID |
| created_at | DateTime | 默认 now | 创建时间 |
| updated_at | DateTime | 默认 now, 更新时自动刷新 | 更新时间 |
| assigned_at | DateTime | nullable | 分派时间 |
| closed_at | DateTime | nullable | 关闭时间 |

**分类枚举**：
- `fault` — 故障：系统故障、服务异常等
- `change` — 变更：配置变更、资源调整等
- `consult` — 咨询：技术咨询、流程审批等
- `other` — 其他

**优先级枚举**：
- `urgent` — 紧急：影响核心业务，需立即处理
- `high` — 高：重要但不紧急
- `medium` — 中：常规优先级
- `low` — 低：可延后处理

### 3.2 WorkOrderComment 表 (work_order_comments)

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | Integer | PK, 自增 | 主键 |
| workorder_id | Integer | FK→work_orders.id, NOT NULL | 关联工单 |
| user_id | Integer | FK→users.id, NOT NULL | 评论人 |
| content | Text | NOT NULL | 评论/日志内容 |
| created_at | DateTime | 默认 now | 评论时间 |

---

## 4. API 设计

### 4.1 路由前缀：`/api/workorders`

所有端点需要 `Depends(get_current_user)` 认证。

#### 工单 CRUD

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | /api/workorders/list | 工单列表（分页+过滤） | 所有登录用户 |
| GET | /api/workorders/{id} | 工单详情（含评论列表） | 所有登录用户 |
| POST | /api/workorders/create | 创建工单 | 所有登录用户 |
| PUT | /api/workorders/{id} | 更新工单 | 提单人或 admin |

#### 工单状态流转

| 方法 | 路径 | 说明 | 权限 | 前置状态 |
|------|------|------|------|---------|
| POST | /api/workorders/{id}/assign | 分派工单（指定 assignee_id） | admin | pending |
| POST | /api/workorders/{id}/claim | 认领工单 | 所有登录用户 | pending |
| POST | /api/workorders/{id}/complete | 标记完成 | 负责人或 admin | processing |
| POST | /api/workorders/{id}/reopen | 重新打开 | admin | closed |

#### 工单评论

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | /api/workorders/{id}/comments | 获取评论列表 | 所有登录用户 |
| POST | /api/workorders/{id}/comments | 添加评论 | 所有登录用户 |

#### 列表过滤参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| page | int | 1 | 页码 |
| page_size | int | 20 | 每页条数 |
| status | string | — | 过滤状态：pending/processing/closed |
| category | string | — | 过滤分类：fault/change/consult/other |
| priority | string | — | 过滤优先级：urgent/high/medium/low |
| tab | string | — | 快捷过滤：all/assigned_to_me/created_by_me |
| keyword | string | — | 搜索标题或描述 |

#### 统一响应格式

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "items": [...],
    "total": 128,
    "page": 1,
    "page_size": 20
  }
}
```

---

## 5. 前端组件设计

### 5.1 页面结构

路由：`/workorders`，组件：`WorkOrderView.vue`

页面布局（从上到下）：

1. **统计卡片区**：全部 / 待分派 / 处理中 / 已关闭
2. **Tab 栏**：全部工单 / 待分派 / 处理中 / 我负责的 / 我提交的 / 已关闭
3. **操作栏**：创建工单按钮 + 分类/优先级筛选 + 搜索框
4. **工单列表表格**
5. **分页组件**

### 5.2 Tab 与统计卡片映射

| Tab | 过滤逻辑 | 对应统计卡片 |
|-----|---------|------------|
| 全部工单 | 无过滤 | 全部数量 |
| 待分派 | status=pending | 待分派数量 |
| 处理中 | status=processing | 处理中数量 |
| 我负责的 | tab=assigned_to_me | — |
| 我提交的 | tab=created_by_me | — |
| 已关闭 | status=closed | 已关闭数量 |

### 5.3 工单列表表格列

| 列 | 说明 |
|----|------|
| ID | 工单编号（WO-001 格式），可点击查看详情 |
| 标题 | 工单标题，可点击查看详情 |
| 分类 | 故障/变更/咨询/其他，用不同颜色 Tag |
| 优先级 | 紧急(红)/高(橙)/中(蓝)/低(灰)，颜色标识 |
| 状态 | pending/processing/closed，用 status-badge |
| 提单人 | 用户名 |
| 负责人 | 用户名，待分派时显示"—" |
| 创建时间 | 相对时间 |
| 操作 | 认领/分派/完成/重新打开（动态显示） |

### 5.4 创建工单弹窗

字段：
- **标题**（必填，输入框）
- **分类**（必填，下拉选择：故障/变更/咨询/其他）
- **优先级**（必填，下拉选择：紧急/高/中/低）
- **描述**（必填，多行文本框）
- **关联资源**（可选，资源类型下拉 + 资源ID输入框）

### 5.5 工单详情弹窗

上半部分 — 工单信息：
- 标题、分类、优先级、状态
- 提单人、负责人、创建时间、分派时间、关闭时间
- 关联资源（可跳转）
- 详细描述

下半部分 — 处理日志/评论：
- 时间线形式展示评论
- 底部输入框添加新评论

底部操作按钮（动态显示）：
- 待分派 → admin: "分派"按钮；所有人: "认领"按钮
- 处理中 → 负责人: "标记完成"按钮
- 已关闭 → admin: "重新打开"按钮

### 5.6 侧边栏菜单

在 `App.vue` 的 `allMenuItems` 中添加：

```
├── 运维工单 (/workorders)    [admin, user]
```

位置：放在"云监控"菜单之前，与 ECS/RDS/OSS 资源管理类菜单相邻。

---

## 6. 数据流

### 6.1 创建工单

```
用户点击"创建工单" → 弹窗填写表单 → POST /api/workorders/create
→ 后端验证数据 → 写入 work_orders 表（status=pending）
→ 返回新工单 → 前端刷新列表
```

### 6.2 分派工单

```
admin 点击"分派" → 弹窗选择负责人 → POST /api/workorders/{id}/assign
→ 后端验证权限+状态 → 更新 assignee_id, status=processing, assigned_at
→ 返回更新结果 → 前端刷新列表

用户点击"认领" → POST /api/workorders/{id}/claim
→ 后端验证状态 → 更新 assignee_id=当前用户, status=processing, assigned_at
→ 返回更新结果 → 前端刷新列表
```

### 6.3 完成工单

```
负责人点击"标记完成" → POST /api/workorders/{id}/complete
→ 后端验证权限+状态 → 更新 status=closed, closed_at=now
→ 返回更新结果 → 前端刷新列表
```

### 6.4 重新打开

```
admin 点击"重新打开" → POST /api/workorders/{id}/reopen
→ 后端验证权限+状态 → 更新 status=processing, closed_at=null
→ 返回更新结果 → 前端刷新列表
```

---

## 7. 错误处理

| 场景 | HTTP 状态码 | 错误信息 |
|------|-----------|---------|
| 工单不存在 | 404 | 工单不存在 |
| 无权限操作 | 403 | 无权限执行此操作 |
| 状态流转非法 | 400 | 工单当前状态不允许此操作 |
| 创建参数缺失 | 422 | FastAPI 自动验证 |
| 认领已被认领的工单 | 400 | 该工单已被其他人认领 |
| 数据库异常 | 500 | 服务器内部错误 |

---

## 8. 测试策略

- **后端单元测试**：WorkOrderService 各方法，覆盖状态流转边界条件
- **API 集成测试**：每个端点的正常/异常场景，权限验证
- **前端手动测试**：各 Tab 切换、创建/分派/认领/完成/重新打开完整流程
- **关键测试场景**：
  - 认领并发竞争（两人同时认领同一工单）
  - 权限边界（普通用户尝试分派/重新打开）
  - Tab 过滤组合（"我负责的" + 高优先级）

---

## 9. 依赖关系

### 9.1 现有依赖（无需新增）

- FastAPI + Uvicorn（后端框架）
- SQLAlchemy + PyMySQL（数据库 ORM）
- python-jose（JWT 认证，复用现有 get_current_user）
- Vue 3 + Element Plus（前端框架）
- common.css（共享样式，复用 stats-grid/action-bar/data-table 等）

### 9.2 新增文件

**后端**：
- `models/workorder.py` — 数据模型
- `routers/workorder.py` — API 路由
- `services/workorder_service.py` — 业务逻辑

**前端**：
- `views/workorder/WorkOrderView.vue` — 工单页面

**修改文件**：
- `backend/main.py` — 注册 workorder 路由
- `frontend/src/router/index.js` — 添加 /workorders 路由
- `frontend/src/App.vue` — 侧边栏添加菜单项
