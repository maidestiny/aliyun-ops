# Figma 设计语言迁移 — 完整 UI 升级

## 1. 概述

### 1.1 目标

将 Figma DevOps 监控仪表盘设计的设计语言（色彩体系、圆角规范、组件风格）迁移到现有的 aliyun-ops 前端项目中，实现全面的 UI 升级。

### 1.2 核心决策

| 决策项 | 选择 | 理由 |
|--------|------|------|
| 迁移范围 | 完整重构（方案 C） | 用户明确要求方案 C，覆盖色板、圆角、卡片、侧边栏等所有视觉元素 |
| 框架保持 | 保持 Vue 3 + Element Plus | Figma 导出的是 React 代码，但只需迁移设计语言而非代码 |
| 样式方案 | CSS 变量 + Element Plus 覆盖 | 不引入 Tailwind CSS，保持现有技术栈 |
| 圆角规范 | 三级体系（sm/md/lg/xl） | 6px/10px/16px/24px，对应 Figma 的 radius 体系 |

### 1.3 参考来源

Figma 设计稿：[DevOps 监控仪表盘设计](https://www.figma.com/design/TaNDil519DLCQRdek1hfqs/DevOps-%E7%9B%91%E6%8E%A7%E4%BB%AA%E8%A1%A8%E7%9B%98%E8%AE%BE%E8%AE%A1)

导出代码目录：`/home/zxt/ai-dev/aliyun-ops/figma/`

核心主题文件：[`figma/src/styles/theme.css`](file:///home/zxt/ai-dev/aliyun-ops/figma/src/styles/theme.css)

---

## 2. 架构设计

### 2.1 整体方案

遵循现有项目分层架构，通过修改 CSS 变量和组件样式实现视觉升级：

```
全局样式层 (style.css)
  ├── CSS 变量定义（色板、圆角、阴影）
  └── Element Plus 全局覆盖

布局层 (App.vue)
  ├── 侧边栏样式（深蓝渐变）
  └── 顶栏样式

页面层 (所有 .vue 组件)
  ├── 统计卡片（大圆角 + 渐变）
  ├── 数据表格（宽松间距）
  ├── 按钮（新圆角）
  └── 对话框（统一风格）
```

### 2.2 修改文件清单

| 文件 | 修改内容 | 优先级 |
|------|---------|--------|
| `frontend/src/style.css` | 色板变量、圆角体系、Element Plus 全局覆盖 | 高 |
| `frontend/src/App.vue` | 侧边栏深蓝渐变风格 | 高 |
| `frontend/src/styles/common.css` | 共享组件样式升级 | 高 |
| `frontend/src/views/ecs/ECSView.vue` | 页面特定样式微调 | 中 |
| `frontend/src/views/rds/RDSView.vue` | 页面特定样式微调 | 中 |
| `frontend/src/views/workorder/WorkOrderView.vue` | 工单页面样式统一 | 中 |

---

## 3. 组件设计

### 3.1 色彩体系

基于 Figma `theme.css` 映射到现有 CSS 变量：

| 现有变量 | Figma 变量 | 现有值 | Figma 值 | 说明 |
|---------|-----------|--------|---------|------|
| `--bg-primary` | `--background` | `#f5f7fa` | `#ffffff` | 纯白背景 |
| `--bg-secondary` | `--card` | `#ffffff` | `#ffffff` | 保持一致 |
| `--bg-tertiary` | `--muted` | `#ebeef5` | `#ececf0` | 更柔和的灰色 |
| `--text-primary` | `--foreground` | `#303133` | `oklch(0.145 0 0)` ≈ `#252525` | 更深的黑色 |
| `--text-secondary` | `--muted-foreground` | `#606266` | `#717182` | 偏紫灰色调 |
| `--text-tertiary` | — | `#909399` | — | 保持现有 |
| `--text-muted` | — | `#c0c4cc` | — | 保持现有 |
| `--border-color` | `--border` | `#dcdfe6` | `rgba(0,0,0,0.1)` | 半透明边框 |
| `--primary-color` | `--primary` | `#409eff` | `#030213` | 保留蓝色作为强调色 |
| `--danger-color` | `--destructive` | `#f56c6c` | `#d4183d` | Figma 的红色更深 |

**保留的蓝色强调色体系**（Figma 的 `--primary: #030213` 是文本色而非按钮色，我们保留蓝色作为交互主色）：
- 主蓝：`#409eff`（Element Plus 标准蓝，用于按钮和链接）
- 深蓝：`#1e3a8a`（侧边栏激活色）
- 浅蓝：`#3b82f6`（Tailwind blue-500，图标背景）

**新增图表色系**（用于状态指示器和图表）：
```css
--chart-orange: #f97316;   /* chart-1: 橙色 */
--chart-teal: #10b981;     /* chart-2: 青绿色 */
--chart-blue: #3b82f6;     /* chart-3: 蓝色 */
--chart-yellow: #fbbf24;   /* chart-4: 黄色 */
--chart-red: #ef4444;      /* chart-5: 红色 */
```

### 3.2 圆角规范

Figma 的圆角体系（基于 `--radius: 0.625rem = 10px`）：

| 级别 | 计算方式 | 像素值 | 用途 |
|------|---------|--------|------|
| `--radius-sm` | `var(--radius) - 4px` | 6px | 按钮、标签、输入框 |
| `--radius-md` | `var(--radius) - 2px` | 8px | 次级卡片、下拉菜单 |
| `--radius-lg` | `var(--radius)` | 10px | 卡片容器、对话框 |
| `--radius-xl` | `var(--radius) + 4px` | 14px | 大卡片、统计卡片 |
| `--radius-2xl` | 自定义 | 24px | 超大圆角（Figma 的 `rounded-3xl`） |

### 3.3 侧边栏设计

```
+----------------------------------+
|  [Logo] ZXT运维平台               |
|                                  |
|  ┌────────────────────────────┐  |
|  │  [图标] ECS实例             │  |  ← 浅灰文字 #94a3b8
|  └────────────────────────────┘  |
|                                  |
|  ┌────────────────────────────┐  |
|  │  [图标] 运维工单     [> ]   │  |  ← 深蓝高亮 #1e3a8a
|  │    [图标] 全部工单          │  |
|  └────────────────────────────┘  |
|                                  |
|  [< ] 折叠按钮                    |
+----------------------------------+
```

**关键 CSS**：
```css
.sidebar {
  background: linear-gradient(180deg, #0f1629 0%, #1a2332 100%);
  border-right: 1px solid rgba(255, 255, 255, 0.05);
}

.nav-item {
  color: #94a3b8;
  border-radius: 12px;
  margin: 4px 8px;
  padding: 12px 16px;
}

.nav-item.active {
  background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 100%);
  color: #ffffff;
}

.nav-icon {
  width: 20px;
  height: 20px;
}
```

### 3.4 统计卡片设计

```
+----------------------------------+
|  [图标]  0                        |
|  (渐变块) 全部工单                |
+----------------------------------+
```

**关键 CSS**：
```css
.stat-card {
  background: #ffffff;
  border: 1px solid rgba(0, 0, 0, 0.06);
  border-radius: 24px;
  padding: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-icon svg {
  width: 20px;
  height: 20px;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #252525;
}

.stat-label {
  font-size: 14px;
  color: #717182;
}
```

### 3.5 按钮设计

| 类型 | 圆角 | 内边距 | 背景 |
|------|------|--------|------|
| 主按钮 | 16px | `10px 20px` | 蓝色渐变 `#409eff → #337ecc`（保持现有） |
| 次按钮 | 16px | `10px 20px` | 浅灰 `#f3f3f5`（Figma 的 `--input-background`） |
| 图标按钮 | 12px | — | 透明 + hover 背景 |
| 危险按钮 | 16px | `10px 20px` | 红色渐变 `#d4183d → #ef4444` |

### 3.6 数据表格设计

```css
.table-container {
  border-radius: 24px;
  border: 1px solid rgba(0, 0, 0, 0.06);
  overflow: hidden;
}

.data-table th {
  background: #fafafa;
  padding: 20px 24px;
  font-size: 13px;
  color: #717182;
}

.data-table td {
  padding: 20px 24px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.04);
  color: #252525;
}
```

### 3.7 对话框设计

```css
.el-dialog {
  border-radius: 24px !important;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15) !important;
}

.el-dialog__header {
  border-bottom: 2px solid rgba(0, 0, 0, 0.06) !important;
}
```

---

## 4. 数据流

样式升级不涉及数据流变更，纯视觉层改造。

---

## 5. 错误处理

样式升级不影响功能逻辑，无额外错误处理需求。

---

## 6. 测试策略

- **视觉回归测试**：手动对比 Figma 设计稿与实现效果
- **跨浏览器测试**：Chrome、Firefox、Safari 验证 CSS 兼容性
- **响应式测试**：不同屏幕尺寸下的布局表现
- **Element Plus 组件测试**：确保全局样式覆盖不影响组件功能

---

## 7. 依赖关系

### 7.1 现有依赖（无需新增）

- Vue 3 + Vite（前端框架）
- Element Plus（UI 组件库）
- 自定义 CSS 变量（样式方案）

### 7.2 参考文件

- Figma 主题文件：[`figma/src/styles/theme.css`](file:///home/zxt/ai-dev/aliyun-ops/figma/src/styles/theme.css)
- 现有全局样式：[`frontend/src/style.css`](file:///home/zxt/ai-dev/aliyun-ops/frontend/src/style.css)
- 现有共享样式：[`frontend/src/styles/common.css`](file:///home/zxt/ai-dev/aliyun-ops/frontend/src/styles/common.css)
