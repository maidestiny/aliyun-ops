from typing import List, Dict, Optional, BinaryIO, Union
import oss2
from utils.aliyun_client import aliyun_client

class OSSService:
    """OSS服务管理类"""
    
    @staticmethod
    def list_buckets(region_id: Optional[str] = None) -> Dict:
        """获取OSS存储桶列表
        
        Args:
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: OSS存储桶列表
        """
        try:
            # OSS SDK的Bucket列表获取需要使用service client
            # 这里使用oss2的service方法
            auth = oss2.Auth(
                aliyun_client.access_key_id,
                aliyun_client.access_key_secret
            )
            
            # 构建service client
            if region_id:
                endpoint = f'https://oss-{region_id}.aliyuncs.com'
            else:
                endpoint = f'https://oss-{aliyun_client.region_id}.aliyuncs.com'
            
            service = oss2.Service(auth, endpoint)
            
            # 获取存储桶列表
            buckets = []
            for bucket_info in oss2.BucketIterator(service):
                buckets.append({
                    'name': bucket_info.name,
                    'location': bucket_info.location,
                    'creation_date': bucket_info.creation_date
                })
            
            return {
                'code': 200,
                'message': '获取成功',
                'data': {
                    'buckets': buckets,
                    'total_count': len(buckets)
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'获取OSS存储桶列表失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def get_bucket_info(bucket_name: str, region_id: Optional[str] = None) -> Dict:
        """获取OSS存储桶信息
        
        Args:
            bucket_name: 存储桶名称
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: OSS存储桶详细信息
        """
        try:
            bucket = aliyun_client.get_oss_bucket(bucket_name, region_id)
            
            # 获取存储桶信息
            bucket_info = bucket.get_bucket_info()
            
            info = {
                'name': bucket_info.name,
                'location': bucket_info.location,
                'creation_date': bucket_info.creation_date,
                'extranet_endpoint': bucket_info.extranet_endpoint,
                'intranet_endpoint': bucket_info.intranet_endpoint,
                'owner_id': bucket_info.owner.id,
                'owner_name': bucket_info.owner.display_name
            }
            
            return {
                'code': 200,
                'message': '获取成功',
                'data': info
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'获取OSS存储桶信息失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def list_objects(
        bucket_name: str,
        prefix: Optional[str] = None,
        delimiter: Optional[str] = None,
        max_keys: int = 100,
        marker: Optional[str] = None,
        region_id: Optional[str] = None
    ) -> Dict:
        """获取OSS存储桶中的对象列表
        
        Args:
            bucket_name: 存储桶名称
            prefix: 前缀
            delimiter: 分隔符
            max_keys: 最大数量
            marker: 标记
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: 对象列表
        """
        try:
            bucket = aliyun_client.get_oss_bucket(bucket_name, region_id)
            
            # 构建参数
            params = {
                'max_keys': max_keys
            }
            if prefix:
                params['prefix'] = prefix
            if delimiter:
                params['delimiter'] = delimiter
            if marker:
                params['marker'] = marker
            
            # 获取对象列表
            objects = []
            for obj in oss2.ObjectIteratorV2(bucket, **params):
                objects.append({
                    'key': obj.key,
                    'last_modified': obj.last_modified,
                    'etag': obj.etag,
                    'size': obj.size,
                    'storage_class': obj.storage_class
                })
            
            return {
                'code': 200,
                'message': '获取成功',
                'data': {
                    'objects': objects,
                    'total_count': len(objects),
                    'prefix': prefix,
                    'delimiter': delimiter,
                    'max_keys': max_keys,
                    'marker': marker
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'获取OSS对象列表失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def put_object(
        bucket_name: str,
        object_key: str,
        content: Union[str, bytes, BinaryIO],
        content_type: Optional[str] = None,
        region_id: Optional[str] = None
    ) -> Dict:
        """上传对象到OSS存储桶
        
        Args:
            bucket_name: 存储桶名称
            object_key: 对象键
            content: 内容
            content_type: 内容类型
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: 操作结果
        """
        try:
            bucket = aliyun_client.get_oss_bucket(bucket_name, region_id)
            
            # 上传对象
            headers = {}
            if content_type:
                headers['Content-Type'] = content_type
            
            result = bucket.put_object(object_key, content, headers=headers)
            
            return {
                'code': 200,
                'message': '上传成功',
                'data': {
                    'bucket_name': bucket_name,
                    'object_key': object_key,
                    'etag': result.etag,
                    'request_id': result.request_id
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'上传对象失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def get_object(
        bucket_name: str,
        object_key: str,
        region_id: Optional[str] = None
    ) -> Dict:
        """获取OSS对象
        
        Args:
            bucket_name: 存储桶名称
            object_key: 对象键
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: 对象内容和元数据
        """
        try:
            bucket = aliyun_client.get_oss_bucket(bucket_name, region_id)
            
            # 获取对象
            result = bucket.get_object(object_key)
            
            # 读取内容
            content = result.read()
            
            # 获取元数据
            headers = result.headers
            
            return {
                'code': 200,
                'message': '获取成功',
                'data': {
                    'bucket_name': bucket_name,
                    'object_key': object_key,
                    'content': content,
                    'content_type': headers.get('Content-Type'),
                    'content_length': headers.get('Content-Length'),
                    'last_modified': headers.get('Last-Modified'),
                    'etag': headers.get('ETag')
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'获取对象失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def delete_object(
        bucket_name: str,
        object_key: str,
        region_id: Optional[str] = None
    ) -> Dict:
        """删除OSS对象
        
        Args:
            bucket_name: 存储桶名称
            object_key: 对象键
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: 操作结果
        """
        try:
            bucket = aliyun_client.get_oss_bucket(bucket_name, region_id)
            
            # 删除对象
            result = bucket.delete_object(object_key)
            
            return {
                'code': 200,
                'message': '删除成功',
                'data': {
                    'bucket_name': bucket_name,
                    'object_key': object_key,
                    'request_id': result.request_id
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'删除对象失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def batch_delete_objects(
        bucket_name: str,
        object_keys: List[str],
        region_id: Optional[str] = None
    ) -> Dict:
        """批量删除OSS对象
        
        Args:
            bucket_name: 存储桶名称
            object_keys: 对象键列表
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: 操作结果
        """
        try:
            bucket = aliyun_client.get_oss_bucket(bucket_name, region_id)
            
            # 批量删除对象
            result = bucket.batch_delete_objects(object_keys)
            
            return {
                'code': 200,
                'message': '批量删除成功',
                'data': {
                    'bucket_name': bucket_name,
                    'deleted_keys': result.deleted_keys,
                    'request_id': result.request_id
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'批量删除对象失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def get_object_url(
        bucket_name: str,
        object_key: str,
        expires: int = 3600,
        region_id: Optional[str] = None
    ) -> Dict:
        """获取OSS对象的临时URL
        
        Args:
            bucket_name: 存储桶名称
            object_key: 对象键
            expires: 过期时间（秒）
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: 临时URL
        """
        try:
            bucket = aliyun_client.get_oss_bucket(bucket_name, region_id)
            
            # 生成临时URL
            url = bucket.sign_url('GET', object_key, expires)
            
            return {
                'code': 200,
                'message': '获取成功',
                'data': {
                    'bucket_name': bucket_name,
                    'object_key': object_key,
                    'url': url,
                    'expires': expires
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'获取对象URL失败: {str(e)}',
                'data': {}
            }