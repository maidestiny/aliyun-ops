# 阿里云运维平台

一个基于前后端分离架构的阿里云资源运维管理平台，用于小团队管理阿里云 ECS、RDS、OSS、RAM、云监控等服务。

## 技术栈

### 前端
- Vue 3 + Vite
- Element Plus UI 组件库
- Axios + Vue Router + Pinia

### 后端
- Python 3.10 + FastAPI
- SQLAlchemy + PyMySQL
- 阿里云 Python SDK (ECS/RDS/OSS/CMS/STS)
- JWT 认证 + bcrypt 密码加密

## 项目结构

```
aliyun-ops/
├── backend/                    # 后端服务
│   ├── main.py                 # FastAPI 入口
│   ├── routers/                # API 路由
│   │   ├── auth.py             # 认证路由
│   │   ├── ecs.py              # ECS 管理路由
│   │   ├── rds.py              # RDS 管理路由
│   │   ├── oss.py              # OSS 管理路由
│   │   ├── monitor.py          # 监控路由
│   │   └── captcha.py          # 验证码路由
│   ├── services/               # 业务逻辑
│   │   ├── ecs_service.py      # ECS 服务
│   │   ├── rds_service.py      # RDS 服务
│   │   ├── oss_service.py      # OSS 服务
│   │   └── monitor_service.py  # 监控服务
│   ├── models/                 # 数据模型
│   ├── utils/                  # 工具类
│   ├── requirements.txt        # Python 依赖
│   └── .env                    # 环境变量配置
├── frontend/                   # 前端应用
│   ├── src/
│   │   ├── views/              # 页面视图
│   │   ├── components/         # 组件
│   │   ├── router/             # 路由配置
│   │   └── store/              # 状态管理
│   └── package.json
└── DEPLOYMENT_GUIDE.md         # 部署指南
```

## 快速开始

### 环境要求
- Python 3.10+
- Node.js 16+
- MariaDB 10.5+

### 后端启动

```bash
cd backend

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# 安装依赖
pip install -r requirements.txt

# 配置环境变量（编辑 .env 文件）
# 设置数据库连接、阿里云 AccessKey、JWT 密钥等

# 启动服务
python3 -m uvicorn main:app --host 0.0.0.0 --port 8001
```

### 前端启动

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev -- --host 0.0.0.0 --port 5173
```

### 访问地址
- 前端页面: http://localhost:5173
- 后端 API: http://localhost:8001
- API 文档: http://localhost:8001/docs

## 功能特性

- **ECS 管理**: 实例列表、启动/停止/重启、批量操作
- **RDS 管理**: 实例列表、重启、规格修改、备份管理
- **OSS 管理**: 存储桶列表、文件上传/下载/删除
- **云监控**: 资源监控数据展示
- **用户认证**: JWT Token 认证、验证码登录
- **批量操作**: 支持多实例并行操作

## 配置说明

编辑 `backend/.env` 文件配置以下参数：

```env
# 数据库配置
DB_USER=aliyun_ops
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=aliyun_ops

# 阿里云配置
ALIYUN_ACCESS_KEY_ID=your_access_key_id
ALIYUN_ACCESS_KEY_SECRET=your_access_key_secret
ALIYUN_REGION_ID=cn-beijing

# JWT 配置
SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

## 许可证

MIT
