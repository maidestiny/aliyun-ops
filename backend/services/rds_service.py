from typing import List, Dict, Optional
from alibabacloud_rds20140815 import models as rds_models
from utils.aliyun_client import aliyun_client
import logging

logger = logging.getLogger(__name__)

class RDSService:
    """RDS 服务管理类"""
    
    @staticmethod
    def get_instance_detail(db_instance_id: str, region_id: Optional[str] = None) -> Dict:
        """获取 RDS 实例详情
        
        Args:
            db_instance_id: RDS 实例 ID
            region_id: 区域 ID，默认使用配置中的区域
        
        Returns:
            Dict: RDS 实例详细信息
        """
        try:
            logger.info(f"正在获取 RDS 实例详情: {db_instance_id}")
            
            # 默认使用配置中的 RegionId
            actual_region_id = region_id or aliyun_client.region_id
            logger.info(f"使用区域: {actual_region_id}")
            
            # 传递region_id参数给get_rds_client方法
            client = aliyun_client.get_rds_client(actual_region_id)
            
            request = rds_models.DescribeDBInstanceAttributeRequest(
                dbinstance_id=db_instance_id
            )
            
            # 注意：SDK 使用下划线的方法名
            logger.info("准备调用 describe_dbinstance_attribute API")
            response = client.describe_dbinstance_attribute(request)
            logger.info(f"API 调用成功，响应对象类型: {type(response)}")
            logger.info(f"获取实例详情 API 响应状态码：{response.status_code if hasattr(response, 'status_code') else 'N/A'}")
            
            instance_detail = {
                'DBInstanceDiskUsed': 0,
                'DBInstanceStorage': 0,
                'StorageUsage': 0,
                'ConnectionString': None,
                'GuardDBInstanceId': None,
                'DBInstanceType': None,
                'DBInstanceStorageType': None,
                'CPU': None,
                'Memory': None
            }
            
            if hasattr(response, 'body') and response.body:
                body = response.body
                logger.info(f"响应 body 类型：{type(body)}")
                
                # 打印响应 body 的所有属性
                logger.info(f"响应 body 属性: {dir(body)}")
                
                # 尝试不同的方式访问存储使用数据
                try:
                    # 方式 1: 直接从 body 访问
                    if hasattr(body, 'DBInstanceDiskUsed'):
                        instance_detail['DBInstanceDiskUsed'] = body.DBInstanceDiskUsed
                        logger.info(f"直接从 body 获取 DBInstanceDiskUsed: {instance_detail['DBInstanceDiskUsed']}")
                    
                    if hasattr(body, 'DBInstanceStorage'):
                        instance_detail['DBInstanceStorage'] = body.DBInstanceStorage
                        logger.info(f"直接从 body 获取 DBInstanceStorage: {instance_detail['DBInstanceStorage']}")
                    
                    if hasattr(body, 'StorageUsage'):
                        instance_detail['StorageUsage'] = body.StorageUsage
                        logger.info(f"直接从 body 获取 StorageUsage: {instance_detail['StorageUsage']}")
                    
                    # 方式 2: 从 Items.DBInstanceAttribute 访问
                    if hasattr(body, 'Items') and body.Items:
                        items = body.Items
                        logger.info(f"找到 Items，属性: {dir(items)}")
                        
                        if hasattr(items, 'DBInstanceAttribute') and items.DBInstanceAttribute:
                            instance_attr_list = items.DBInstanceAttribute
                            logger.info(f"找到 DBInstanceAttribute，类型: {type(instance_attr_list)}")
                            
                            if hasattr(instance_attr_list, '__len__'):
                                logger.info(f"DBInstanceAttribute 列表长度: {len(instance_attr_list)}")
                            
                            if instance_attr_list and hasattr(instance_attr_list, '__getitem__'):
                                if hasattr(instance_attr_list, '__len__') and len(instance_attr_list) > 0:
                                    instance_attr = instance_attr_list[0]
                                    logger.info(f"获取第一个实例属性对象，属性: {dir(instance_attr)}")
                                    
                                    # 尝试获取存储相关属性
                                    if hasattr(instance_attr, 'DBInstanceDiskUsed'):
                                        instance_detail['DBInstanceDiskUsed'] = instance_attr.DBInstanceDiskUsed
                                        logger.info(f"从 DBInstanceAttribute 获取 DBInstanceDiskUsed: {instance_detail['DBInstanceDiskUsed']}")
                                    
                                    if hasattr(instance_attr, 'DBInstanceStorage'):
                                        instance_detail['DBInstanceStorage'] = instance_attr.DBInstanceStorage
                                        logger.info(f"从 DBInstanceAttribute 获取 DBInstanceStorage: {instance_detail['DBInstanceStorage']}")
                                    
                                    if hasattr(instance_attr, 'StorageUsage'):
                                        instance_detail['StorageUsage'] = instance_attr.StorageUsage
                                        logger.info(f"从 DBInstanceAttribute 获取 StorageUsage: {instance_detail['StorageUsage']}")
                    
                    # 方式 3: 从小写属性访问
                    if hasattr(body, 'items') and body.items:
                        items = body.items
                        logger.info(f"找到 items，属性: {dir(items)}")
                        
                        if hasattr(items, 'dbinstance_attribute') and items.dbinstance_attribute:
                            instance_attr_list = items.dbinstance_attribute
                            logger.info(f"找到 dbinstance_attribute，类型: {type(instance_attr_list)}")
                            
                            if hasattr(instance_attr_list, '__len__'):
                                logger.info(f"dbinstance_attribute 列表长度: {len(instance_attr_list)}")
                            
                            if instance_attr_list and hasattr(instance_attr_list, '__getitem__'):
                                if hasattr(instance_attr_list, '__len__') and len(instance_attr_list) > 0:
                                    instance_attr = instance_attr_list[0]
                                    logger.info(f"获取第一个实例属性对象，属性: {dir(instance_attr)}")
                                    
                                    # 尝试获取存储相关属性
                                    if hasattr(instance_attr, 'dbinstance_disk_used'):
                                        instance_detail['DBInstanceDiskUsed'] = instance_attr.dbinstance_disk_used
                                        logger.info(f"从 dbinstance_attribute 获取 dbinstance_disk_used: {instance_detail['DBInstanceDiskUsed']}")
                                    
                                    if hasattr(instance_attr, 'dbinstance_storage'):
                                        instance_detail['DBInstanceStorage'] = instance_attr.dbinstance_storage
                                        logger.info(f"从 dbinstance_attribute 获取 dbinstance_storage: {instance_detail['DBInstanceStorage']}")
                                    
                                    if hasattr(instance_attr, 'storage_usage'):
                                        instance_detail['StorageUsage'] = instance_attr.storage_usage
                                        logger.info(f"从 dbinstance_attribute 获取 storage_usage: {instance_detail['StorageUsage']}")
                                    
                                    # 获取数据库连接地址
                                    if hasattr(instance_attr, 'connection_string'):
                                        instance_detail['ConnectionString'] = instance_attr.connection_string
                                        logger.info(f"从 dbinstance_attribute 获取 connection_string: {instance_detail['ConnectionString']}")
                                    
                                    # 获取备库编号
                                    if hasattr(instance_attr, 'guard_dbinstance_id'):
                                        instance_detail['GuardDBInstanceId'] = instance_attr.guard_dbinstance_id
                                        logger.info(f"从 dbinstance_attribute 获取 guard_dbinstance_id: {instance_detail['GuardDBInstanceId']}")
                                    
                                    # 获取实例类型
                                    if hasattr(instance_attr, 'dbinstance_type'):
                                        instance_detail['DBInstanceType'] = instance_attr.dbinstance_type
                                        logger.info(f"从 dbinstance_attribute 获取 dbinstance_type: {instance_detail['DBInstanceType']}")
                                    
                                    # 获取存储类型
                                    if hasattr(instance_attr, 'dbinstance_storage_type'):
                                        instance_detail['DBInstanceStorageType'] = instance_attr.dbinstance_storage_type
                                        logger.info(f"从 dbinstance_attribute 获取 dbinstance_storage_type: {instance_detail['DBInstanceStorageType']}")
                                    
                                    # 获取CPU
                                    if hasattr(instance_attr, 'cpu'):
                                        instance_detail['CPU'] = instance_attr.cpu
                                        logger.info(f"从 dbinstance_attribute 获取 cpu: {instance_detail['CPU']}")
                                    
                                    # 获取内存
                                    if hasattr(instance_attr, 'memory'):
                                        instance_detail['Memory'] = instance_attr.memory
                                        logger.info(f"从 dbinstance_attribute 获取 memory: {instance_detail['Memory']}")
                except Exception as e:
                    logger.error(f"处理响应数据时出错: {str(e)}", exc_info=True)
            else:
                logger.error("响应 body 为空或不存在")
            
            logger.info(f"实例详情结果: {instance_detail}")
            return {
                'code': 200,
                'message': '获取成功',
                'data': instance_detail
            }
        except Exception as e:
            logger.error(f"获取 RDS 实例详情失败: {str(e)}", exc_info=True)
            err_msg = str(e)
            if 'InvalidDBInstanceId' in err_msg or 'NotFound' in err_msg:
                return {'code': 404, 'message': 'RDS实例不存在', 'data': {}}
            return {'code': 500, 'message': f'获取RDS实例详情失败: {err_msg}', 'data': {}}

    @staticmethod
    def list_instances(page_size: int = 10, page_number: int = 1, region_id: Optional[str] = None) -> Dict:
        """获取 RDS 实例列表
        
        Args:
            page_size: 每页大小
            page_number: 页码
            region_id: 区域 ID，默认使用配置中的区域
        
        Returns:
            Dict: RDS 实例列表和分页信息
        """
        try:
            # 默认使用配置中的 RegionId
            actual_region_id = region_id or aliyun_client.region_id
            logger.info(f"正在查询 RDS 实例，区域：{actual_region_id}")
            
            # 传递region_id参数给get_rds_client方法
            client = aliyun_client.get_rds_client(actual_region_id)
            
            request = rds_models.DescribeDBInstancesRequest(
                page_size=page_size,
                page_number=page_number,
                region_id=actual_region_id
            )
            
            response = client.describe_dbinstances(request)
            
            logger.info(f"API 响应状态码：{response.status_code if hasattr(response, 'status_code') else 'N/A'}")
            logger.info(f"API 响应 body: {response.body if hasattr(response, 'body') else 'No body'}")
            
            instances = []
            total_count = 0
            
            # 直接访问 response.body
            body = response.body
            
            if body:
                # 注意：SDK 使用小写属性名
                items = body.items if hasattr(body, 'items') else None
                
                if items:
                    total_count = body.total_record_count if hasattr(body, 'total_record_count') else 0
                    logger.info(f"查询到 {total_count} 个 RDS 实例")
                    
                    # 尝试访问 DBInstance（SDK 使用小写 dbinstance）
                    db_instances = items.dbinstance if hasattr(items, 'dbinstance') else None
                    
                    if db_instances:
                        for item in db_instances:
                            # 获取实例详细信息，包括存储使用数据
                            instance_detail = RDSService.get_instance_detail(item.dbinstance_id, actual_region_id)
                            
                            # 优先使用从 API 直接获取的 StorageUsage 值
                            storage_usage = instance_detail.get('StorageUsage', 0)
                            
                            # 如果 API 没有返回 StorageUsage，则根据磁盘使用和存储容量计算
                            if storage_usage == 0:
                                try:
                                    disk_used = float(instance_detail.get('DBInstanceDiskUsed', 0))
                                    storage = float(instance_detail.get('DBInstanceStorage', 0))
                                    if storage > 0:
                                        # DBInstanceDiskUsed 单位是 byte，DBInstanceStorage 单位是 GB
                                        storage_usage = (disk_used / (storage * 1024 * 1024 * 1024)) * 100
                                    logger.info(f"通过计算得到存储使用率: {storage_usage}")
                                except Exception as e:
                                    logger.error(f"计算存储使用率失败: {str(e)}")
                            else:
                                logger.info(f"使用 API 直接返回的存储使用率: {storage_usage}")
                            
                            # 安全获取只读实例ID列表
                            ro_ids = getattr(item, 'read_only_dbinstance_ids', None)
                            ro_id_str = None
                            if ro_ids:
                                if hasattr(ro_ids, 'read_only_dbinstance_id'):
                                    ro_id_str = ro_ids.read_only_dbinstance_id
                                elif isinstance(ro_ids, list):
                                    ro_id_str = ','.join(ro_ids)
                                else:
                                    ro_id_str = str(ro_ids)
                            
                            instances.append({
                                'DBInstanceId': item.dbinstance_id,
                                'DBInstanceDescription': getattr(item, 'dbinstance_description', None),
                                'Engine': getattr(item, 'engine', None),
                                'EngineVersion': getattr(item, 'engine_version', None),
                                'DBInstanceClass': getattr(item, 'dbinstance_class', None),
                                'DBInstanceStatus': getattr(item, 'dbinstance_status', None),
                                'RegionId': getattr(item, 'region_id', None),
                                'ZoneId': getattr(item, 'zone_id', None),
                                'DBInstanceNetType': getattr(item, 'dbinstance_net_type', None),
                                'ConnectionString': instance_detail.get('ConnectionString') or getattr(item, 'connection_string', None),
                                'Port': getattr(item, 'port', None),
                                'DBInstanceMemory': getattr(item, 'dbinstance_memory', None),
                                'DBInstanceStorage': getattr(item, 'dbinstance_storage', None),
                                'CreationTime': getattr(item, 'create_time', None),
                                'ExpireTime': getattr(item, 'expire_time', None),
                                'ChargeType': getattr(item, 'charge_type', None),
                                'PayType': getattr(item, 'pay_type', None),
                                'ReadOnlyDBInstanceId': ro_id_str,
                                'MasterInstanceId': getattr(item, 'master_instance_id', None),
                                'GuardDBInstanceId': instance_detail.get('GuardDBInstanceId'),
                                'DBInstanceType': instance_detail.get('DBInstanceType'),
                                'DBInstanceStorageType': instance_detail.get('DBInstanceStorageType'),
                                'CPU': instance_detail.get('CPU'),
                                'Memory': instance_detail.get('Memory'),
                                'StorageUsage': round(storage_usage, 2),
                                'DBInstanceDiskUsed': instance_detail.get('DBInstanceDiskUsed', 0),
                                'DBInstanceStorage': instance_detail.get('DBInstanceStorage', 0)
                            })
                        logger.info(f"成功解析 {len(instances)} 个实例")
                    else:
                        logger.error("dbinstance 为空或不存在")
                else:
                    logger.error("items 为空或不存在")
            else:
                logger.error("Response body 为空")
            
            return {
                'code': 200,
                'message': '获取成功',
                'data': {
                    'instances': instances,
                    'total_count': response.body.TotalRecordCount if hasattr(response.body, 'TotalRecordCount') else 0,
                    'page_size': page_size,
                    'page_number': page_number
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'获取RDS实例列表失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def get_instance_full_detail(db_instance_id: str, region_id: Optional[str] = None) -> Dict:
        """获取 RDS 实例完整详情（用于详情页）
        
        Args:
            db_instance_id: RDS 实例 ID
            region_id: 区域 ID，默认使用配置中的区域
        
        Returns:
            Dict: RDS 实例详细信息
        """
        try:
            # 默认使用配置中的 RegionId
            actual_region_id = region_id or aliyun_client.region_id
            
            # 传递region_id参数给get_rds_client方法
            client = aliyun_client.get_rds_client(actual_region_id)
            
            request = rds_models.DescribeDBInstanceAttributeRequest(
                dbinstance_id=db_instance_id
            )
            
            response = client.describe_dbinstance_attribute(request)
            
            if hasattr(response, 'body') and hasattr(response.body, 'Items') and len(response.body.Items.DBInstanceAttribute) > 0:
                item = response.body.Items.DBInstanceAttribute[0]
                
                instance_detail = {
                    'DBInstanceId': item.DBInstanceId,
                    'DBInstanceDescription': item.DBInstanceDescription,
                    'Engine': item.Engine,
                    'EngineVersion': item.EngineVersion,
                    'DBInstanceClass': item.DBInstanceClass,
                    'DBInstanceStatus': item.DBInstanceStatus,
                    'RegionId': item.RegionId,
                    'ZoneId': item.ZoneId,
                    'DBInstanceNetType': item.DBInstanceNetType,
                    'ConnectionString': item.ConnectionString,
                    'Port': item.Port,
                    'DBInstanceMemory': item.DBInstanceMemory,
                    'DBInstanceStorage': item.DBInstanceStorage,
                    'CreationTime': item.CreationTime,
                    'ExpireTime': item.ExpireTime if hasattr(item, 'ExpireTime') else None,
                    'ChargeType': item.ChargeType,
                    'PayType': item.PayType,
                    'ReadOnlyDBInstanceId': item.ReadOnlyDBInstanceId if hasattr(item, 'ReadOnlyDBInstanceId') else None,
                    'MasterInstanceId': item.MasterInstanceId if hasattr(item, 'MasterInstanceId') else None,
                    'MaxConnections': item.MaxConnections if hasattr(item, 'MaxConnections') else None,
                    'MaxIOPS': item.MaxIOPS if hasattr(item, 'MaxIOPS') else None,
                    'DBInstanceCPU': item.DBInstanceCPU if hasattr(item, 'DBInstanceCPU') else None,
                    'DBInstanceStorageType': item.DBInstanceStorageType if hasattr(item, 'DBInstanceStorageType') else None,
                    'StorageUsage': item.StorageUsage if hasattr(item, 'StorageUsage') else None,
                    'BackupRetentionPeriod': item.BackupRetentionPeriod if hasattr(item, 'BackupRetentionPeriod') else None,
                    'MaintainTime': item.MaintainTime if hasattr(item, 'MaintainTime') else None,
                    'VpcId': item.VpcId if hasattr(item, 'VpcId') else None,
                    'VSwitchId': item.VSwitchId if hasattr(item, 'VSwitchId') else None,
                    'PrivateIpAddress': item.PrivateIpAddress if hasattr(item, 'PrivateIpAddress') else None,
                    'PublicConnectionString': item.PublicConnectionString if hasattr(item, 'PublicConnectionString') else None,
                    'PublicPort': item.PublicPort if hasattr(item, 'PublicPort') else None
                }
                
                return {
                    'code': 200,
                    'message': '获取成功',
                    'data': instance_detail
                }
            else:
                return {
                    'code': 404,
                    'message': 'RDS实例不存在',
                    'data': {}
                }
        except Exception as e:
            err_msg = str(e)
            if 'InvalidDBInstanceId' in err_msg or 'NotFound' in err_msg:
                return {'code': 404, 'message': 'RDS实例不存在', 'data': {}}
            return {
                'code': 500,
                'message': f'获取RDS实例详情失败: {err_msg}',
                'data': {}
            }
    
    @staticmethod
    def restart_instance(db_instance_id: str, region_id: Optional[str] = None) -> Dict:
        """重启 RDS 实例
        
        Args:
            db_instance_id: RDS 实例 ID
            region_id: 区域 ID，默认使用配置中的区域
        
        Returns:
            Dict: 操作结果
        """
        try:
            # 默认使用配置中的 RegionId
            actual_region_id = region_id or aliyun_client.region_id
            
            # 传递region_id参数给get_rds_client方法
            client = aliyun_client.get_rds_client(actual_region_id)
            
            request = rds_models.RestartDBInstanceRequest(
                db_instance_id=db_instance_id,
                region_id=actual_region_id
            )
            
            response = client.restart_dbinstance(request)
            
            return {
                'code': 200,
                'message': '重启RDS实例成功',
                'data': {
                    'db_instance_id': db_instance_id,
                    'request_id': response.request_id if hasattr(response, 'request_id') else ''
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'重启RDS实例失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def modify_instance_spec(
        db_instance_id: str,
        db_instance_class: str,
        db_instance_storage: Optional[int] = None,
        region_id: Optional[str] = None
    ) -> Dict:
        """修改 RDS 实例规格
        
        Args:
            db_instance_id: RDS 实例 ID
            db_instance_class: 实例规格
            db_instance_storage: 存储容量（可选）
            region_id: 区域 ID，默认使用配置中的区域
        
        Returns:
            Dict: 操作结果
        """
        try:
            # 默认使用配置中的 RegionId
            actual_region_id = region_id or aliyun_client.region_id
            
            # 传递region_id参数给get_rds_client方法
            client = aliyun_client.get_rds_client(actual_region_id)
            
            request = rds_models.ModifyDBInstanceSpecRequest(
                db_instance_id=db_instance_id,
                db_instance_class=db_instance_class,
                region_id=actual_region_id
            )
            
            if db_instance_storage:
                request.db_instance_storage = db_instance_storage
            
            response = client.modify_dbinstance_spec(request)
            
            return {
                'code': 200,
                'message': '修改RDS实例规格成功',
                'data': {
                    'db_instance_id': db_instance_id,
                    'db_instance_class': db_instance_class,
                    'db_instance_storage': db_instance_storage,
                    'request_id': response.request_id if hasattr(response, 'request_id') else ''
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'修改RDS实例规格失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def describe_backups(
        db_instance_id: str,
        page_size: int = 10,
        page_number: int = 1,
        backup_type: Optional[str] = None,
        region_id: Optional[str] = None
    ) -> Dict:
        """查询 RDS 实例备份
        
        Args:
            db_instance_id: RDS 实例 ID
            page_size: 每页大小
            page_number: 页码
            backup_type: 备份类型（FullBackup、IncrementalBackup）
            region_id: 区域 ID，默认使用配置中的区域
        
        Returns:
            Dict: 备份列表和分页信息
        """
        try:
            # 默认使用配置中的 RegionId
            actual_region_id = region_id or aliyun_client.region_id
            
            # 传递region_id参数给get_rds_client方法
            client = aliyun_client.get_rds_client(actual_region_id)
            
            request = rds_models.DescribeBackupsRequest(
                db_instance_id=db_instance_id,
                page_size=page_size,
                page_number=page_number,
                region_id=actual_region_id
            )
            
            if backup_type:
                request.backup_type = backup_type
            
            response = client.describe_backups(request)
            
            backups = []
            if hasattr(response, 'body') and hasattr(response.body, 'Items'):
                for item in response.body.Items.Backup:
                    backups.append({
                        'BackupId': item.BackupId,
                        'BackupName': item.BackupName,
                        'BackupType': item.BackupType,
                        'BackupStatus': item.BackupStatus,
                        'BackupStartTime': item.BackupStartTime,
                        'BackupEndTime': item.BackupEndTime,
                        'BackupSize': item.BackupSize,
                        'BackupMethod': item.BackupMethod,
                        'BackupMode': item.BackupMode,
                        'BackupDescription': item.BackupDescription if hasattr(item, 'BackupDescription') else None
                    })
            
            return {
                'code': 200,
                'message': '获取成功',
                'data': {
                    'backups': backups,
                    'total_count': response.body.TotalRecordCount if hasattr(response.body, 'TotalRecordCount') else 0,
                    'page_size': page_size,
                    'page_number': page_number
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'查询RDS实例备份失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def create_backup(
        db_instance_id: str,
        backup_type: str = 'FullBackup',
        backup_desc: Optional[str] = None,
        region_id: Optional[str] = None
    ) -> Dict:
        """创建 RDS 实例备份
        
        Args:
            db_instance_id: RDS 实例 ID
            backup_type: 备份类型（FullBackup、IncrementalBackup）
            backup_desc: 备份描述
            region_id: 区域 ID，默认使用配置中的区域
        
        Returns:
            Dict: 操作结果
        """
        try:
            # 默认使用配置中的 RegionId
            actual_region_id = region_id or aliyun_client.region_id
            
            # 传递region_id参数给get_rds_client方法
            client = aliyun_client.get_rds_client(actual_region_id)
            
            request = rds_models.CreateBackupRequest(
                db_instance_id=db_instance_id,
                backup_type=backup_type,
                region_id=actual_region_id
            )
            
            if backup_desc:
                request.backup_desc = backup_desc
            
            response = client.create_backup(request)
            
            return {
                'code': 200,
                'message': '创建RDS实例备份成功',
                'data': {
                    'db_instance_id': db_instance_id,
                    'backup_id': response.body.BackupId if hasattr(response.body, 'BackupId') else '',
                    'request_id': response.request_id if hasattr(response, 'request_id') else ''
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'创建RDS实例备份失败: {str(e)}',
                'data': {}
            }