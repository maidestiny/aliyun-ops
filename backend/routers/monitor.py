from fastapi import APIRouter, Depends, HTTPException, Query, Body
from typing import List, Optional, Dict
from routers.auth import get_current_user
from models.user import User
from services.monitor_service import MonitorService

router = APIRouter()


@router.get("/namespaces", response_model=dict)
def list_monitor_namespaces(
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """获取云监控命名空间列表
    
    Args:
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 命名空间列表
    """
    result = MonitorService.list_namespaces(region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.get("/metrics/definitions", response_model=dict)
def list_monitor_metric_definitions(
    namespace: str = Query(..., description="命名空间"),
    metric_name: Optional[str] = Query(None, description="指标名称"),
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """获取云监控指标定义列表
    
    Args:
        namespace: 命名空间
        metric_name: 指标名称
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 指标定义列表
    """
    result = MonitorService.list_metric_definitions(namespace, metric_name, region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.post("/metrics/data", response_model=dict)
def get_monitor_metric_data(
    namespace: str = Body(..., description="命名空间"),
    metric_name: str = Body(..., description="指标名称"),
    dimensions: List[Dict[str, str]] = Body(..., description="维度列表"),
    start_time: str = Body(..., description="开始时间"),
    end_time: str = Body(..., description="结束时间"),
    period: int = Body(60, ge=60, le=86400, description="统计周期（秒）"),
    statistics: List[str] = Body(["Average"], description="统计方法列表"),
    region_id: Optional[str] = Body(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """获取云监控指标数据
    
    Args:
        namespace: 命名空间
        metric_name: 指标名称
        dimensions: 维度列表
        start_time: 开始时间
        end_time: 结束时间
        period: 统计周期（秒）
        statistics: 统计方法列表
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 指标数据
    """
    result = MonitorService.get_metric_data(
        namespace, metric_name, dimensions, start_time, end_time, period, statistics, region_id
    )
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.get("/alerts/rules", response_model=dict)
def list_monitor_alert_rules(
    name: Optional[str] = Query(None, description="告警规则名称"),
    namespace: Optional[str] = Query(None, description="命名空间"),
    page_size: int = Query(10, ge=1, le=100, description="每页大小"),
    page_number: int = Query(1, ge=1, description="页码"),
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """获取告警规则列表
    
    Args:
        name: 告警规则名称
        namespace: 命名空间
        page_size: 每页大小
        page_number: 页码
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 告警规则列表和分页信息
    """
    result = MonitorService.list_alert_rules(name, namespace, page_size, page_number, region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.get("/alerts/rule/{rule_id}", response_model=dict)
def get_monitor_alert_rule(
    rule_id: str,
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """获取告警规则详情
    
    Args:
        rule_id: 告警规则ID
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 告警规则详细信息
    """
    result = MonitorService.get_alert_rule(rule_id, region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.post("/alerts/rule/create", response_model=dict)
def create_monitor_alert_rule(
    name: str = Body(..., description="告警规则名称"),
    namespace: str = Body(..., description="命名空间"),
    metric_name: str = Body(..., description="指标名称"),
    dimensions: str = Body(..., description="维度"),
    period: int = Body(60, ge=60, le=86400, description="统计周期"),
    statistics: str = Body(..., description="统计方法"),
    comparison_operator: str = Body(..., description="比较运算符"),
    threshold: float = Body(..., description="阈值"),
    evaluation_count: int = Body(1, ge=1, le=10, description="连续触发次数"),
    silence_time: int = Body(3600, ge=0, le=86400, description="静默时间"),
    contact_groups: str = Body(..., description="通知组"),
    enabled: bool = Body(True, description="是否启用"),
    region_id: Optional[str] = Body(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """创建告警规则
    
    Args:
        name: 告警规则名称
        namespace: 命名空间
        metric_name: 指标名称
        dimensions: 维度
        period: 统计周期
        statistics: 统计方法
        comparison_operator: 比较运算符
        threshold: 阈值
        evaluation_count: 连续触发次数
        silence_time: 静默时间
        contact_groups: 通知组
        enabled: 是否启用
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 操作结果
    """
    result = MonitorService.create_alert_rule(
        name, namespace, metric_name, dimensions, period, statistics,
        comparison_operator, threshold, evaluation_count, silence_time,
        contact_groups, enabled, region_id
    )
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.put("/alerts/rule/{rule_id}", response_model=dict)
def update_monitor_alert_rule(
    rule_id: str,
    name: Optional[str] = Body(None, description="告警规则名称"),
    metric_name: Optional[str] = Body(None, description="指标名称"),
    dimensions: Optional[str] = Body(None, description="维度"),
    period: Optional[int] = Body(None, ge=60, le=86400, description="统计周期"),
    statistics: Optional[str] = Body(None, description="统计方法"),
    comparison_operator: Optional[str] = Body(None, description="比较运算符"),
    threshold: Optional[float] = Body(None, description="阈值"),
    evaluation_count: Optional[int] = Body(None, ge=1, le=10, description="连续触发次数"),
    silence_time: Optional[int] = Body(None, ge=0, le=86400, description="静默时间"),
    contact_groups: Optional[str] = Body(None, description="通知组"),
    enabled: Optional[bool] = Body(None, description="是否启用"),
    region_id: Optional[str] = Body(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """更新告警规则
    
    Args:
        rule_id: 告警规则ID
        name: 告警规则名称
        metric_name: 指标名称
        dimensions: 维度
        period: 统计周期
        statistics: 统计方法
        comparison_operator: 比较运算符
        threshold: 阈值
        evaluation_count: 连续触发次数
        silence_time: 静默时间
        contact_groups: 通知组
        enabled: 是否启用
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 操作结果
    """
    result = MonitorService.update_alert_rule(
        rule_id, name, metric_name, dimensions, period, statistics,
        comparison_operator, threshold, evaluation_count, silence_time,
        contact_groups, enabled, region_id
    )
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.delete("/alerts/rule/{rule_id}", response_model=dict)
def delete_monitor_alert_rule(
    rule_id: str,
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """删除告警规则
    
    Args:
        rule_id: 告警规则ID
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 操作结果
    """
    result = MonitorService.delete_alert_rule(rule_id, region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.get("/alerts/history", response_model=dict)
def list_monitor_alerts(
    namespace: Optional[str] = Query(None, description="命名空间"),
    metric_name: Optional[str] = Query(None, description="指标名称"),
    start_time: Optional[str] = Query(None, description="开始时间"),
    end_time: Optional[str] = Query(None, description="结束时间"),
    status: Optional[str] = Query(None, description="状态"),
    page_size: int = Query(10, ge=1, le=100, description="每页大小"),
    page_number: int = Query(1, ge=1, description="页码"),
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """获取告警历史
    
    Args:
        namespace: 命名空间
        metric_name: 指标名称
        start_time: 开始时间
        end_time: 结束时间
        status: 状态
        page_size: 每页大小
        page_number: 页码
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 告警历史列表和分页信息
    """
    result = MonitorService.list_alerts(
        namespace, metric_name, start_time, end_time, status, page_size, page_number, region_id
    )
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result