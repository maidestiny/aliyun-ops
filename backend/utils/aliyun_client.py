import os
from pathlib import Path
from dotenv import load_dotenv
from alibabacloud_tea_openapi import models as open_api_models
from alibabacloud_ecs20140526.client import Client as EcsClient
from alibabacloud_rds20140815.client import Client as RdsClient
from alibabacloud_cms20190101.client import Client as CmsClient
from alibabacloud_cms20190101 import models as cms_models
from alibabacloud_sts20150401.client import Client as StsClient
import oss2
import logging

logger = logging.getLogger(__name__)

env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

class AliyunClient:
    """阿里云客户端管理类"""
    
    def __init__(self, access_key_id=None, access_key_secret=None, region_id=None):
        """初始化阿里云客户端
        
        Args:
            access_key_id: 阿里云AccessKey ID
            access_key_secret: 阿里云AccessKey Secret
            region_id: 阿里云区域ID
        """
        self.access_key_id = access_key_id or os.getenv('ALIYUN_ACCESS_KEY_ID')
        self.access_key_secret = access_key_secret or os.getenv('ALIYUN_ACCESS_KEY_SECRET')
        self.region_id = region_id or os.getenv('ALIYUN_REGION_ID', 'cn-hangzhou')
        
        logger.info(f"阿里云客户端初始化 - AccessKey: {self.access_key_id[:8] + '***' if self.access_key_id else 'None'}, Region: {self.region_id}")
        
        self.config = open_api_models.Config(
            access_key_id=self.access_key_id,
            access_key_secret=self.access_key_secret,
            region_id=self.region_id
        )
        
        # 初始化各个服务客户端
        self.ecs_client = {}
        self.rds_clients = {}
        self.cms_client = None
        self.sts_client = None
        self.oss_buckets = {}
    
    def get_ecs_client(self, region_id=None):
        """获取ECS客户端
        
        Args:
            region_id: 区域ID
        
        Returns:
            EcsClient: ECS服务客户端
        """
        actual_region_id = region_id or self.region_id
        
        if not self.access_key_id or not self.access_key_secret:
            raise ValueError('阿里云AccessKey ID和Secret不能为空')
        
        if actual_region_id in self.ecs_client:
            return self.ecs_client[actual_region_id]
        
        request_config = open_api_models.Config(
            access_key_id=self.access_key_id,
            access_key_secret=self.access_key_secret,
            region_id=actual_region_id
        )
        
        self.ecs_client[actual_region_id] = EcsClient(request_config)
        return self.ecs_client[actual_region_id]
    
    def get_rds_client(self, region_id=None):
        """获取RDS客户端
        
        Args:
            region_id: 区域ID
        
        Returns:
            RdsClient: RDS服务客户端
        """
        actual_region_id = region_id or self.region_id
        
        if not self.access_key_id or not self.access_key_secret:
            raise ValueError('阿里云AccessKey ID和Secret不能为空')
        
        if actual_region_id in self.rds_clients:
            return self.rds_clients[actual_region_id]
        
        request_config = open_api_models.Config(
            access_key_id=self.access_key_id,
            access_key_secret=self.access_key_secret,
            region_id=actual_region_id
        )
        
        self.rds_clients[actual_region_id] = RdsClient(request_config)
        return self.rds_clients[actual_region_id]
    
    def get_cms_client(self, region_id=None):
        """获取云监控客户端
        
        Args:
            region_id: 区域ID
        
        Returns:
            CmsClient: 云监控服务客户端
        """
        actual_region_id = region_id or self.region_id
        
        if not self.cms_client:
            cms_config = open_api_models.Config(
                access_key_id=self.access_key_id,
                access_key_secret=self.access_key_secret,
                endpoint=f'metrics.{actual_region_id}.aliyuncs.com'
            )
            self.cms_client = CmsClient(cms_config)
        return self.cms_client
    
    def get_sts_client(self):
        """获取STS客户端
        
        Returns:
            StsClient: STS服务客户端
        """
        if not self.sts_client:
            self.sts_client = StsClient(self.config)
        return self.sts_client
    
    def get_oss_bucket(self, bucket_name, endpoint=None):
        """获取OSS存储桶
        
        Args:
            bucket_name: 存储桶名称
            endpoint: OSS endpoint，默认为region对应的endpoint
        
        Returns:
            oss2.Bucket: OSS存储桶对象
        """
        if bucket_name not in self.oss_buckets:
            if not endpoint:
                endpoint = f'https://oss-{self.region_id}.aliyuncs.com'
            
            # 创建OSS认证对象
            auth = oss2.Auth(self.access_key_id, self.access_key_secret)
            
            # 创建存储桶对象
            bucket = oss2.Bucket(auth, endpoint, bucket_name)
            self.oss_buckets[bucket_name] = bucket
        
        return self.oss_buckets[bucket_name]
    
    def list_regions(self):
        """获取可用的区域列表
        
        Returns:
            list: 区域列表
        """
        try:
            ecs_client = self.get_ecs_client()
            from alibabacloud_ecs20140526 import models as ecs_models
            
            request = ecs_models.DescribeRegionsRequest()
            response = ecs_client.describe_regions(request)
            
            regions = []
            if hasattr(response, 'body') and hasattr(response.body, 'Regions'):
                for region in response.body.Regions.Region:
                    regions.append({
                        'RegionId': region.RegionId,
                        'LocalName': region.LocalName
                    })
            
            return regions
        except Exception as e:
            print(f"获取区域列表失败: {e}")
            return []

# 创建全局阿里云客户端实例
aliyun_client = AliyunClient()