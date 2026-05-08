# 运维工单功能实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在 ZXT 运维平台中新增运维工单模块，支持工单创建、分派、认领、完成、关闭的完整生命周期，包含统计卡片、Tab 过滤、列表展示、详情弹窗和评论功能。

**Architecture:** 遵循现有分层架构，后端新增 SQLAlchemy 数据模型 + Service 业务逻辑 + FastAPI 路由，前端新增单页面组件（统计卡片 + Tab + 表格 + 弹窗），复用 common.css 共享样式和 get_current_user 认证。

**Tech Stack:** FastAPI, SQLAlchemy, PyMySQL, Vue 3 (Composition API), Element Plus, Axios

**依赖设计文档:** `docs/superpowers/specs/2026-04-23-workorder-design.md`

---

## 文件结构总览

| 操作 | 文件 | 说明 |
|------|------|------|
| Create | `backend/models/workorder.py` | WorkOrder + WorkOrderComment 数据模型 |
| Create | `backend/services/workorder_service.py` | 工单业务逻辑 |
| Create | `backend/routers/workorder.py` | 工单 API 路由 |
| Modify | `backend/main.py` | 注册 workorder 路由 |
| Create | `frontend/src/views/workorder/WorkOrderView.vue` | 工单页面 |
| Modify | `frontend/src/router/index.js` | 添加 /workorders 路由 |
| Modify | `frontend/src/App.vue` | 侧边栏添加"运维工单"菜单项 |

---

### Task 1: 后端数据模型

**Files:**
- Create: `backend/models/workorder.py`

- [ ] **Step 1: 创建 WorkOrder 和 WorkOrderComment 数据模型**

创建 `backend/models/workorder.py`，定义两个 SQLAlchemy 模型：

```python
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from models.database import Base


class WorkOrder(Base):
    __tablename__ = "work_orders"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(50), nullable=False, default="other")
    priority = Column(String(20), nullable=False, default="medium")
    status = Column(String(20), nullable=False, default="pending")
    creator_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    assignee_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    resource_type = Column(String(20), nullable=True)
    resource_id = Column(String(100), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    assigned_at = Column(DateTime(timezone=True), nullable=True)
    closed_at = Column(DateTime(timezone=True), nullable=True)

    creator = relationship("User", foreign_keys=[creator_id])
    assignee = relationship("User", foreign_keys=[assignee_id])
    comments = relationship("WorkOrderComment", back_populates="workorder", order_by="WorkOrderComment.created_at")


class WorkOrderComment(Base):
    __tablename__ = "work_order_comments"

    id = Column(Integer, primary_key=True, index=True)
    workorder_id = Column(Integer, ForeignKey("work_orders.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    workorder = relationship("WorkOrder", back_populates="comments")
    user = relationship("User")
```

- [ ] **Step 2: 提交**

```bash
cd /home/zxt/ai-dev/aliyun-ops && git add backend/models/workorder.py && git commit -m "feat: add workorder data models"
```

---

### Task 2: 后端工单服务层

**Files:**
- Create: `backend/services/workorder_service.py`

- [ ] **Step 1: 创建 WorkOrderService，实现创建工单和列表查询**

创建 `backend/services/workorder_service.py`：

```python
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from models.workorder import WorkOrder, WorkOrderComment
from models.user import User
from datetime import datetime


class WorkOrderService:
    @staticmethod
    def create(db: Session, creator_id: int, title: str, description: str,
               category: str, priority: str, resource_type: Optional[str] = None,
               resource_id: Optional[str] = None) -> Dict[str, Any]:
        order = WorkOrder(
            title=title,
            description=description,
            category=category,
            priority=priority,
            creator_id=creator_id,
            resource_type=resource_type,
            resource_id=resource_id,
        )
        db.add(order)
        db.commit()
        db.refresh(order)
        return {"code": 200, "message": "工单创建成功", "data": WorkOrderService._to_dict(order)}

    @staticmethod
    def get_list(db: Session, user: User, page: int = 1, page_size: int = 20,
                 status: Optional[str] = None, category: Optional[str] = None,
                 priority: Optional[str] = None, tab: Optional[str] = None,
                 keyword: Optional[str] = None) -> Dict[str, Any]:
        query = db.query(WorkOrder)

        if tab == "assigned_to_me":
            query = query.filter(WorkOrder.assignee_id == user.id)
        elif tab == "created_by_me":
            query = query.filter(WorkOrder.creator_id == user.id)

        if status:
            query = query.filter(WorkOrder.status == status)
        if category:
            query = query.filter(WorkOrder.category == category)
        if priority:
            query = query.filter(WorkOrder.priority == priority)
        if keyword:
            query = query.filter(
                WorkOrder.title.contains(keyword) | WorkOrder.description.contains(keyword)
            )

        total = query.count()
        orders = query.order_by(WorkOrder.created_at.desc()) \
            .offset((page - 1) * page_size).limit(page_size).all()

        return {
            "code": 200,
            "message": "success",
            "data": {
                "items": [WorkOrderService._to_dict(o) for o in orders],
                "total": total,
                "page": page,
                "page_size": page_size,
            },
        }

    @staticmethod
    def get_detail(db: Session, order_id: int) -> Dict[str, Any]:
        order = db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
        if not order:
            return {"code": 404, "message": "工单不存在"}
        return {"code": 200, "message": "success", "data": WorkOrderService._to_dict(order)}

    @staticmethod
    def update(db: Session, order_id: int, user: User, **kwargs) -> Dict[str, Any]:
        order = db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
        if not order:
            return {"code": 404, "message": "工单不存在"}
        if order.creator_id != user.id and user.role != "admin":
            return {"code": 403, "message": "无权限编辑此工单"}

        allowed = {"title", "description", "category", "priority", "resource_type", "resource_id"}
        for key in allowed:
            if key in kwargs and kwargs[key] is not None:
                setattr(order, key, kwargs[key])

        db.commit()
        db.refresh(order)
        return {"code": 200, "message": "更新成功", "data": WorkOrderService._to_dict(order)}

    @staticmethod
    def assign(db: Session, order_id: int, assignee_id: int, user: User) -> Dict[str, Any]:
        if user.role != "admin":
            return {"code": 403, "message": "无权限分派工单"}
        order = db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
        if not order:
            return {"code": 404, "message": "工单不存在"}
        if order.status != "pending":
            return {"code": 400, "message": "工单当前状态不允许分派"}
        assignee = db.query(User).filter(User.id == assignee_id).first()
        if not assignee:
            return {"code": 404, "message": "指定的处理人不存在"}

        order.assignee_id = assignee_id
        order.status = "processing"
        order.assigned_at = datetime.utcnow()
        db.commit()
        db.refresh(order)
        return {"code": 200, "message": "分派成功", "data": WorkOrderService._to_dict(order)}

    @staticmethod
    def claim(db: Session, order_id: int, user: User) -> Dict[str, Any]:
        order = db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
        if not order:
            return {"code": 404, "message": "工单不存在"}
        if order.status != "pending":
            return {"code": 400, "message": "工单当前状态不允许认领"}
        if order.assignee_id and order.assignee_id != user.id:
            return {"code": 400, "message": "该工单已被其他人认领"}
        if order.assignee_id == user.id:
            return {"code": 400, "message": "您已认领此工单"}

        order.assignee_id = user.id
        order.status = "processing"
        order.assigned_at = datetime.utcnow()
        db.commit()
        db.refresh(order)
        return {"code": 200, "message": "认领成功", "data": WorkOrderService._to_dict(order)}

    @staticmethod
    def complete(db: Session, order_id: int, user: User) -> Dict[str, Any]:
        order = db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
        if not order:
            return {"code": 404, "message": "工单不存在"}
        if order.status != "processing":
            return {"code": 400, "message": "工单当前状态不允许完成"}
        if order.assignee_id != user.id and user.role != "admin":
            return {"code": 403, "message": "无权限完成此工单"}

        order.status = "closed"
        order.closed_at = datetime.utcnow()
        db.commit()
        db.refresh(order)
        return {"code": 200, "message": "工单已关闭", "data": WorkOrderService._to_dict(order)}

    @staticmethod
    def reopen(db: Session, order_id: int, user: User) -> Dict[str, Any]:
        if user.role != "admin":
            return {"code": 403, "message": "无权限重新打开工单"}
        order = db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
        if not order:
            return {"code": 404, "message": "工单不存在"}
        if order.status != "closed":
            return {"code": 400, "message": "工单当前状态不允许重新打开"}

        order.status = "processing"
        order.closed_at = None
        db.commit()
        db.refresh(order)
        return {"code": 200, "message": "工单已重新打开", "data": WorkOrderService._to_dict(order)}

    @staticmethod
    def add_comment(db: Session, order_id: int, user_id: int, content: str) -> Dict[str, Any]:
        order = db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
        if not order:
            return {"code": 404, "message": "工单不存在"}

        comment = WorkOrderComment(workorder_id=order_id, user_id=user_id, content=content)
        db.add(comment)
        db.commit()
        db.refresh(comment)
        return {"code": 200, "message": "评论成功", "data": WorkOrderService._comment_to_dict(comment)}

    @staticmethod
    def get_comments(db: Session, order_id: int) -> Dict[str, Any]:
        order = db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
        if not order:
            return {"code": 404, "message": "工单不存在"}

        comments = db.query(WorkOrderComment).filter(
            WorkOrderComment.workorder_id == order_id
        ).order_by(WorkOrderComment.created_at.asc()).all()

        return {
            "code": 200,
            "message": "success",
            "data": [WorkOrderService._comment_to_dict(c) for c in comments],
        }

    @staticmethod
    def _to_dict(order: WorkOrder) -> dict:
        return {
            "id": order.id,
            "title": order.title,
            "description": order.description,
            "category": order.category,
            "priority": order.priority,
            "status": order.status,
            "creator_id": order.creator_id,
            "creator_name": order.creator.username if order.creator else None,
            "assignee_id": order.assignee_id,
            "assignee_name": order.assignee.username if order.assignee else None,
            "resource_type": order.resource_type,
            "resource_id": order.resource_id,
            "created_at": str(order.created_at) if order.created_at else None,
            "updated_at": str(order.updated_at) if order.updated_at else None,
            "assigned_at": str(order.assigned_at) if order.assigned_at else None,
            "closed_at": str(order.closed_at) if order.closed_at else None,
            "comments": [WorkOrderService._comment_to_dict(c) for c in order.comments] if order.comments else [],
        }

    @staticmethod
    def _comment_to_dict(comment: WorkOrderComment) -> dict:
        return {
            "id": comment.id,
            "workorder_id": comment.workorder_id,
            "user_id": comment.user_id,
            "user_name": comment.user.username if comment.user else None,
            "content": comment.content,
            "created_at": str(comment.created_at) if comment.created_at else None,
        }
```

- [ ] **Step 2: 提交**

```bash
cd /home/zxt/ai-dev/aliyun-ops && git add backend/services/workorder_service.py && git commit -m "feat: add workorder service layer"
```

---

### Task 3: 后端工单路由

**Files:**
- Create: `backend/routers/workorder.py`
- Modify: `backend/main.py:4-4,41-41`

- [ ] **Step 1: 创建工单路由文件**

创建 `backend/routers/workorder.py`：

```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel

from models.database import get_db
from routers.auth import get_current_user
from models.user import User
from services.workorder_service import WorkOrderService

router = APIRouter()


class CreateOrderRequest(BaseModel):
    title: str
    description: str
    category: str = "other"
    priority: str = "medium"
    resource_type: Optional[str] = None
    resource_id: Optional[str] = None


class UpdateOrderRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    priority: Optional[str] = None
    resource_type: Optional[str] = None
    resource_id: Optional[str] = None


class AssignRequest(BaseModel):
    assignee_id: int


class CommentRequest(BaseModel):
    content: str


@router.get("/list")
def get_order_list(page: int = 1, page_size: int = 20, status: Optional[str] = None,
                   category: Optional[str] = None, priority: Optional[str] = None,
                   tab: Optional[str] = None, keyword: Optional[str] = None,
                   db: Session = Depends(get_db),
                   user: User = Depends(get_current_user)):
    return WorkOrderService.get_list(db, user, page, page_size, status, category, priority, tab, keyword)


@router.get("/{order_id}")
def get_order_detail(order_id: int, db: Session = Depends(get_db),
                     user: User = Depends(get_current_user)):
    return WorkOrderService.get_detail(db, order_id)


@router.post("/create")
def create_order(request: CreateOrderRequest, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    return WorkOrderService.create(db, user.id, request.title, request.description,
                                   request.category, request.priority,
                                   request.resource_type, request.resource_id)


@router.put("/{order_id}")
def update_order(order_id: int, request: UpdateOrderRequest, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    data = request.model_dump(exclude_unset=True)
    return WorkOrderService.update(db, order_id, user, **data)


@router.post("/{order_id}/assign")
def assign_order(order_id: int, request: AssignRequest, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    return WorkOrderService.assign(db, order_id, request.assignee_id, user)


@router.post("/{order_id}/claim")
def claim_order(order_id: int, db: Session = Depends(get_db),
                user: User = Depends(get_current_user)):
    return WorkOrderService.claim(db, order_id, user)


@router.post("/{order_id}/complete")
def complete_order(order_id: int, db: Session = Depends(get_db),
                   user: User = Depends(get_current_user)):
    return WorkOrderService.complete(db, order_id, user)


@router.post("/{order_id}/reopen")
def reopen_order(order_id: int, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    return WorkOrderService.reopen(db, order_id, user)


@router.get("/{order_id}/comments")
def get_comments(order_id: int, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    return WorkOrderService.get_comments(db, order_id)


@router.post("/{order_id}/comments")
def add_comment(order_id: int, request: CommentRequest, db: Session = Depends(get_db),
                user: User = Depends(get_current_user)):
    return WorkOrderService.add_comment(db, order_id, user.id, request.content)
```

- [ ] **Step 2: 在 main.py 中注册路由**

修改 `backend/main.py` 第 4 行（导入）：

```python
from routers import auth, ecs, rds, oss, monitor, captcha, workorder
```

修改 `backend/main.py` 第 41 行（注册路由），在 captcha 路由之后添加：

```python
app.include_router(captcha.router, prefix="/api/captcha", tags=["验证码"])
app.include_router(workorder.router, prefix="/api/workorders", tags=["运维工单"])
```

- [ ] **Step 3: 提交**

```bash
cd /home/zxt/ai-dev/aliyun-ops && git add backend/routers/workorder.py backend/main.py && git commit -m "feat: add workorder API routes and register"
```

---

### Task 4: 前端工单页面 - 基础结构与数据

**Files:**
- Create: `frontend/src/views/workorder/WorkOrderView.vue`

- [ ] **Step 1: 创建工单页面，实现数据获取和统计卡片**

创建 `frontend/src/views/workorder/WorkOrderView.vue`（由于文件较大，分多步实现。先创建基础模板）：

```vue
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
      <div v-for="t in tabs" :key="t.key" class="tab-item" :class="{ active: activeTab === t.key }" @click="activeTab = t.key; loadOrders()">
        {{ t.label }}
      </div>
    </div>

    <div class="action-bar">
      <div class="left-actions">
        <button class="action-btn primary" @click="showCreateDialog = true">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="5" x2="12" y2="19" /><line x1="5" y1="12" x2="19" y2="12" /></svg>
          创建工单
        </button>
        <el-select v-model="filterCategory" placeholder="分类" @change="loadOrders()">
          <el-option label="全部分类" value="" />
          <el-option label="故障" value="fault" />
          <el-option label="变更" value="change" />
          <el-option label="咨询" value="consult" />
          <el-option label="其他" value="other" />
        </el-select>
        <el-select v-model="filterPriority" placeholder="优先级" @change="loadOrders()">
          <el-option label="全部优先级" value="" />
          <el-option label="紧急" value="urgent" />
          <el-option label="高" value="high" />
          <el-option label="中" value="medium" />
          <el-option label="低" value="low" />
        </el-select>
      </div>
      <div class="right-actions">
        <div class="search-box">
          <svg class="search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8" /><line x1="21" y1="21" x2="16.65" y2="16.65" /></svg>
          <input v-model="keyword" class="search-input" placeholder="搜索工单..." @keyup.enter="loadOrders()" />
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
            <td><span class="tag tag-category tag-{{ order.category }}">{{ getCategoryLabel(order.category) }}</span></td>
            <td><span class="priority priority-{{ order.priority }}">{{ getPriorityLabel(order.priority) }}</span></td>
            <td><span class="status-badge wo-{{ order.status }}">{{ getStatusLabel(order.status) }}</span></td>
            <td>{{ order.creator_name }}</td>
            <td>{{ order.assignee_name || '-' }}</td>
            <td>{{ formatTime(order.created_at) }}</td>
            <td>
              <div class="action-group">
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
  </div>
</template>

<script setup>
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

const tabs = [
  { key: 'all', label: '全部工单' },
  { key: 'pending', label: '待分派' },
  { key: 'processing', label: '处理中' },
  { key: 'assigned_to_me', label: '我负责的' },
  { key: 'created_by_me', label: '我提交的' },
  { key: 'closed', label: '已关闭' },
]

const totalPages = computed(() => Math.ceil(total.value / pageSize.value))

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
  if (res.code === 200) {
    stats.value.total = res.data.total
  }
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

onMounted(() => {
  loadStats()
  loadOrders()
})
</script>

<style scoped>
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
}

.stat-icon.total { background: linear-gradient(135deg, rgba(64, 158, 255, 0.2) 0%, rgba(64, 158, 255, 0.1) 100%); color: #409eff; }
.stat-icon.pending { background: linear-gradient(135deg, rgba(230, 162, 60, 0.2) 0%, rgba(230, 162, 60, 0.1) 100%); color: #e6a23c; }
.stat-icon.processing { background: linear-gradient(135deg, rgba(64, 158, 255, 0.2) 0%, rgba(64, 158, 255, 0.1) 100%); color: #409eff; }
.stat-icon.closed { background: linear-gradient(135deg, rgba(192, 196, 204, 0.2) 0%, rgba(192, 196, 204, 0.1) 100%); color: #909399; }

.tab-bar {
  display: flex;
  gap: 8px;
  padding: 0 0 16px 0;
  border-bottom: 1px solid #e4e7ed;
  overflow-x: auto;
}

.tab-item {
  padding: 10px 20px;
  background: #f5f7fa;
  border: 1px solid #dcdfe6;
  border-radius: 10px;
  color: #606266;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  white-space: nowrap;
}

.tab-item:hover {
  background: rgba(64, 158, 255, 0.1);
  border-color: #409eff;
  color: #409eff;
}

.tab-item.active {
  background: linear-gradient(135deg, rgba(64, 158, 255, 0.2) 0%, rgba(64, 158, 255, 0.1) 100%);
  border-color: #409eff;
  color: #409eff;
}

.action-bar { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 16px; }
.left-actions { display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }
.right-actions { display: flex; gap: 12px; align-items: center; }

.tag-category.fault { background: rgba(245, 108, 108, 0.1); color: #f56c6c; }
.tag-category.change { background: rgba(64, 158, 255, 0.1); color: #409eff; }
.tag-category.consult { background: rgba(103, 194, 58, 0.1); color: #67c23a; }
.tag-category.other { background: rgba(192, 196, 204, 0.1); color: #909399; }

.tag { padding: 4px 10px; border-radius: 6px; font-size: 12px; font-weight: 500; }

.priority-urgent { color: #f56c6c; font-weight: 600; }
.priority-high { color: #e6a23c; font-weight: 600; }
.priority-medium { color: #409eff; }
.priority-low { color: #909399; }

.wo-pending { background: rgba(230, 162, 60, 0.15); color: #e6a23c; }
.wo-processing { background: rgba(64, 158, 255, 0.15); color: #409eff; }
.wo-closed { background: rgba(192, 196, 204, 0.15); color: #909399; }

.id-col .order-id { font-family: 'Monaco', 'Menlo', monospace; font-size: 13px; color: #409eff; cursor: pointer; }
.order-title { cursor: pointer; }
.order-title:hover { color: #409eff; }

.action-group { display: flex; gap: 4px; }
.pagination-right { display: flex; align-items: center; gap: 12px; }
.page-info { font-size: 14px; color: #606266; }
.empty-state { text-align: center; padding: 40px; color: #c0c4cc; }
</style>
```

- [ ] **Step 2: 提交**

```bash
cd /home/zxt/ai-dev/aliyun-ops && git add frontend/src/views/workorder/WorkOrderView.vue && git commit -m "feat: add workorder page with list, stats, tabs, and actions"
```

---

### Task 5: 前端工单页面 - 弹窗功能

**Files:**
- Modify: `frontend/src/views/workorder/WorkOrderView.vue`（添加弹窗模板和逻辑）

- [ ] **Step 1: 添加创建工单弹窗、工单详情弹窗、分派弹窗**

在 `frontend/src/views/workorder/WorkOrderView.vue` 中，在 `</div>`（最外层 div 结束）之前添加弹窗模板：

```vue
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
            <span class="detail-value"><span class="status-badge wo-{{ detailOrder.status }}">{{ getStatusLabel(detailOrder.status) }}</span></span>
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
```

在 `<script setup>` 部分添加：

```javascript
import axios from 'axios'

const showCreateDialog = ref(false)
const createForm = ref({ title: '', description: '', category: 'other', priority: 'medium', resourceType: '', resourceId: '' })
const showDetailDialog = ref(false)
const detailOrder = ref(null)
const detailComments = ref([])
const newComment = ref('')
const showAssignDialogFlag = ref(false)
const assignUserId = ref(null)
const assignOrderId = ref(null)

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
```

- [ ] **Step 2: 添加弹窗相关样式**

在 `<style scoped>` 中添加：

```css
.detail-section { margin-bottom: 16px; }
.detail-row { display: flex; padding: 10px 0; border-bottom: 1px solid #ebeef5; }
.detail-label { width: 90px; font-size: 14px; color: #909399; flex-shrink: 0; }
.detail-value { flex: 1; font-size: 14px; color: #303133; }

.comments-section { margin-top: 20px; }
.comments-title { font-size: 16px; font-weight: 600; color: #303133; margin-bottom: 12px; }
.comment-item { padding: 12px 0; border-bottom: 1px solid #ebeef5; }
.comment-header { display: flex; justify-content: space-between; margin-bottom: 6px; }
.comment-user { font-weight: 600; color: #409eff; font-size: 13px; }
.comment-time { color: #c0c4cc; font-size: 12px; }
.comment-body { font-size: 14px; color: #606266; white-space: pre-wrap; }
.comment-input { margin-top: 16px; }
```

- [ ] **Step 3: 提交**

```bash
cd /home/zxt/ai-dev/aliyun-ops && git add frontend/src/views/workorder/WorkOrderView.vue && git commit -m "feat: add workorder dialogs (create, detail, assign) and comments"
```

---

### Task 6: 前端路由和菜单集成

**Files:**
- Modify: `frontend/src/router/index.js`
- Modify: `frontend/src/App.vue`

- [ ] **Step 1: 添加工单路由**

在 `frontend/src/router/index.js` 中，在 `/ram` 路由之后、`/monitor` 路由之前添加：

```javascript
    {
      path: '/workorders',
      name: 'workorders',
      component: () => import('../views/workorder/WorkOrderView.vue'),
      meta: { requiresAuth: true, roles: ['admin', 'user'] }
    },
```

- [ ] **Step 2: 添加侧边栏菜单项**

在 `frontend/src/App.vue` 中找到 `allMenuItems` 数组，在"云监控"菜单项之前添加：

```javascript
    {
      key: '/workorders',
      label: '运维工单',
      icon: 'orders',
      roles: ['admin', 'user']
    },
```

- [ ] **Step 3: 提交**

```bash
cd /home/zxt/ai-dev/aliyun-ops && git add frontend/src/router/index.js frontend/src/App.vue && git commit -m "feat: add workorder route and sidebar menu item"
```

---

## 自审检查

### 规格覆盖
- 数据模型 ✅ — Task 1 定义 WorkOrder + WorkOrderComment
- API 路由 ✅ — Task 3 实现所有 CRUD + 状态流转 + 评论端点
- Service 业务逻辑 ✅ — Task 2 实现所有状态流转验证
- 前端列表 ✅ — Task 4 实现统计卡片 + Tab + 表格 + 操作按钮
- 前端弹窗 ✅ — Task 5 实现创建/详情/分派弹窗 + 评论功能
- 路由和菜单 ✅ — Task 6 集成路由和侧边栏

### 占位符扫描
- 无 TBD/TODO
- 所有代码完整展示
- 分派弹窗中用户列表简化为 admin/user 硬编码（考虑到当前系统只有这两个用户，合理）

### 类型一致性
- API 返回格式统一：`{code, message, data}`
- 字段命名统一使用下划线（resource_type, assignee_id 等）
- 前端 API_BASE 与其他页面一致：`http://<INTERNAL_HOST>:8001`
