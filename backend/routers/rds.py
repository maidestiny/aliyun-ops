from fastapi import APIRouter, Depends, HTTPException, Query, Body
from typing import List, Optional
from routers.auth import get_current_user
from models.user import User
from services.rds_service import RDSService

router = APIRouter()


@router.get("/list", response_model=dict)
def list_rds_instances(
    page_size: int = Query(10, ge=1, le=100, description="每页大小"),
    page_number: int = Query(1, ge=1, description="页码"),
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """获取RDS实例列表
    
    Args:
        page_size: 每页大小
        page_number: 页码
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: RDS实例列表和分页信息
    """
    result = RDSService.list_instances(page_size, page_number, region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.get("/detail/{db_instance_id}", response_model=dict)
def get_rds_instance_detail(
    db_instance_id: str,
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """获取RDS实例详情
    
    Args:
        db_instance_id: RDS实例ID
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: RDS实例详细信息
    """
    result = RDSService.get_instance_full_detail(db_instance_id, region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.post("/restart/{db_instance_id}", response_model=dict)
def restart_rds_instance(
    db_instance_id: str,
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """重启RDS实例
    
    Args:
        db_instance_id: RDS实例ID
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 操作结果
    """
    result = RDSService.restart_instance(db_instance_id, region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.post("/modify-spec/{db_instance_id}", response_model=dict)
def modify_rds_instance_spec(
    db_instance_id: str,
    db_instance_class: str = Body(..., description="实例规格"),
    db_instance_storage: Optional[int] = Body(None, description="存储容量"),
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """修改RDS实例规格
    
    Args:
        db_instance_id: RDS实例ID
        db_instance_class: 实例规格
        db_instance_storage: 存储容量（可选）
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 操作结果
    """
    if not db_instance_class:
        raise HTTPException(status_code=400, detail="实例规格不能为空")
    
    result = RDSService.modify_instance_spec(
        db_instance_id, db_instance_class, db_instance_storage, region_id
    )
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.get("/backups/{db_instance_id}", response_model=dict)
def list_rds_backups(
    db_instance_id: str,
    page_size: int = Query(10, ge=1, le=100, description="每页大小"),
    page_number: int = Query(1, ge=1, description="页码"),
    backup_type: Optional[str] = Query(None, description="备份类型（FullBackup、IncrementalBackup）"),
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """查询RDS实例备份
    
    Args:
        db_instance_id: RDS实例ID
        page_size: 每页大小
        page_number: 页码
        backup_type: 备份类型
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 备份列表和分页信息
    """
    result = RDSService.describe_backups(
        db_instance_id, page_size, page_number, backup_type, region_id
    )
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.post("/backups/create/{db_instance_id}", response_model=dict)
def create_rds_backup(
    db_instance_id: str,
    backup_type: str = Body("FullBackup", description="备份类型（FullBackup、IncrementalBackup）"),
    backup_desc: Optional[str] = Body(None, description="备份描述"),
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """创建RDS实例备份
    
    Args:
        db_instance_id: RDS实例ID
        backup_type: 备份类型
        backup_desc: 备份描述
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 操作结果
    """
    if backup_type not in ['FullBackup', 'IncrementalBackup']:
        raise HTTPException(status_code=400, detail="备份类型必须是FullBackup或IncrementalBackup")
    
    result = RDSService.create_backup(
        db_instance_id, backup_type, backup_desc, region_id
    )
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result