from fastapi import APIRouter, Depends, HTTPException, Query, Body
from typing import List, Optional, Dict, Any
from routers.auth import get_current_user
from models.user import User
from services.batch_service import BatchService
from services.auto_task_service import auto_task_service

router = APIRouter()


@router.post("/ecs/operation", response_model=dict)
def batch_ecs_operation(
    operation: str = Body(..., description="操作类型（start、stop、restart）"),
    instance_ids: List[str] = Body(..., description="ECS实例ID列表"),
    region_id: Optional[str] = Body(None, description="区域ID"),
    force: bool = Body(False, description="是否强制操作"),
    current_user: User = Depends(get_current_user)
):
    """批量执行ECS操作
    
    Args:
        operation: 操作类型（start、stop、restart）
        instance_ids: ECS实例ID列表
        region_id: 区域ID
        force: 是否强制操作
        current_user: 当前用户
    
    Returns:
        dict: 操作结果
    """
    result = BatchService.batch_ecs_operation(operation, instance_ids, region_id, force)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.post("/oss/operation", response_model=dict)
def batch_oss_operation(
    operation: str = Body(..., description="操作类型（delete）"),
    bucket_name: str = Body(..., description="存储桶名称"),
    object_keys: List[str] = Body(..., description="对象键列表"),
    region_id: Optional[str] = Body(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """批量执行OSS操作
    
    Args:
        operation: 操作类型（delete）
        bucket_name: 存储桶名称
        object_keys: 对象键列表
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 操作结果
    """
    result = BatchService.batch_oss_operation(operation, bucket_name, object_keys, region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.post("/parallel/execute", response_model=dict)
def parallel_execute_tasks(
    tasks: List[Dict[str, Any]] = Body(..., description="任务列表"),
    max_workers: int = Body(10, ge=1, le=50, description="最大工作线程数"),
    current_user: User = Depends(get_current_user)
):
    """并行执行多个任务
    
    Args:
        tasks: 任务列表，每个任务包含service、method、params等字段
        max_workers: 最大工作线程数
        current_user: 当前用户
    
    Returns:
        dict: 执行结果
    """
    result = BatchService.parallel_execute_tasks(tasks, max_workers)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.post("/auto/task/create", response_model=dict)
def create_auto_task(
    name: str = Body(..., description="任务名称"),
    description: str = Body(..., description="任务描述"),
    trigger_type: str = Body(..., description="触发器类型（cron、interval、date）"),
    trigger_config: Dict[str, Any] = Body(..., description="触发器配置"),
    tasks: List[Dict[str, Any]] = Body(..., description="子任务列表"),
    current_user: User = Depends(get_current_user)
):
    """创建自动化任务
    
    Args:
        name: 任务名称
        description: 任务描述
        trigger_type: 触发器类型（cron、interval、date）
        trigger_config: 触发器配置
        tasks: 子任务列表
        current_user: 当前用户
    
    Returns:
        dict: 操作结果
    """
    result = auto_task_service.create_task(
        name, description, trigger_type, trigger_config, tasks
    )
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.get("/auto/tasks", response_model=dict)
def list_auto_tasks(
    current_user: User = Depends(get_current_user)
):
    """获取自动化任务列表
    
    Args:
        current_user: 当前用户
    
    Returns:
        dict: 任务列表
    """
    result = auto_task_service.list_tasks()
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.get("/auto/task/{task_id}", response_model=dict)
def get_auto_task(
    task_id: str,
    current_user: User = Depends(get_current_user)
):
    """获取自动化任务详情
    
    Args:
        task_id: 任务ID
        current_user: 当前用户
    
    Returns:
        dict: 任务详情
    """
    result = auto_task_service.get_task(task_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.put("/auto/task/{task_id}", response_model=dict)
def update_auto_task(
    task_id: str,
    name: Optional[str] = Body(None, description="任务名称"),
    description: Optional[str] = Body(None, description="任务描述"),
    trigger_type: Optional[str] = Body(None, description="触发器类型"),
    trigger_config: Optional[Dict[str, Any]] = Body(None, description="触发器配置"),
    tasks: Optional[List[Dict[str, Any]]] = Body(None, description="子任务列表"),
    status: Optional[str] = Body(None, description="任务状态"),
    current_user: User = Depends(get_current_user)
):
    """更新自动化任务
    
    Args:
        task_id: 任务ID
        name: 任务名称
        description: 任务描述
        trigger_type: 触发器类型
        trigger_config: 触发器配置
        tasks: 子任务列表
        status: 任务状态
        current_user: 当前用户
    
    Returns:
        dict: 操作结果
    """
    result = auto_task_service.update_task(
        task_id, name, description, trigger_type, trigger_config, tasks, status
    )
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.delete("/auto/task/{task_id}", response_model=dict)
def delete_auto_task(
    task_id: str,
    current_user: User = Depends(get_current_user)
):
    """删除自动化任务
    
    Args:
        task_id: 任务ID
        current_user: 当前用户
    
    Returns:
        dict: 操作结果
    """
    result = auto_task_service.delete_task(task_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.post("/auto/task/{task_id}/execute", response_model=dict)
def execute_auto_task(
    task_id: str,
    current_user: User = Depends(get_current_user)
):
    """立即执行自动化任务
    
    Args:
        task_id: 任务ID
        current_user: 当前用户
    
    Returns:
        dict: 操作结果
    """
    result = auto_task_service.execute_task(task_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result