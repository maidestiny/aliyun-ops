"""
数据库初始化脚本
创建表并插入初始数据
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from models.database import Base, engine, SessionLocal
from models.user import User, AliyunAccount
from utils.auth import get_password_hash


def init_database():
    """初始化数据库"""
    print("开始初始化数据库...")
    
    try:
        connection = engine.connect()
        connection.close()
        print("数据库连接成功")
    except Exception as e:
        print(f"数据库连接失败: {e}")
        print("请确保数据库服务已启动，并且数据库已创建")
        return False
    
    print("创建数据表...")
    Base.metadata.create_all(bind=engine)
    print("数据表创建成功")
    
    return True


def init_users():
    """初始化用户数据"""
    print("开始初始化用户数据...")
    
    admin_password = os.getenv("INIT_ADMIN_PASSWORD")
    user_password = os.getenv("INIT_USER_PASSWORD")
    if not admin_password or not user_password:
        print("请先在 .env 中设置 INIT_ADMIN_PASSWORD 和 INIT_USER_PASSWORD")
        return False
    
    db = SessionLocal()
    try:
        admin_user = db.query(User).filter(User.username == "admin").first()
        if admin_user:
            print("管理员用户已存在，跳过创建")
        else:
            admin_user = User(
                username="admin",
                password_hash=get_password_hash(admin_password),
                nickname="系统管理员",
                email="admin@example.com",
                phone="13800000001",
                role="admin",
                status=1
            )
            db.add(admin_user)
            print("管理员用户创建成功: admin")
        
        normal_user = db.query(User).filter(User.username == "user").first()
        if normal_user:
            print("普通用户已存在，跳过创建")
        else:
            normal_user = User(
                username="user",
                password_hash=get_password_hash(user_password),
                nickname="普通用户",
                email="user@example.com",
                phone="13800000002",
                role="user",
                status=1
            )
            db.add(normal_user)
            print("普通用户创建成功: user")
        
        db.commit()
        print("用户数据初始化完成")
        
    except Exception as e:
        db.rollback()
        print(f"用户数据初始化失败: {e}")
        return False
    finally:
        db.close()
    return True


def show_users():
    """显示所有用户"""
    print("\n当前用户列表:")
    print("-" * 80)
    print(f"{'ID':<5} {'用户名':<15} {'昵称':<15} {'角色':<10} {'状态':<10} {'邮箱':<25}")
    print("-" * 80)
    
    db = SessionLocal()
    try:
        users = db.query(User).all()
        for user in users:
            status_text = "启用" if user.status == 1 else "禁用"
            print(f"{user.id:<5} {user.username:<15} {user.nickname:<15} {user.role:<10} {status_text:<10} {user.email or 'N/A':<25}")
    finally:
        db.close()
    print("-" * 80)


def main():
    """主函数"""
    print("=" * 80)
    print("阿里云运维平台 - 数据库初始化")
    print("=" * 80)
    
    if not init_database():
        print("\n数据库初始化失败，请检查配置")
        return
    
    init_users()
    show_users()
    
    print("\n初始化完成!")
    print("\n初始账号信息:")
    print("  管理员: admin (拥有所有权限)")
    print("  普通用户: user (仅监控查看权限)")
    print("  密码为 .env 中 INIT_ADMIN_PASSWORD / INIT_USER_PASSWORD 的值")


if __name__ == "__main__":
    main()
