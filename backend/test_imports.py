import traceback

print("开始测试导入...")

try:
    print("1. 导入logging")
    import logging
    print("   成功")
    
    print("2. 导入FastAPI")
    from fastapi import FastAPI
    print("   成功")
    
    print("3. 导入CORS中间件")
    from fastapi.middleware.cors import CORSMiddleware
    print("   成功")
    
    print("4. 导入routers")
    from routers import auth, ecs, rds, oss, monitor, captcha
    print("   成功")
    
    print("5. 导入数据库模型")
    from models.database import engine, Base
    print("   成功")
    
    print("6. 导入uvicorn")
    import uvicorn
    print("   成功")
    
    print("所有导入测试成功！")
    
except Exception as e:
    print(f"导入失败: {str(e)}")
    traceback.print_exc()
