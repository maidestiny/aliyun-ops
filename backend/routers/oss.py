from fastapi import APIRouter, Depends, HTTPException, Query, Body, UploadFile, File
from typing import List, Optional, Union
from routers.auth import get_current_user
from models.user import User
from services.oss_service import OSSService

router = APIRouter()


@router.get("/buckets", response_model=dict)
def list_oss_buckets(
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """获取OSS存储桶列表
    
    Args:
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: OSS存储桶列表
    """
    result = OSSService.list_buckets(region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.get("/bucket/{bucket_name}", response_model=dict)
def get_oss_bucket_info(
    bucket_name: str,
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """获取OSS存储桶信息
    
    Args:
        bucket_name: 存储桶名称
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: OSS存储桶详细信息
    """
    result = OSSService.get_bucket_info(bucket_name, region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.get("/objects/{bucket_name}", response_model=dict)
def list_oss_objects(
    bucket_name: str,
    prefix: Optional[str] = Query(None, description="前缀"),
    delimiter: Optional[str] = Query(None, description="分隔符"),
    max_keys: int = Query(100, ge=1, le=1000, description="最大数量"),
    marker: Optional[str] = Query(None, description="标记"),
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """获取OSS存储桶中的对象列表
    
    Args:
        bucket_name: 存储桶名称
        prefix: 前缀
        delimiter: 分隔符
        max_keys: 最大数量
        marker: 标记
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 对象列表
    """
    result = OSSService.list_objects(
        bucket_name, prefix, delimiter, max_keys, marker, region_id
    )
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.post("/upload/{bucket_name}", response_model=dict)
async def upload_oss_object(
    bucket_name: str,
    object_key: str = Body(..., description="对象键"),
    file: UploadFile = File(..., description="文件"),
    content_type: Optional[str] = Body(None, description="内容类型"),
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """上传对象到OSS存储桶
    
    Args:
        bucket_name: 存储桶名称
        object_key: 对象键
        file: 文件
        content_type: 内容类型
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 操作结果
    """
    try:
        # 读取文件内容
        content = await file.read()
        
        # 上传文件
        result = OSSService.put_object(
            bucket_name, object_key, content, content_type, region_id
        )
        
        if result['code'] != 200:
            raise HTTPException(status_code=result['code'], detail=result['message'])
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f'上传文件失败: {str(e)}')


@router.get("/object/{bucket_name}/{object_key}", response_model=dict)
def get_oss_object(
    bucket_name: str,
    object_key: str,
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """获取OSS对象
    
    Args:
        bucket_name: 存储桶名称
        object_key: 对象键
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 对象内容和元数据
    """
    result = OSSService.get_object(bucket_name, object_key, region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.delete("/object/{bucket_name}/{object_key}", response_model=dict)
def delete_oss_object(
    bucket_name: str,
    object_key: str,
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """删除OSS对象
    
    Args:
        bucket_name: 存储桶名称
        object_key: 对象键
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 操作结果
    """
    result = OSSService.delete_object(bucket_name, object_key, region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.delete("/objects/{bucket_name}", response_model=dict)
def batch_delete_oss_objects(
    bucket_name: str,
    object_keys: List[str] = Body(..., description="对象键列表"),
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """批量删除OSS对象
    
    Args:
        bucket_name: 存储桶名称
        object_keys: 对象键列表
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 操作结果
    """
    if not object_keys or len(object_keys) == 0:
        raise HTTPException(status_code=400, detail="对象键列表不能为空")
    if len(object_keys) > 1000:
        raise HTTPException(status_code=400, detail="对象键列表长度不能超过1000")
    
    result = OSSService.batch_delete_objects(bucket_name, object_keys, region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result


@router.get("/object-url/{bucket_name}/{object_key}", response_model=dict)
def get_oss_object_url(
    bucket_name: str,
    object_key: str,
    expires: int = Query(3600, ge=1, le=86400, description="过期时间（秒）"),
    region_id: Optional[str] = Query(None, description="区域ID"),
    current_user: User = Depends(get_current_user)
):
    """获取OSS对象的临时URL
    
    Args:
        bucket_name: 存储桶名称
        object_key: 对象键
        expires: 过期时间（秒）
        region_id: 区域ID
        current_user: 当前用户
    
    Returns:
        dict: 临时URL
    """
    result = OSSService.get_object_url(bucket_name, object_key, expires, region_id)
    if result['code'] != 200:
        raise HTTPException(status_code=result['code'], detail=result['message'])
    return result