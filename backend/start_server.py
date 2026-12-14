import traceback
import logging
import os

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

try:
    logger.info("正在启动后端服务...")
    # 导入所有必要的模块
    from fastapi import FastAPI
    from fastapi.middleware.cors import CORSMiddleware
    from routers import auth, ecs, rds, oss, monitor, captcha
    from models.database import engine, Base
    
    logger.info("所有模块导入成功")
    
    # 创建数据库表
    Base.metadata.create_all(bind=engine)
    logger.info("数据库表创建成功")
    
    # 创建FastAPI应用
    app = FastAPI(
        title="阿里云运维平台API",
        description="用于管理阿里云资源的后端API服务",
        version="1.0.0"
    )
    
    logger.info("FastAPI应用创建成功")
    
    # 添加CORS中间件
    app.add_middleware(
        CORSMiddleware,
        allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173").split(","),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Captcha-Id"]
    )
    
    # 注册路由
    app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
    app.include_router(ecs.router, prefix="/api/ecs", tags=["ECS"])
    app.include_router(rds.router, prefix="/api/rds", tags=["RDS"])
    app.include_router(oss.router, prefix="/api/oss", tags=["OSS"])
    app.include_router(monitor.router, prefix="/api/monitor", tags=["监控"])
    app.include_router(captcha.router, prefix="/api/captcha", tags=["验证码"])
    
    logger.info("路由注册成功")
    
    # 根路径
    @app.get("/")
    def read_root():
        return {"message": "阿里云运维平台API服务运行中"}
    
    # 健康检查
    @app.get("/health")
    def health_check():
        return {"status": "healthy"}
    
    logger.info("后端服务启动成功")
    
    # 运行服务
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
    
except Exception as e:
    logger.error(f"后端服务启动失败: {str(e)}")
    traceback.print_exc()
