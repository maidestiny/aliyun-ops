# 阿里云运维平台部署与使用指南

## 项目概述

本项目是一个基于前后端分离架构的阿里云运维平台，用于小团队管理阿里云资源，包括ECS、RDS、RAM、OSS、云监控等服务。

## 技术栈

- **前端**: Vue 3 + Vite + Element Plus + Axios + Vue Router + Pinia
- **后端**: Python + FastAPI + SQLAlchemy + MariaDB
- **认证**: JWT Token
- **阿里云服务**: ECS、RDS、RAM、OSS、云监控

## 部署环境要求

### 前端环境
- Node.js 16.0+
- npm 7.0+

### 后端环境
- Python 3.8+
- MariaDB 10.5+
- 阿里云账号（具备相应API权限）

## 部署步骤

### 1. 数据库部署

#### 安装MariaDB

**Windows系统**:
1. 下载MariaDB安装包：https://mariadb.org/download/
2. 按照安装向导完成安装
3. 启动MariaDB服务

**Linux系统**:
```bash
sudo apt update
sudo apt install mariadb-server
sudo systemctl start mariadb
sudo systemctl enable mariadb
```

#### 创建数据库

1. 登录MariaDB:
   ```bash
   mysql -u root -p
   ```

2. 创建数据库和用户:
   ```sql
   CREATE DATABASE aliyun_ops CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   CREATE USER 'aliyun_ops'@'localhost' IDENTIFIED BY 'your_password';
   GRANT ALL PRIVILEGES ON aliyun_ops.* TO 'aliyun_ops'@'localhost';
   FLUSH PRIVILEGES;
   EXIT;
   ```

**说明**：数据库创建完成后，启动后端服务时会自动根据模型定义创建所有必要的表结构，包括用户表、阿里云账号表等。

### 2. 后端部署

#### 安装依赖

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows
venv\Scripts\activate
# Linux
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

#### 配置文件

编辑 `backend/.env` 文件，配置数据库连接和JWT密钥:

```env
# 数据库连接信息
DATABASE_URL="mysql+pymysql://aliyun_ops:your_password@localhost/aliyun_ops"

# JWT密钥
SECRET_KEY="your_secret_key"

# 阿里云SDK配置
ALIYUN_ACCESS_KEY="your_aliyun_access_key"
ALIYUN_ACCESS_KEY_SECRET="your_aliyun_access_key_secret"
```

#### 启动后端服务

```bash
# 启动FastAPI服务（会自动创建数据库表结构）
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

**注意**：首次启动后端服务时，FastAPI会自动根据模型定义创建所有必要的数据库表结构，包括用户表、阿里云账号表等。

### 3. 前端部署

#### 安装依赖

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install
```

#### 配置文件

编辑 `frontend/.env` 文件，配置API地址:

```env
VITE_API_BASE_URL="http://localhost:8000/api"
```

#### 开发环境启动

```bash
# 启动开发服务器
npm run dev
```

#### 生产环境构建

```bash
# 构建生产版本
npm run build

# 构建产物将在 dist 目录中
```

## 使用指南

### 1. 首次登录

1. 打开浏览器，访问前端地址（默认：http://localhost:5173）
2. 首次使用需要注册管理员账号
3. 登录系统后，进入「账号管理」页面添加阿里云账号信息

### 2. 核心功能使用

#### ECS管理
- **实例列表**: 查看所有ECS实例状态和配置
- **实例操作**: 启动、停止、重启实例
- **批量操作**: 选择多个实例进行批量操作
- **实例详情**: 查看实例详细信息和监控数据

#### RDS管理
- **实例列表**: 查看所有RDS实例状态和配置
- **实例操作**: 重启实例、修改参数
- **监控数据**: 查看数据库性能监控

#### OSS管理
- **存储桶列表**: 查看所有OSS存储桶
- **文件管理**: 上传、下载、删除文件
- **存储分析**: 查看存储使用情况

#### 云监控
- **监控面板**: 查看所有资源的监控数据
- **告警管理**: 配置和管理告警规则

#### 批量操作
- **任务创建**: 创建批量操作任务
- **任务管理**: 查看任务执行状态和结果
- **并行执行**: 支持多任务并行执行

#### 自动化任务
- **任务创建**: 创建定时执行的自动化任务
- **任务调度**: 配置任务执行时间和频率
- **任务管理**: 查看任务执行历史和状态

### 3. 常见操作示例

#### 添加阿里云账号
1. 进入「账号管理」页面
2. 点击「添加账号」按钮
3. 填写阿里云Access Key和Access Key Secret
4. 选择账号类型和权限范围
5. 点击「保存」按钮

#### 创建ECS实例
1. 进入「ECS管理」页面
2. 点击「创建实例」按钮
3. 填写实例配置信息
4. 选择镜像和网络配置
5. 点击「创建」按钮

#### 配置自动备份任务
1. 进入「自动化任务」页面
2. 点击「创建任务」按钮
3. 选择任务类型为「备份」
4. 选择要备份的资源
5. 配置执行时间和频率
6. 点击「保存」按钮

## 故障排查

### 常见问题及解决方案

#### 1. 后端服务启动失败
- **问题**: 数据库连接失败
  **解决方案**: 检查数据库服务是否启动，数据库连接信息是否正确

- **问题**: 依赖包安装失败
  **解决方案**: 确保Python版本正确，网络连接正常，尝试使用国内镜像源

#### 2. 前端页面无法访问
- **问题**: 后端API地址配置错误
  **解决方案**: 检查 `.env` 文件中的API地址配置

- **问题**: 跨域请求失败
  **解决方案**: 确保后端服务已启动，CORS配置正确

#### 3. 阿里云API调用失败
- **问题**: Access Key无效
  **解决方案**: 检查阿里云账号信息是否正确，Access Key是否过期

- **问题**: 权限不足
  **解决方案**: 确保阿里云账号具备相应服务的API调用权限

### 日志查看

- **后端日志**: 查看FastAPI服务控制台输出
- **前端日志**: 打开浏览器开发者工具，查看控制台输出
- **数据库日志**: 查看MariaDB日志文件

## 安全建议

1. **生产环境部署建议**:
   - 使用HTTPS协议
   - 配置防火墙，限制访问IP
   - 定期更新依赖包
   - 使用强密码和密钥

2. **权限管理建议**:
   - 遵循最小权限原则
   - 定期审查和更新阿里云账号权限
   - 启用多因素认证

3. **数据安全建议**:
   - 定期备份数据库
   - 加密存储敏感信息
   - 审计关键操作日志

## 升级与维护

### 系统升级

1. **后端升级**:
   - 备份数据库
   - 更新代码
   - 重新安装依赖
   - 重启服务

2. **前端升级**:
   - 更新代码
   - 重新构建
   - 部署新的构建产物

### 定期维护

1. **数据库维护**:
   - 定期优化数据库表
   - 清理过期数据
   - 备份数据库

2. **系统维护**:
   - 检查服务运行状态
   - 监控系统资源使用情况
   - 清理日志文件

## 联系与支持

如果您在使用过程中遇到问题，可以参考以下资源:

- **阿里云官方文档**: https://help.aliyun.com/
- **FastAPI文档**: https://fastapi.tiangolo.com/
- **Vue文档**: https://vuejs.org/

---

**注意**: 本指南仅供参考，实际部署和使用时请根据您的具体环境进行调整。