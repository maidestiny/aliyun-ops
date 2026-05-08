import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import auth, ecs, rds, oss, monitor, captcha, workorder
from models.database import engine, Base

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ZXT运维平台API",
    description="用于管理阿里云资源的后端API服务",
    version="1.0.0",
    docs_url=None,
    redoc_url=None
)

logger.info("ZXT运维平台API服务启动中...")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Captcha-Id"]
)

app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(ecs.router, prefix="/api/ecs", tags=["ECS"])
app.include_router(rds.router, prefix="/api/rds", tags=["RDS"])
app.include_router(oss.router, prefix="/api/oss", tags=["OSS"])
app.include_router(monitor.router, prefix="/api/monitor", tags=["监控"])
app.include_router(captcha.router, prefix="/api/captcha", tags=["验证码"])
app.include_router(workorder.router, prefix="/api/workorders", tags=["运维工单"])

@app.get("/")
def read_root():
    return {"message": "阿里云运维平台API服务运行中"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
