from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from routers.auth import get_current_user
from models.user import User
from services.ecs_service import ECSService

router = APIRouter()


@router.get("/list", response_model=dict)
def list_ecs_instances(
    page_size: int = Query(10, ge=1, le=100, description="每页大小"),
    page_number: int = Query(1, ge=1, description="页码"),
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """获取ECS实例列表
    
    Args:
        page_size: 每页大小
        page_number: 页码
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: ECS实例列表和分页信息
    """
    result = ECSService.list_instances(page_size, page_number, region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.get("/detail/{instance_id}", response_model=dict)
def get_ecs_instance_detail(
    instance_id: str,
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """获取ECS实例详情
    
    Args:
        instance_id: ECS实例ID
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: ECS实例详细信息
    """
    result = ECSService.get_instance_detail(instance_id, region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.post("/start/{instance_id}", response_model=dict)
def start_ecs_instance(
    instance_id: str,
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """启动ECS实例
    
    Args:
        instance_id: ECS实例ID
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 操作结果
    """
    result = ECSService.start_instance(instance_id, region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.post("/stop/{instance_id}", response_model=dict)
def stop_ecs_instance(
    instance_id: str,
    force_stop: bool = Query(False, description="是否强制停止"),
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """停止ECS实例
    
    Args:
        instance_id: ECS实例ID
        force_stop: 是否强制停止
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 操作结果
    """
    result = ECSService.stop_instance(instance_id, force_stop, region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.post("/restart/{instance_id}", response_model=dict)
def restart_ecs_instance(
    instance_id: str,
    force_restart: bool = Query(False, description="是否强制重启"),
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """重启ECS实例
    
    Args:
        instance_id: ECS实例ID
        force_restart: 是否强制重启
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 操作结果
    """
    result = ECSService.restart_instance(instance_id, force_restart, region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.post("/batch/start", response_model=dict)
def batch_start_ecs_instances(
    instance_ids: List[str] = Query(..., description="ECS实例ID列表"),
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """批量启动ECS实例
    
    Args:
        instance_ids: ECS实例ID列表
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 操作结果
    """
    if not instance_ids or len(instance_ids) == 0:
        raise HTTPException(status_code=400, detail="ECS实例ID列表不能为空")
    if len(instance_ids) > 100:
        raise HTTPException(status_code=400, detail="ECS实例ID列表长度不能超过100")
    
    result = ECSService.batch_start_instances(instance_ids, region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.post("/batch/stop", response_model=dict)
def batch_stop_ecs_instances(
    instance_ids: List[str] = Query(..., description="ECS实例ID列表"),
    force_stop: bool = Query(False, description="是否强制停止"),
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """批量停止ECS实例
    
    Args:
        instance_ids: ECS实例ID列表
        force_stop: 是否强制停止
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 操作结果
    """
    if not instance_ids or len(instance_ids) == 0:
        raise HTTPException(status_code=400, detail="ECS实例ID列表不能为空")
    if len(instance_ids) > 100:
        raise HTTPException(status_code=400, detail="ECS实例ID列表长度不能超过100")
    
    result = ECSService.batch_stop_instances(instance_ids, force_stop, region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.post("/batch/restart", response_model=dict)
def batch_restart_ecs_instances(
    instance_ids: List[str] = Query(..., description="ECS实例ID列表"),
    force_restart: bool = Query(False, description="是否强制重启"),
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """批量重启ECS实例
    
    Args:
        instance_ids: ECS实例ID列表
        force_restart: 是否强制重启
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 操作结果
    """
    if not instance_ids or len(instance_ids) == 0:
        raise HTTPException(status_code=400, detail="ECS实例ID列表不能为空")
    if len(instance_ids) > 100:
        raise HTTPException(status_code=400, detail="ECS实例ID列表长度不能超过100")
    
    result = ECSService.batch_restart_instances(instance_ids, force_restart, region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result