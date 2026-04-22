# 云监控页面接入Grafana Dashboards实施计划

## 需求概述
将云监控页面接入Grafana的dashboards，并在云监控下添加二级菜单，包括ACK（包含2个dashboards）、ECS、RDS等。

## Grafana配置信息
- 地址：http://<INTERNAL_HOST>:3000/
- 账号：admin
- 密码：admin
- 当前有2个K8s的dashboards

## 实施步骤

### 第一步：修改路由配置
**文件：`d:\aliyun-ops\frontend\src\router\index.js`**

1. 添加云监控的二级路由配置
2. 创建以下路由：
   - `/monitor/ack` - ACK集群监控（包含2个Grafana dashboards）
   - `/monitor/ecs` - ECS实例监控
   - `/monitor/rds` - RDS数据库监控
   - `/monitor/overview` - 监控总览（保留原有功能）

### 第二步：修改App.vue菜单结构
**文件：`d:\aliyun-ops\frontend\src\App.vue`**

1. 将云监控菜单改为支持二级菜单的结构
2. 添加`children`属性定义子菜单项
3. 修改菜单渲染逻辑，支持二级菜单的展开/收起
4. 添加二级菜单样式

**菜单结构设计：**
```
云监控
├── 监控总览（原有功能）
├── ACK集群监控
│   ├── Dashboard 1
│   └── Dashboard 2
├── ECS监控
└── RDS监控
```

### 第三步：创建Grafana集成组件
**新文件：`d:\aliyun-ops\frontend\src\components\GrafanaEmbed.vue`**

1. 创建可复用的Grafana iframe嵌入组件
2. 支持动态传入dashboard URL
3. 处理iframe加载状态和错误
4. 支持Grafana认证（使用匿名访问或嵌入token）

**组件功能：**
- 接收dashboard URL参数
- 自动调整iframe高度
- 处理加载状态
- 错误处理

### 第四步：创建监控子页面
**新文件：**

1. **`d:\aliyun-ops\frontend\src\views\monitor\AckMonitor.vue`**
   - ACK集群监控页面
   - 包含2个Grafana dashboard的切换标签
   - 使用GrafanaEmbed组件嵌入dashboards

2. **`d:\aliyun-ops\frontend\src\views\monitor\EcsMonitor.vue`**
   - ECS实例监控页面
   - 预留Grafana dashboard嵌入位置
   - 可选：集成阿里云云监控API

3. **`d:\aliyun-ops\frontend\src\views\monitor\RdsMonitor.vue`**
   - RDS数据库监控页面
   - 预留Grafana dashboard嵌入位置
   - 可选：集成阿里云云监控API

4. **`d:\aliyun-ops\frontend\src\views\monitor\Overview.vue`**
   - 监控总览页面（保留原有MonitorView的功能）

### 第五步：修改侧边栏样式
**文件：`d:\aliyun-ops\frontend\src\App.vue`**

1. 添加二级菜单的CSS样式
2. 实现二级菜单的展开/收起动画
3. 添加展开状态图标旋转效果
4. 确保二级菜单项的缩进和对齐

**样式要点：**
- 二级菜单项左侧缩进
- 展开图标旋转动画
- 子菜单项hover效果
- 激活状态样式

### 第六步：配置Grafana匿名访问
**需要操作：Grafana服务器配置**

1. 在Grafana配置文件中启用匿名访问
2. 或者生成嵌入token用于认证
3. 配置允许嵌入的域名（X-Frame-Options）

**配置文件：`/etc/grafana/grafana.ini`**
```ini
[auth.anonymous]
enabled = true
org_name = Main Org.
org_role = Viewer

[security]
allow_embedding = true
```

### 第七步：状态管理
**文件：`d:\aliyun-ops\frontend\src\store\index.js`**

1. 添加菜单展开状态管理
2. 记录当前激活的二级菜单项
3. 添加Grafana配置信息存储

### 第八步：API集成（可选）
**后端文件：`d:\aliyun-ops\backend\routers\monitor.py`**

1. 添加获取Grafana dashboard列表的API
2. 添加获取Grafana dashboard URL的API
3. 可选：添加阿里云云监控API集成

## 技术要点

### 1. 二级菜单实现方案
使用Vue的递归组件或嵌套v-for实现多级菜单：
```vue
<div v-for="item in menuItems" :key="item.path">
  <div class="nav-item" @click="item.children ? toggleSubmenu(item) : navigate(item)">
    <!-- 菜单项内容 -->
    <svg v-if="item.children" :class="{ 'rotated': item.expanded }">...</svg>
  </div>
  <div v-if="item.children && item.expanded" class="submenu">
    <div v-for="child in item.children" :key="child.path" class="nav-item sub-item">
      <!-- 子菜单项内容 -->
    </div>
  </div>
</div>
```

### 2. Grafana嵌入方案
使用iframe嵌入Grafana dashboard：
```vue
<iframe 
  :src="dashboardUrl"
  width="100%" 
  height="100%" 
  frameborder="0"
></iframe>
```

Dashboard URL格式：
```
http://<INTERNAL_HOST>:3000/d/dashboard-id?orgId=1&theme=dark&kiosk
```

参数说明：
- `theme=dark`：使用暗色主题
- `kiosk`：全屏模式（隐藏Grafana侧边栏）
- `orgId=1`：组织ID

### 3. 路由配置示例
```javascript
{
  path: '/monitor',
  name: '云监控',
  component: () => import('@/views/monitor/Overview.vue'),
  children: [
    {
      path: 'overview',
      name: '监控总览',
      component: () => import('@/views/monitor/Overview.vue')
    },
    {
      path: 'ack',
      name: 'ACK集群监控',
      component: () => import('@/views/monitor/AckMonitor.vue')
    },
    {
      path: 'ecs',
      name: 'ECS监控',
      component: () => import('@/views/monitor/EcsMonitor.vue')
    },
    {
      path: 'rds',
      name: 'RDS监控',
      component: () => import('@/views/monitor/RdsMonitor.vue')
    }
  ]
}
```

## 文件清单

### 需要修改的文件
1. `d:\aliyun-ops\frontend\src\App.vue` - 菜单结构和样式
2. `d:\aliyun-ops\frontend\src\router\index.js` - 路由配置
3. `d:\aliyun-ops\frontend\src\store\index.js` - 状态管理

### 需要创建的文件
1. `d:\aliyun-ops\frontend\src\components\GrafanaEmbed.vue` - Grafana嵌入组件
2. `d:\aliyun-ops\frontend\src\views\monitor\Overview.vue` - 监控总览
3. `d:\aliyun-ops\frontend\src\views\monitor\AckMonitor.vue` - ACK监控
4. `d:\aliyun-ops\frontend\src\views\monitor\EcsMonitor.vue` - ECS监控
5. `d:\aliyun-ops\frontend\src\views\monitor\RdsMonitor.vue` - RDS监控

### 需要重命名的文件
1. `d:\aliyun-ops\frontend\src\views\monitor\MonitorView.vue` → `d:\aliyun-ops\frontend\src\views\monitor\Overview.vue`

## 实施顺序

1. **第一步**：修改路由配置，添加云监控的二级路由
2. **第二步**：创建Grafana嵌入组件
3. **第三步**：创建监控子页面组件
4. **第四步**：修改App.vue，实现二级菜单
5. **第五步**：添加二级菜单样式
6. **第六步**：测试和调试
7. **第七步**：配置Grafana匿名访问（需要服务器权限）

## 注意事项

1. **跨域问题**：确保Grafana配置了正确的CORS和X-Frame-Options
2. **认证问题**：建议使用匿名访问或生成专用的嵌入token
3. **性能优化**：考虑使用懒加载加载Grafana iframe
4. **错误处理**：添加Grafana连接失败的友好提示
5. **响应式设计**：确保iframe在不同屏幕尺寸下正常显示

## 预期效果

完成后，用户可以：
1. 在侧边栏看到云监控的二级菜单
2. 点击ACK监控，看到2个Grafana dashboards的切换标签
3. 点击ECS/RDS监控，看到对应的监控页面
4. 在监控总览中看到原有的监控数据列表
5. Grafana dashboards以暗色主题嵌入，与整体UI风格一致
