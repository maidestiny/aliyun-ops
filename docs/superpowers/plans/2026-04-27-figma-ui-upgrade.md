# Figma 设计语言迁移 — UI 升级实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将 Figma DevOps 监控仪表盘的设计语言（色彩体系、圆角规范、组件风格、侧边栏）迁移到现有的 aliyun-ops 前端项目中，实现全面的 UI 升级。

**Architecture:** 通过修改 CSS 变量和组件样式实现视觉升级，不引入新依赖，保持 Vue 3 + Element Plus 技术栈。修改按优先级分层：全局样式层 → 布局层 → 页面层。

**Tech Stack:** Vue 3, Element Plus, CSS 变量, Vite

**依赖设计文档:** `docs/superpowers/specs/2026-04-27-figma-ui-upgrade-design.md`

---

## 文件结构总览

| 操作 | 文件 | 说明 |
|------|------|------|
| Modify | `frontend/src/style.css` | 全局色板、圆角、Element Plus 覆盖 |
| Modify | `frontend/src/App.vue` | 侧边栏深蓝渐变风格 |
| Modify | `frontend/src/styles/common.css` | 共享组件样式升级 |
| Modify | `frontend/src/views/workorder/WorkOrderView.vue` | 工单页面样式统一 |
| Modify | `frontend/src/views/ecs/ECSView.vue` | ECS 页面样式微调 |
| Modify | `frontend/src/views/rds/RDSView.vue` | RDS 页面样式微调 |

---

### Task 1: 全局 CSS 变量升级

**Files:**
- Modify: `frontend/src/style.css:4-56`

- [ ] **Step 1: 更新 CSS 变量定义**

修改 `frontend/src/style.css` 第 4-56 行的 `:root` 变量块，替换为：

```css
:root {
  /* 主色调 - 保留蓝色作为交互主色 */
  --primary-color: #409eff;
  --primary-hover: #337ecc;
  --primary-light: rgba(64, 158, 255, 0.1);
  
  /* 成功色 */
  --success-color: #67c23a;
  --success-light: rgba(103, 194, 58, 0.1);
  
  /* 警告色 */
  --warning-color: #e6a23c;
  --warning-light: rgba(230, 162, 60, 0.1);
  
  /* 危险色 - Figma destructive */
  --danger-color: #d4183d;
  --danger-light: rgba(212, 24, 61, 0.1);
  
  /* 背景色 - Figma 纯白背景 */
  --bg-primary: #ffffff;
  --bg-secondary: #ffffff;
  --bg-tertiary: #ececf0;
  
  /* 文字色 - Figma 色彩映射 */
  --text-primary: #252525;
  --text-secondary: #717182;
  --text-tertiary: #909399;
  --text-muted: #c0c4cc;
  
  /* 边框色 - Figma 半透明边框 */
  --border-color: rgba(0, 0, 0, 0.08);
  --border-hover: rgba(0, 0, 0, 0.15);
  
  /* 图表色系 - Figma chart colors */
  --chart-orange: #f97316;
  --chart-teal: #10b981;
  --chart-blue: #3b82f6;
  --chart-yellow: #fbbf24;
  --chart-red: #ef4444;
  
  /* 字体 */
  --font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', 'Helvetica Neue', Helvetica, Arial, sans-serif;
  --font-mono: 'Monaco', 'Menlo', 'Ubuntu Mono', 'Consolas', monospace;
  
  /* 圆角 - Figma 三级体系 */
  --radius-sm: 6px;
  --radius-md: 10px;
  --radius-lg: 16px;
  --radius-xl: 24px;
  
  /* 阴影 - Figma 轻盈风格 */
  --shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.06);
  --shadow-md: 0 4px 12px rgba(0, 0, 0, 0.08);
  --shadow-lg: 0 20px 60px rgba(0, 0, 0, 0.15);
  
  /* 过渡 */
  --transition-fast: 0.15s ease;
  --transition-normal: 0.3s ease;
  --transition-slow: 0.5s ease;
}
```

- [ ] **Step 2: 更新 Element Plus 按钮覆盖**

修改 `frontend/src/style.css` 中 `.el-button--primary` 相关样式（约第 232-241 行）：

```css
.el-button--primary {
  background: linear-gradient(135deg, var(--primary-color) 0%, var(--primary-hover) 100%);
  border: none;
  border-radius: var(--radius-lg);
}

.el-button--primary:hover {
  background: linear-gradient(135deg, #66b1ff 0%, var(--primary-color) 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.4);
}
```

- [ ] **Step 3: 更新输入框覆盖**

修改 `frontend/src/style.css` 中 `.el-input__wrapper` 相关样式（约第 244-259 行）：

```css
.el-input__wrapper {
  background: #f3f3f5 !important;
  border: 1px solid transparent !important;
  border-radius: var(--radius-md) !important;
  box-shadow: none !important;
  transition: all var(--transition-normal) !important;
}

.el-input__wrapper:hover {
  border-color: var(--border-hover) !important;
}

.el-input__wrapper.is-focus {
  background: #ffffff !important;
  border-color: var(--primary-color) !important;
  box-shadow: 0 0 0 3px var(--primary-light) !important;
}
```

- [ ] **Step 4: 更新卡片覆盖**

修改 `frontend/src/style.css` 中 `.el-card` 相关样式（约第 326-336 行）：

```css
.el-card {
  background: #ffffff !important;
  border: 1px solid var(--border-color) !important;
  border-radius: var(--radius-xl) !important;
  box-shadow: var(--shadow-sm) !important;
}

.el-card__header {
  border-bottom: 2px solid var(--border-color) !important;
  color: var(--text-primary) !important;
}
```

- [ ] **Step 5: 更新对话框覆盖**

修改 `frontend/src/style.css` 中 `.el-dialog` 相关样式（约第 380-397 行）：

```css
.el-dialog {
  background: var(--bg-secondary) !important;
  border: 1px solid var(--border-color) !important;
  border-radius: var(--radius-xl) !important;
  box-shadow: var(--shadow-lg) !important;
}

.el-dialog__header {
  border-bottom: 2px solid var(--border-color) !important;
}
```

- [ ] **Step 6: 提交**

```bash
cd /home/zxt/ai-dev/aliyun-ops && git add frontend/src/style.css && git commit -m "style: upgrade global CSS variables from Figma design"
```

---

### Task 2: 侧边栏深蓝渐变风格

**Files:**
- Modify: `frontend/src/App.vue`（侧边栏相关样式）

- [ ] **Step 1: 更新侧边栏背景**

在 `frontend/src/App.vue` 的 `<style scoped>` 中找到 `.sidebar` 样式，替换为：

```css
.sidebar {
  background: linear-gradient(180deg, #0f1629 0%, #1a2332 100%);
  border-right: 1px solid rgba(255, 255, 255, 0.05);
}
```

- [ ] **Step 2: 更新菜单项样式**

找到 `.nav-item` 样式，替换为：

```css
.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  margin: 4px 8px;
  border-radius: 12px;
  color: #94a3b8;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}

.nav-item:hover {
  background: rgba(255, 255, 255, 0.05);
  color: #e2e8f0;
}

.nav-item.active {
  background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 100%);
  color: #ffffff;
}

.nav-item.active .nav-icon {
  color: #ffffff;
}
```

- [ ] **Step 3: 更新图标样式**

找到 `.nav-icon` 样式，替换为：

```css
.nav-icon {
  width: 20px;
  height: 20px;
  color: #94a3b8;
  flex-shrink: 0;
}
```

- [ ] **Step 4: 更新 Logo 区域样式**

找到 `.logo-section` 和 `.logo-text` 样式，替换为：

```css
.logo-section {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 24px 20px;
  margin-bottom: 8px;
}

.logo-icon {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #ffffff;
}

.logo-text {
  font-size: 16px;
  font-weight: 600;
  color: #ffffff;
  white-space: nowrap;
}
```

- [ ] **Step 5: 更新折叠按钮样式**

找到 `.collapse-btn` 样式，替换为：

```css
.collapse-btn {
  position: absolute;
  bottom: 24px;
  left: 50%;
  transform: translateX(-50%);
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
  color: #94a3b8;
  cursor: pointer;
  transition: all 0.2s ease;
}

.collapse-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #ffffff;
}
```

- [ ] **Step 6: 更新子菜单样式**

找到 `.submenu` 和 `.sub-item` 样式，替换为：

```css
.submenu {
  padding: 4px 0 4px 16px;
}

.sub-item {
  margin: 2px 8px;
  padding: 10px 16px;
  border-radius: 10px;
}

.sub-item .nav-icon {
  width: 6px;
  height: 6px;
}

.sub-item.active {
  background: rgba(255, 255, 255, 0.08);
  color: #ffffff;
}
```

- [ ] **Step 7: 提交**

```bash
cd /home/zxt/ai-dev/aliyun-ops && git add frontend/src/App.vue && git commit -m "style: upgrade sidebar to dark blue gradient from Figma"
```

---

### Task 3: 共享组件样式升级

**Files:**
- Modify: `frontend/src/styles/common.css`

- [ ] **Step 1: 更新统计卡片样式**

找到 `.stat-card` 相关样式，替换为：

```css
.stat-card {
  background: #ffffff;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-xl);
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 20px;
  transition: all 0.3s ease;
  box-shadow: var(--shadow-sm);
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-icon svg {
  width: 20px;
  height: 20px;
}

.stat-content {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1;
}

.stat-label {
  font-size: 14px;
  color: var(--text-secondary);
}
```

- [ ] **Step 2: 更新操作按钮样式**

找到 `.action-btn` 相关样式，替换为：

```css
.action-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: #f3f3f5;
  border: 1px solid transparent;
  border-radius: var(--radius-lg);
  color: var(--text-secondary);
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}

.action-btn svg {
  width: 16px;
  height: 16px;
}

.action-btn:hover {
  background: #e8e8ed;
}

.action-btn.primary {
  background: linear-gradient(135deg, var(--primary-color) 0%, var(--primary-hover) 100%);
  border: none;
  color: white;
}

.action-btn.primary:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.4);
}

.action-btn.danger {
  background: linear-gradient(135deg, var(--danger-color) 0%, #ef4444 100%);
  border: none;
  color: white;
}

.action-btn.danger:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(212, 24, 61, 0.4);
}
```

- [ ] **Step 3: 更新搜索框样式**

找到 `.search-box` 和 `.search-input` 相关样式，替换为：

```css
.search-box {
  display: flex;
  align-items: center;
  background: #f3f3f5;
  border: 1px solid transparent;
  border-radius: var(--radius-md);
  padding: 0 12px;
  transition: all 0.2s ease;
}

.search-box:focus-within {
  background: #ffffff;
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px var(--primary-light);
}

.search-icon {
  width: 18px;
  height: 18px;
  color: var(--text-muted);
  flex-shrink: 0;
}

.search-input {
  background: transparent;
  border: none;
  padding: 10px 8px;
  color: var(--text-primary);
  font-size: 14px;
  width: 240px;
}

.search-input::placeholder {
  color: var(--text-muted);
}

.search-btn {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--primary-color);
  border: none;
  border-radius: 0 var(--radius-md) var(--radius-md) 0;
  color: white;
  cursor: pointer;
  transition: all 0.2s ease;
}

.search-btn:hover {
  background: var(--primary-hover);
}

.search-btn svg {
  width: 16px;
  height: 16px;
}
```

- [ ] **Step 4: 更新表格容器样式**

找到 `.table-container` 和 `.data-table` 相关样式，替换为：

```css
.table-container {
  background: #ffffff;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-xl);
  overflow-x: auto;
  box-shadow: var(--shadow-sm);
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table thead {
  background: #fafafa;
}

.data-table th {
  padding: 20px 24px;
  text-align: left;
  font-size: 13px;
  font-weight: 600;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  border-bottom: 1px solid var(--border-color);
}

.data-table td {
  padding: 20px 24px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.04);
  color: var(--text-primary);
  font-size: 14px;
  vertical-align: top;
  text-align: left;
}

.data-table tbody tr {
  transition: background 0.2s ease;
}

.data-table tbody tr:hover {
  background: rgba(64, 158, 255, 0.04);
}
```

- [ ] **Step 5: 更新图标按钮样式**

找到 `.icon-btn` 相关样式，替换为：

```css
.icon-btn {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: transparent;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  color: var(--text-tertiary);
  cursor: pointer;
  transition: all 0.2s ease;
}

.icon-btn svg {
  width: 16px;
  height: 16px;
}

.icon-btn:hover:not(:disabled) {
  background: var(--primary-light);
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.icon-btn.success:hover:not(:disabled) {
  background: var(--success-light);
  border-color: var(--success-color);
  color: var(--success-color);
}

.icon-btn.warning:hover:not(:disabled) {
  background: var(--warning-light);
  border-color: var(--warning-color);
  color: var(--warning-color);
}

.icon-btn.danger:hover:not(:disabled) {
  background: var(--danger-light);
  border-color: var(--danger-color);
  color: var(--danger-color);
}
```

- [ ] **Step 6: 更新状态徽章样式**

找到 `.status-badge` 相关样式，替换为：

```css
.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;
}

.status-badge .status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.status-badge.running {
  background: rgba(103, 194, 58, 0.12);
  color: var(--success-color);
}

.status-badge.running .status-dot {
  background: var(--success-color);
  animation: pulse-dot 2s infinite;
}

.status-badge.stopped {
  background: rgba(192, 196, 204, 0.12);
  color: var(--text-tertiary);
}

.status-badge.stopped .status-dot {
  background: var(--text-tertiary);
}

.status-badge.starting {
  background: rgba(64, 158, 255, 0.12);
  color: var(--primary-color);
}

.status-badge.starting .status-dot {
  background: var(--primary-color);
  animation: pulse-dot 1s infinite;
}

.status-badge.stopping {
  background: rgba(230, 162, 60, 0.12);
  color: var(--warning-color);
}

.status-badge.stopping .status-dot {
  background: var(--warning-color);
  animation: pulse-dot 1s infinite;
}

@keyframes pulse-dot {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}
```

- [ ] **Step 7: 更新分页样式**

找到 `.pagination` 和 `.page-btn` 相关样式，替换为：

```css
.pagination {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  background: #ffffff;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-xl);
}

.pagination-left {
  display: flex;
  align-items: center;
  gap: 24px;
}

.pagination-info {
  font-size: 14px;
  color: var(--text-secondary);
}

.page-size-selector {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: var(--text-secondary);
}

.page-btn {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f3f3f5;
  border: 1px solid transparent;
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.2s ease;
}

.page-btn svg {
  width: 18px;
  height: 18px;
}

.page-btn:hover:not(:disabled) {
  background: var(--primary-light);
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.page-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.page-numbers {
  display: flex;
  align-items: center;
  gap: 4px;
}

.page-num-btn {
  min-width: 36px;
  height: 36px;
  padding: 0 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f3f3f5;
  border: 1px solid transparent;
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.page-num-btn:hover {
  background: var(--primary-light);
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.page-num-btn.active {
  background: linear-gradient(135deg, var(--primary-color) 0%, var(--primary-hover) 100%);
  border-color: var(--primary-color);
  color: white;
}
```

- [ ] **Step 8: 提交**

```bash
cd /home/zxt/ai-dev/aliyun-ops && git add frontend/src/styles/common.css && git commit -m "style: upgrade shared component styles from Figma design"
```

---

### Task 4: 页面级样式统一

**Files:**
- Modify: `frontend/src/views/workorder/WorkOrderView.vue`
- Modify: `frontend/src/views/ecs/ECSView.vue`
- Modify: `frontend/src/views/rds/RDSView.vue`

- [ ] **Step 1: 工单页面统计卡片图标颜色**

在 `frontend/src/views/workorder/WorkOrderView.vue` 的 `<style scoped>` 中，更新统计图标颜色为 Figma 色系：

```css
.stat-icon.total { background: linear-gradient(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(59, 130, 246, 0.08) 100%); color: var(--chart-blue); }
.stat-icon.pending { background: linear-gradient(135deg, rgba(249, 115, 22, 0.15) 0%, rgba(249, 115, 22, 0.08) 100%); color: var(--chart-orange); }
.stat-icon.processing { background: linear-gradient(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(59, 130, 246, 0.08) 100%); color: var(--chart-blue); }
.stat-icon.closed { background: linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(16, 185, 129, 0.08) 100%); color: var(--chart-teal); }
```

- [ ] **Step 2: ECS 页面统计卡片图标颜色**

在 `frontend/src/views/ecs/ECSView.vue` 的 `<style scoped>` 中，更新统计图标颜色：

```css
.stat-icon.total { background: linear-gradient(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(59, 130, 246, 0.08) 100%); color: var(--chart-blue); }
.stat-icon.running { background: linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(16, 185, 129, 0.08) 100%); color: var(--chart-teal); }
.stat-icon.stopped { background: linear-gradient(135deg, rgba(192, 196, 204, 0.15) 0%, rgba(192, 196, 204, 0.08) 100%); color: var(--text-tertiary); }
.stat-icon.warning { background: linear-gradient(135deg, rgba(249, 115, 22, 0.15) 0%, rgba(249, 115, 22, 0.08) 100%); color: var(--chart-orange); }
```

- [ ] **Step 3: RDS 页面统计卡片图标颜色**

在 `frontend/src/views/rds/RDSView.vue` 的 `<style scoped>` 中，更新统计图标颜色：

```css
.stat-icon.total { background: linear-gradient(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(59, 130, 246, 0.08) 100%); color: var(--chart-blue); }
.stat-icon.running { background: linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(16, 185, 129, 0.08) 100%); color: var(--chart-teal); }
.stat-icon.stopped { background: linear-gradient(135deg, rgba(192, 196, 204, 0.15) 0%, rgba(192, 196, 204, 0.08) 100%); color: var(--text-tertiary); }
.stat-icon.warning { background: linear-gradient(135deg, rgba(249, 115, 22, 0.15) 0%, rgba(249, 115, 22, 0.08) 100%); color: var(--chart-orange); }
```

- [ ] **Step 4: 提交**

```bash
cd /home/zxt/ai-dev/aliyun-ops && git add frontend/src/views/workorder/WorkOrderView.vue frontend/src/views/ecs/ECSView.vue frontend/src/views/rds/RDSView.vue && git commit -m "style: update page-level stat icon colors to Figma palette"
```

---

## 自审检查

### 规格覆盖

| 规格要求 | 对应 Task | 状态 |
|---------|----------|------|
| 主题色板升级 | Task 1 | ✅ |
| 圆角规范（三级体系） | Task 1 | ✅ |
| 侧边栏深蓝渐变 | Task 2 | ✅ |
| 统计卡片升级（大圆角+渐变） | Task 3 | ✅ |
| 数据表格升级（宽松间距） | Task 3 | ✅ |
| 按钮升级（新圆角） | Task 3 | ✅ |
| 对话框升级 | Task 1 | ✅ |
| 页面级样式统一 | Task 4 | ✅ |

### 占位符扫描
- 无 TBD/TODO
- 所有代码完整展示
- 所有文件路径精确

### 类型一致性
- CSS 变量名在所有 Task 中一致
- 颜色值映射一致（如 `--chart-blue` 对应 `#3b82f6`）
- 圆角变量名一致（`--radius-sm/md/lg/xl`）
