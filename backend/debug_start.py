import sys
import traceback

print("Python version:", sys.version)
print("Python executable:", sys.executable)
print("\nStarting backend service...\n")

try:
    # 导入所有必要的模块
    print("1. Importing logging...")
    import logging
    print("   Success")
    
    print("2. Importing FastAPI...")
    from fastapi import FastAPI
    print("   Success")
    
    print("3. Importing CORS middleware...")
    from fastapi.middleware.cors import CORSMiddleware
    print("   Success")
    
    print("4. Importing routers...")
    from routers import auth, ecs, rds, oss, monitor, captcha
    print("   Success")
    
    print("5. Importing database models...")
    from models.database import engine, Base
    print("   Success")
    
    print("6. Importing uvicorn...")
    import uvicorn
    print("   Success")
    
    print("\nAll imports successful!")
    
    # 配置日志
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info("Creating database tables...")
    
    # 创建数据库表
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully")
    
    # 创建FastAPI应用
    logger.info("Creating FastAPI application...")
    app = FastAPI(
        title="阿里云运维平台API",
        description="用于管理阿里云资源的后端API服务",
        version="1.0.0"
    )
    logger.info("FastAPI application created successfully")
    
    # 添加CORS中间件
    logger.info("Adding CORS middleware...")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Captcha-Id"]
    )
    logger.info("CORS middleware added successfully")
    
    # 注册路由
    logger.info("Registering routers...")
    app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
    app.include_router(ecs.router, prefix="/api/ecs", tags=["ECS"])
    app.include_router(rds.router, prefix="/api/rds", tags=["RDS"])
    app.include_router(oss.router, prefix="/api/oss", tags=["OSS"])
    app.include_router(monitor.router, prefix="/api/monitor", tags=["监控"])
    app.include_router(captcha.router, prefix="/api/captcha", tags=["验证码"])
    logger.info("Routers registered successfully")
    
    # 根路径
    @app.get("/")
    def read_root():
        return {"message": "阿里云运维平台API服务运行中"}
    
    # 健康检查
    @app.get("/health")
    def health_check():
        return {"status": "healthy"}
    
    logger.info("Backend service started successfully")
    logger.info("Starting uvicorn server on http://0.0.0.0:8000")
    
    # 运行服务
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
    
except Exception as e:
    print(f"\nERROR: Backend service failed to start: {str(e)}")
    print("\nFull traceback:")
    traceback.print_exc()
    sys.exit(1)
