# 基础设施监控仪表盘设计文档

## 概述

为 aliyun-ops 运维平台创建全新的中文首页仪表盘，替换原有的 HomeView.vue 功能介绍页面。仪表盘使用真实阿里云 API 数据，提供资源概览、性能监控和服务器状态展示。

## 设计目标

- 使用真实数据（ECS/RDS/OSS/云监控 API）
- 中文界面，符合 Figma 设计语言
- 纯 SVG 图表，无额外依赖
- 响应式布局，适配不同屏幕

## 页面结构

### 1. 统计卡片区域

4 张统计卡片，从左到右排列：

| 卡片 | 指标 | 数据来源 |
|------|------|----------|
| 活跃服务器 | 运行中 ECS 实例数量 | `GET /api/ecs/list`，统计 Status='Running' 的数量 |
| 运行服务 | RDS 实例数量 | `GET /api/rds/list`，统计 DBInstanceStatus='Running' 的数量 |
| 数据库查询 | OSS 存储桶数量 | `GET /api/oss/buckets`，返回 total_count |
| 活跃告警 | 触发中的告警数量 | `GET /api/monitor/alerts/history?status=firing` |

**每张卡片包含：**
- 彩色图标（使用 Figma 设计系统颜色）
- 大字号数值
- 迷你趋势线（SVG 绘制，显示最近 7 天趋势）
- 百分比变化（与前一天对比）

**颜色方案：**
- 活跃服务器：蓝色 `#409eff`
- 运行服务：绿色 `#10b981`
- 数据库查询：紫色 `#8b5cf6`
- 活跃告警：橙色 `#f97316`

### 2. 资源概览区域

3 个半圆仪表盘，展示核心资源使用情况：

| 仪表盘 | 指标 | 数据来源 |
|--------|------|----------|
| CPU 使用率 | 所有 ECS 实例平均 CPU 使用率 | `POST /api/monitor/metrics/data`，namespace=`acs_ecs_dashboard`, metric=`CPUUtilization` |
| 内存使用率 | 所有 ECS 实例平均内存使用率 | `POST /api/monitor/metrics/data`，namespace=`acs_ecs_dashboard`, metric=`MemoryUtilization` |
| 网络带宽 | 所有 ECS 实例平均网络出带宽 | `POST /api/monitor/metrics/data`，namespace=`acs_ecs_dashboard`, metric=`InternetOutRate` |

**辅助信息：**
- CPU: 显示总核数（从 ECS 列表累加 CPU 字段）
- 内存: 显示总内存（从 ECS 列表累加 Memory 字段，转换为 GB）
- 网络: 显示总带宽（从 ECS 列表累加 InternetMaxBandwidthOut 字段，转换为 Mbps）

**半圆仪表盘实现：**
- SVG `<path>` 绘制半圆弧
- 渐变色弧线（根据使用率变色：绿色<60%，橙色60-80%，红色>80%）
- 灰色底弧
- 中央显示百分比数值

### 3. 24 小时趋势图区域

左右并排两个面积图：

| 图表 | 指标 | 数据来源 |
|------|------|----------|
| CPU 使用率 (24h) | 所有 ECS 实例平均 CPU 使用率 | `POST /api/monitor/metrics/data`，start_time=24小时前, period=3600 |
| 内存使用率 (24h) | 所有 ECS 实例平均内存使用率 | `POST /api/monitor/metrics/data`，start_time=24小时前, period=3600 |

**图表实现：**
- SVG `<path>` 绘制平滑曲线（使用贝塞尔曲线）
- 渐变填充（顶部半透明，底部接近透明）
- X 轴：时间节点（00:00, 04:00, 08:00, 12:00, 16:00, 20:00, 23:59）
- Y 轴：0-100%
- 虚线网格线

### 4. 服务器状态列表

展示所有 ECS 实例的详细状态：

| 字段 | 说明 | 数据来源 |
|------|------|----------|
| 状态指示点 | 绿色=运行中，橙色=已停止 | ECS 实例 Status 字段 |
| 服务器名称 | 实例名称 | ECS 实例 InstanceName 或 InstanceId |
| 区域 | 可用区 | ECS 实例 ZoneId |
| 运行时间 | 从 CreationTime 计算 | ECS 实例 CreationTime |
| CPU 使用率 | 当前 CPU 使用率 | `POST /api/monitor/metrics/data` 最新数据点 |
| 内存使用率 | 当前内存使用率 | `POST /api/monitor/metrics/data` 最新数据点 |

**进度条颜色规则：**
- <60%：蓝色 `#409eff`
- 60-80%：橙色 `#f97316`
- >80%：红色 `#ef4444`

## 数据获取策略

### API 调用顺序

1. **并行请求基础数据：**
   - `GET /api/ecs/list?pageNumber=1&pageSize=100`
   - `GET /api/rds/list?pageNumber=1&pageSize=100`
   - `GET /api/oss/buckets`
   - `GET /api/monitor/alerts/history?status=firing&pageNumber=1&pageSize=100`

2. **计算聚合指标：**
   - 从 ECS 列表提取总核数、总内存、总带宽
   - 统计运行中实例数量

3. **请求监控数据（批量）：**
   - CPU 平均使用率（当前 + 24h 历史）
   - 内存平均使用率（当前 + 24h 历史）
   - 网络出带宽（当前）
   - 每个实例的 CPU/内存最新数据点

### 数据转换

**时间格式转换：**
- 阿里云返回：ISO 8601 格式（如 `2024-01-15T10:30:00Z`）
- 前端显示：中文格式（如 `15天 10小时`）

**单位转换：**
- 内存：MB → GB（除以 1024）
- 带宽：Mbps → Gbps（大于 1000 时转换）

**趋势计算：**
- 百分比变化：(当前值 - 昨日值) / 昨日值 × 100%
- 如果昨日值为 0，显示 `+0%`

## 文件结构

```
frontend/src/
├── views/
│   └── DashboardView.vue          # 仪表盘主页面（替换 HomeView.vue）
├── components/
│   └── dashboard/
│       ├── StatCard.vue           # 统计卡片组件
│       ├── GaugeChart.vue         # 半圆仪表盘组件
│       ├── AreaChart.vue          # 24h 面积图组件
│       └── ServerRow.vue          # 服务器状态行组件
├── api/
│   └── dashboard.js               # 仪表盘数据 API 封装
└── utils/
    └── chart.js                   # SVG 图表工具函数
```

## 路由配置

**修改文件：** `frontend/src/router/index.js`

- 添加 `/dashboard` 路由，component: `DashboardView.vue`
- 修改首页重定向：`/` → `/dashboard`
- 元信息：`requiresAuth: true, roles: ['admin', 'user']`

## 侧边栏配置

**修改文件：** `frontend/src/App.vue`

- 在 `allMenuItems` 数组开头添加 Dashboard 菜单项
- 图标：SVG 仪表盘图标
- 路径：`/dashboard`
- 角色：`['admin', 'user']`

## 样式规范

遵循 Figma 设计系统：

- 卡片圆角：`var(--radius-xl)` = 24px
- 卡片阴影：`var(--shadow-sm)`
- 主背景：`#f5f7fa`
- 卡片背景：`#ffffff`
- 边框：`1px solid var(--border-color)`
- 字体：系统默认字体栈

## 响应式布局

| 断点 | 布局 |
|------|------|
| ≥1200px | 4 列统计卡片，3 列仪表盘，2 列趋势图 |
| 768-1199px | 2 列统计卡片，3 列仪表盘，1 列趋势图（上下排列） |
| <768px | 1 列统计卡片，1 列仪表盘，1 列趋势图 |

## 加载状态

- 初始加载：显示骨架屏（Skeleton）
- 数据刷新：显示加载动画
- 错误处理：显示错误提示，提供重试按钮

## 自动刷新

- 统计卡片：每 60 秒刷新
- 仪表盘：每 60 秒刷新
- 趋势图：每 300 秒刷新
- 服务器列表：每 60 秒刷新

## 技术实现细节

### SVG 半圆仪表盘

```svg
<svg viewBox="0 0 200 120">
  <!-- 底弧 -->
  <path d="M 20 100 A 80 80 0 0 1 180 100" 
        fill="none" stroke="#e5e7eb" stroke-width="16" stroke-linecap="round"/>
  <!-- 值弧 -->
  <path d="M 20 100 A 80 80 0 0 1 180 100" 
        fill="none" stroke="url(#gradient)" stroke-width="16" stroke-linecap="round"
        stroke-dasharray="251.2" stroke-dashoffset="87.92"/>
  <!-- 渐变定义 -->
  <defs>
    <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#409eff"/>
      <stop offset="100%" stop-color="#337ecc"/>
    </linearGradient>
  </defs>
</svg>
```

### SVG 面积图

```svg
<svg viewBox="0 0 600 200">
  <!-- 网格线 -->
  <line x1="40" y1="20" x2="580" y2="20" stroke="#e5e7eb" stroke-dasharray="4"/>
  <!-- 面积填充 -->
  <path d="M 40 160 L 40 120 Q 100 100 160 80 T 280 60 T 400 90 T 520 70 L 580 60 L 580 160 Z"
        fill="url(#areaGradient)"/>
  <!-- 曲线 -->
  <path d="M 40 120 Q 100 100 160 80 T 280 60 T 400 90 T 520 70 L 580 60"
        fill="none" stroke="#409eff" stroke-width="2"/>
</svg>
```

### 数据聚合逻辑

对于多个 ECS 实例的平均值计算：

```javascript
// 获取所有实例的监控数据
const cpuData = await Promise.all(
  instances.map(instance => 
    fetchMetricData('CPUUtilization', instance.InstanceId)
  )
)

// 计算平均值
const averageCPU = cpuData.reduce((sum, data) => sum + data.average, 0) / cpuData.length
```

## 验收标准

1. 页面加载后 3 秒内显示所有数据
2. 统计卡片数值与阿里云控制台一致
3. 半圆仪表盘准确反映资源使用率
4. 24h 趋势图曲线平滑，数据点准确
5. 服务器列表显示所有 ECS 实例
6. 进度条颜色根据使用率正确变化
7. 页面在 1920×1080 和 1366×768 分辨率下正常显示
8. 刷新页面数据正确更新
9. 无控制台报错
10. 符合 Figma 设计语言（圆角、阴影、颜色）
