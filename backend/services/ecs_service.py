from typing import List, Dict, Optional
from alibabacloud_ecs20140526 import models as ecs_models
from utils.aliyun_client import aliyun_client
import logging

logger = logging.getLogger(__name__)

class ECSService:
    """ECS服务管理类"""
    
    @staticmethod
    def list_instances(page_size: int = 10, page_number: int = 1, region_id: Optional[str] = None) -> Dict:
        """获取ECS实例列表
        
        Args:
            page_size: 每页大小
            page_number: 页码
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: ECS实例列表和分页信息
        """
        try:
            client = aliyun_client.get_ecs_client()
            
            actual_region_id = region_id or aliyun_client.region_id
            logger.info(f"正在查询ECS实例，区域: {actual_region_id}")
            
            request = ecs_models.DescribeInstancesRequest(
                page_size=page_size,
                page_number=page_number,
                region_id=actual_region_id
            )
            
            response = client.describe_instances(request)
            
            logger.info(f"API响应状态码: {response.status_code if hasattr(response, 'status_code') else 'N/A'}")
            logger.info(f"API响应body: {response.body if hasattr(response, 'body') else 'No body'}")
            
            instances = []
            total_count = 0
            if hasattr(response, 'body') and response.body is not None:
                if hasattr(response.body, 'instances') and response.body.instances is not None:
                    total_count = response.body.total_count if hasattr(response.body, 'total_count') else 0
                    logger.info(f"查询到 {total_count} 个ECS实例")
                    if hasattr(response.body.instances, 'instance') and response.body.instances.instance:
                        for inst in response.body.instances.instance:
                            instances.append({
                                'InstanceId': inst.instance_id,
                                'InstanceName': inst.instance_name,
                                'Status': inst.status,
                                'ZoneId': inst.zone_id,
                                'InstanceType': inst.instance_type,
                                'CPU': inst.cpu,
                                'Memory': inst.memory,
                                'PublicIpAddress': inst.public_ip_address.ip_address if hasattr(inst, 'public_ip_address') and hasattr(inst.public_ip_address, 'ip_address') else [],
                                'InnerIpAddress': inst.inner_ip_address.ip_address if hasattr(inst, 'inner_ip_address') and hasattr(inst.inner_ip_address, 'ip_address') else [],
                                'PrivateIpAddress': inst.vpc_attributes.private_ip_address.ip_address if hasattr(inst, 'vpc_attributes') and hasattr(inst.vpc_attributes, 'private_ip_address') and hasattr(inst.vpc_attributes.private_ip_address, 'ip_address') else [],
                                'CreationTime': inst.creation_time,
                                'ExpiredTime': inst.expired_time if hasattr(inst, 'expired_time') else None,
                                'ImageId': inst.image_id,
                                'InternetMaxBandwidthOut': inst.internet_max_bandwidth_out if hasattr(inst, 'internet_max_bandwidth_out') else 0,
                                'VpcId': inst.vpc_attributes.vpc_id if hasattr(inst, 'vpc_attributes') and hasattr(inst.vpc_attributes, 'vpc_id') else None,
                                'VSwitchId': inst.vpc_attributes.v_switch_id if hasattr(inst, 'vpc_attributes') and hasattr(inst.vpc_attributes, 'v_switch_id') else None
                            })
                    else:
                        logger.info("instances.instance为空")
                else:
                    logger.info("响应中没有instances数据")
            else:
                logger.info("响应body为空")
            
            return {
                'code': 200,
                'message': '获取成功',
                'data': {
                    'instances': instances,
                    'total_count': total_count,
                    'page_size': page_size,
                    'page_number': page_number
                }
            }
        except Exception as e:
            logger.error(f"获取ECS实例列表失败: {str(e)}")
            return {
                'code': 500,
                'message': f'获取ECS实例列表失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def get_instance_detail(instance_id: str, region_id: Optional[str] = None) -> Dict:
        """获取ECS实例详情
        
        Args:
            instance_id: ECS实例ID
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: ECS实例详细信息
        """
        try:
            client = aliyun_client.get_ecs_client()
            
            request = ecs_models.DescribeInstancesRequest(
                instance_ids=[instance_id]
            )
            
            if region_id:
                request.region_id = region_id
            
            response = client.describe_instances(request)
            
            if hasattr(response, 'body') and hasattr(response.body, 'Instances') and len(response.body.Instances.Instance) > 0:
                instance = response.body.Instances.Instance[0]
                
                instance_detail = {
                    'InstanceId': instance.InstanceId,
                    'InstanceName': instance.InstanceName,
                    'Status': instance.Status,
                    'ZoneId': instance.ZoneId,
                    'InstanceType': instance.InstanceType,
                    'CPU': instance.CPU,
                    'Memory': instance.Memory,
                    'ImageId': instance.ImageId,
                    'ImageName': instance.ImageName if hasattr(instance, 'ImageName') else None,
                    'OsName': instance.OsName if hasattr(instance, 'OsName') else None,
                    'OsType': instance.OsType if hasattr(instance, 'OsType') else None,
                    'CreationTime': instance.CreationTime,
                    'ExpiredTime': instance.ExpiredTime if hasattr(instance, 'ExpiredTime') else None,
                    'Description': instance.Description if hasattr(instance, 'Description') else None,
                    'HostName': instance.HostName if hasattr(instance, 'HostName') else None,
                    'SerialNumber': instance.SerialNumber if hasattr(instance, 'SerialNumber') else None,
                    'InternetChargeType': instance.InternetChargeType if hasattr(instance, 'InternetChargeType') else None,
                    'InternetMaxBandwidthIn': instance.InternetMaxBandwidthIn if hasattr(instance, 'InternetMaxBandwidthIn') else 0,
                    'InternetMaxBandwidthOut': instance.InternetMaxBandwidthOut if hasattr(instance, 'InternetMaxBandwidthOut') else 0,
                    'PublicIpAddress': instance.PublicIpAddress.IpAddress if hasattr(instance, 'PublicIpAddress') and hasattr(instance.PublicIpAddress, 'IpAddress') else [],
                    'InnerIpAddress': instance.InnerIpAddress.IpAddress if hasattr(instance, 'InnerIpAddress') and hasattr(instance.InnerIpAddress, 'IpAddress') else [],
                    'PrivateIpAddress': instance.VpcAttributes.PrivateIpAddress.IpAddress if hasattr(instance, 'VpcAttributes') and hasattr(instance.VpcAttributes, 'PrivateIpAddress') and hasattr(instance.VpcAttributes.PrivateIpAddress, 'IpAddress') else [],
                    'VpcId': instance.VpcAttributes.VpcId if hasattr(instance, 'VpcAttributes') and hasattr(instance.VpcAttributes, 'VpcId') else None,
                    'VSwitchId': instance.VpcAttributes.VSwitchId if hasattr(instance, 'VpcAttributes') and hasattr(instance.VpcAttributes, 'VSwitchId') else None,
                    'SecurityGroupIds': instance.SecurityGroupIds.SecurityGroupId if hasattr(instance, 'SecurityGroupIds') and hasattr(instance.SecurityGroupIds, 'SecurityGroupId') else [],
                    'Tags': [{'TagKey': tag.TagKey, 'TagValue': tag.TagValue} for tag in instance.Tags.Tag] if hasattr(instance, 'Tags') and hasattr(instance.Tags, 'Tag') else [],
                    'DeploymentSetId': instance.DeploymentSetId if hasattr(instance, 'DeploymentSetId') else None,
                    'AutoReleaseTime': instance.AutoReleaseTime if hasattr(instance, 'AutoReleaseTime') else None,
                    'ChargeType': instance.ChargeType if hasattr(instance, 'ChargeType') else None,
                    'StopChargingMode': instance.StopChargingMode if hasattr(instance, 'StopChargingMode') else None
                }
                
                return {
                    'code': 200,
                    'message': '获取成功',
                    'data': instance_detail
                }
            else:
                return {
                    'code': 404,
                    'message': 'ECS实例不存在',
                    'data': {}
                }
        except Exception as e:
            err_msg = str(e)
            if 'InvalidInstanceId' in err_msg:
                return {'code': 404, 'message': 'ECS实例不存在', 'data': {}}
            return {'code': 500, 'message': f'获取ECS实例详情失败: {err_msg}', 'data': {}}
    
    @staticmethod
    def start_instance(instance_id: str, region_id: Optional[str] = None) -> Dict:
        """启动ECS实例
        
        Args:
            instance_id: ECS实例ID
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: 操作结果
        """
        try:
            client = aliyun_client.get_ecs_client()
            
            request = ecs_models.StartInstanceRequest(
                instance_id=instance_id
            )
            
            if region_id:
                request.region_id = region_id
            
            response = client.start_instance(request)
            
            return {
                'code': 200,
                'message': '启动ECS实例成功',
                'data': {
                    'instance_id': instance_id,
                    'request_id': response.request_id if hasattr(response, 'request_id') else ''
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'启动ECS实例失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def stop_instance(instance_id: str, force_stop: bool = False, region_id: Optional[str] = None) -> Dict:
        """停止ECS实例
        
        Args:
            instance_id: ECS实例ID
            force_stop: 是否强制停止
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: 操作结果
        """
        try:
            client = aliyun_client.get_ecs_client()
            
            request = ecs_models.StopInstanceRequest(
                instance_id=instance_id,
                force_stop=force_stop
            )
            
            if region_id:
                request.region_id = region_id
            
            response = client.stop_instance(request)
            
            return {
                'code': 200,
                'message': '停止ECS实例成功',
                'data': {
                    'instance_id': instance_id,
                    'request_id': response.request_id if hasattr(response, 'request_id') else ''
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'停止ECS实例失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def restart_instance(instance_id: str, force_restart: bool = False, region_id: Optional[str] = None) -> Dict:
        """重启ECS实例
        
        Args:
            instance_id: ECS实例ID
            force_restart: 是否强制重启
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: 操作结果
        """
        try:
            client = aliyun_client.get_ecs_client()
            
            request = ecs_models.RebootInstanceRequest(
                instance_id=instance_id,
                force_reboot=force_restart
            )
            
            if region_id:
                request.region_id = region_id
            
            response = client.reboot_instance(request)
            
            return {
                'code': 200,
                'message': '重启ECS实例成功',
                'data': {
                    'instance_id': instance_id,
                    'request_id': response.request_id if hasattr(response, 'request_id') else ''
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'重启ECS实例失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def batch_start_instances(instance_ids: List[str], region_id: Optional[str] = None) -> Dict:
        """批量启动ECS实例
        
        Args:
            instance_ids: ECS实例ID列表
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: 操作结果
        """
        try:
            client = aliyun_client.get_ecs_client()
            
            request = ecs_models.StartInstancesRequest(
                instance_ids=instance_ids
            )
            
            if region_id:
                request.region_id = region_id
            
            response = client.start_instances(request)
            
            return {
                'code': 200,
                'message': '批量启动ECS实例成功',
                'data': {
                    'instance_ids': instance_ids,
                    'request_id': response.request_id if hasattr(response, 'request_id') else ''
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'批量启动ECS实例失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def batch_stop_instances(instance_ids: List[str], force_stop: bool = False, region_id: Optional[str] = None) -> Dict:
        """批量停止ECS实例
        
        Args:
            instance_ids: ECS实例ID列表
            force_stop: 是否强制停止
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: 操作结果
        """
        try:
            client = aliyun_client.get_ecs_client()
            
            request = ecs_models.StopInstancesRequest(
                instance_ids=instance_ids,
                force_stop=force_stop
            )
            
            if region_id:
                request.region_id = region_id
            
            response = client.stop_instances(request)
            
            return {
                'code': 200,
                'message': '批量停止ECS实例成功',
                'data': {
                    'instance_ids': instance_ids,
                    'request_id': response.request_id if hasattr(response, 'request_id') else ''
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'批量停止ECS实例失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def batch_restart_instances(instance_ids: List[str], force_restart: bool = False, region_id: Optional[str] = None) -> Dict:
        """批量重启ECS实例
        
        Args:
            instance_ids: ECS实例ID列表
            force_restart: 是否强制重启
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: 操作结果
        """
        try:
            client = aliyun_client.get_ecs_client()
            
            request = ecs_models.RebootInstancesRequest(
                instance_ids=instance_ids,
                force_reboot=force_restart
            )
            
            if region_id:
                request.region_id = region_id
            
            response = client.reboot_instances(request)
            
            return {
                'code': 200,
                'message': '批量重启ECS实例成功',
                'data': {
                    'instance_ids': instance_ids,
                    'request_id': response.request_id if hasattr(response, 'request_id') else ''
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'批量重启ECS实例失败: {str(e)}',
                'data': {}
            }