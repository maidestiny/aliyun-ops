from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from models.database import Base

class User(Base):
    """用户模型"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    nickname = Column(String(50))
    email = Column(String(100), unique=True, index=True)
    phone = Column(String(20))
    role = Column(String(20), default="user")  # user, admin
    status = Column(Integer, default=1)  # 1: 启用, 0: 禁用
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', role='{self.role}')>"

class AliyunAccount(Base):
    """阿里云账号配置模型"""
    __tablename__ = "aliyun_accounts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    name = Column(String(100), nullable=False)  # 账号名称
    access_key_id = Column(String(100), nullable=False)  # AccessKey ID
    access_key_secret = Column(String(100), nullable=False)  # AccessKey Secret
    region_id = Column(String(20), default="cn-hangzhou")  # 区域ID
    is_default = Column(Integer, default=0)  # 是否默认账号
    status = Column(Integer, default=1)  # 1: 启用, 0: 禁用
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<AliyunAccount(id={self.id}, name='{self.name}', region_id='{self.region_id}')>"