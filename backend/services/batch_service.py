from typing import List, Dict, Optional, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
from services.ecs_service import ECSService
from services.rds_service import RDSService
from services.oss_service import OSSService

class BatchService:
    """批量操作服务管理类"""
    
    @staticmethod
    def batch_ecs_operation(
        operation: str,
        instance_ids: List[str],
        region_id: Optional[str] = None,
        force: bool = False
    ) -> Dict:
        """批量执行ECS操作
        
        Args:
            operation: 操作类型（start、stop、restart）
            instance_ids: ECS实例ID列表
            region_id: 区域ID
            force: 是否强制操作
        
        Returns:
            Dict: 操作结果
        """
        try:
            if not instance_ids or len(instance_ids) == 0:
                return {
                    'code': 400,
                    'message': 'ECS实例ID列表不能为空',
                    'data': {}
                }
            
            if len(instance_ids) > 100:
                return {
                    'code': 400,
                    'message': 'ECS实例ID列表长度不能超过100',
                    'data': {}
                }
            
            # 根据操作类型执行对应的批量操作
            if operation == 'start':
                result = ECSService.batch_start_instances(instance_ids, region_id)
            elif operation == 'stop':
                result = ECSService.batch_stop_instances(instance_ids, force, region_id)
            elif operation == 'restart':
                result = ECSService.batch_restart_instances(instance_ids, force, region_id)
            else:
                return {
                    'code': 400,
                    'message': f'不支持的ECS操作类型: {operation}',
                    'data': {}
                }
            
            return result
        except Exception as e:
            return {
                'code': 500,
                'message': f'批量执行ECS操作失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def batch_oss_operation(
        operation: str,
        bucket_name: str,
        object_keys: List[str],
        region_id: Optional[str] = None
    ) -> Dict:
        """批量执行OSS操作
        
        Args:
            operation: 操作类型（delete）
            bucket_name: 存储桶名称
            object_keys: 对象键列表
            region_id: 区域ID
        
        Returns:
            Dict: 操作结果
        """
        try:
            if not object_keys or len(object_keys) == 0:
                return {
                    'code': 400,
                    'message': '对象键列表不能为空',
                    'data': {}
                }
            
            if len(object_keys) > 1000:
                return {
                    'code': 400,
                    'message': '对象键列表长度不能超过1000',
                    'data': {}
                }
            
            # 根据操作类型执行对应的批量操作
            if operation == 'delete':
                result = OSSService.batch_delete_objects(bucket_name, object_keys, region_id)
            else:
                return {
                    'code': 400,
                    'message': f'不支持的OSS操作类型: {operation}',
                    'data': {}
                }
            
            return result
        except Exception as e:
            return {
                'code': 500,
                'message': f'批量执行OSS操作失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def parallel_execute_tasks(
        tasks: List[Dict[str, Any]],
        max_workers: int = 10
    ) -> Dict:
        """并行执行多个任务
        
        Args:
            tasks: 任务列表，每个任务包含service、method、params等字段
            max_workers: 最大工作线程数
        
        Returns:
            Dict: 执行结果
        """
        try:
            if not tasks or len(tasks) == 0:
                return {
                    'code': 400,
                    'message': '任务列表不能为空',
                    'data': {}
                }
            
            results = []
            errors = []
            
            # 使用线程池并行执行任务
            with ThreadPoolExecutor(max_workers=min(max_workers, len(tasks))) as executor:
                future_to_task = {}
                
                # 提交所有任务
                for i, task in enumerate(tasks):
                    service_name = task.get('service')
                    method_name = task.get('method')
                    params = task.get('params', {})
                    
                    # 验证任务参数
                    if not service_name or not method_name:
                        errors.append({
                            'task_index': i,
                            'error': '任务缺少service或method字段'
                        })
                        continue
                    
                    # 获取服务实例
                    service = BatchService._get_service_instance(service_name)
                    if not service:
                        errors.append({
                            'task_index': i,
                            'error': f'不支持的服务: {service_name}'
                        })
                        continue
                    
                    # 获取方法
                    method = getattr(service, method_name, None)
                    if not method:
                        errors.append({
                            'task_index': i,
                            'error': f'服务 {service_name} 没有方法 {method_name}'
                        })
                        continue
                    
                    # 提交任务
                    future = executor.submit(method, **params)
                    future_to_task[future] = {
                        'task_index': i,
                        'service': service_name,
                        'method': method_name
                    }
                
                # 收集执行结果
                for future in as_completed(future_to_task):
                    task_info = future_to_task[future]
                    try:
                        result = future.result()
                        results.append({
                            'task_index': task_info['task_index'],
                            'service': task_info['service'],
                            'method': task_info['method'],
                            'result': result
                        })
                    except Exception as e:
                        errors.append({
                            'task_index': task_info['task_index'],
                            'service': task_info['service'],
                            'method': task_info['method'],
                            'error': str(e)
                        })
            
            return {
                'code': 200,
                'message': '并行执行任务完成',
                'data': {
                    'total_tasks': len(tasks),
                    'success_count': len(results),
                    'error_count': len(errors),
                    'results': results,
                    'errors': errors
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'并行执行任务失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def _get_service_instance(service_name: str) -> Optional[Any]:
        """获取服务实例
        
        Args:
            service_name: 服务名称
        
        Returns:
            Optional[Any]: 服务实例
        """
        service_map = {
            'ecs': ECSService,
            'rds': RDSService,
            'oss': OSSService
        }
        return service_map.get(service_name.lower())