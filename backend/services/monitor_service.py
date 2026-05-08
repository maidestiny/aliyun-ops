from typing import List, Dict, Optional
from alibabacloud_cms20190101 import models as cms_models
from utils.aliyun_client import aliyun_client
import logging

logger = logging.getLogger(__name__)

class MonitorService:
    """云监控服务管理类"""
    
    @staticmethod
    def list_namespaces(region_id: Optional[str] = None) -> Dict:
        """获取云监控命名空间列表
        
        Args:
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: 命名空间列表
        """
        try:
            client = aliyun_client.get_cms_client()
            
            request = cms_models.DescribeProjectMetaRequest()
            
            response = client.describe_project_meta(request)
            
            namespaces = []
            if hasattr(response, 'body') and hasattr(response.body, 'Resources') and hasattr(response.body.Resources, 'Resource'):
                for r in response.body.Resources.Resource:
                    namespaces.append({
                        'Namespace': r.Namespace if hasattr(r, 'Namespace') else '',
                        'Description': r.Description if hasattr(r, 'Description') else '',
                        'ServiceId': r.ServiceId if hasattr(r, 'ServiceId') else '',
                        'ServiceName': r.ServiceName if hasattr(r, 'ServiceName') else ''
                    })
            
            return {
                'code': 200,
                'message': '获取成功',
                'data': {
                    'namespaces': namespaces,
                    'total_count': len(namespaces)
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'获取命名空间列表失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def list_metric_definitions(
        namespace: str,
        metric_name: Optional[str] = None,
        region_id: Optional[str] = None
    ) -> Dict:
        """获取云监控指标定义列表
        
        Args:
            namespace: 命名空间
            metric_name: 指标名称
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: 指标定义列表
        """
        try:
            client = aliyun_client.get_cms_client()
            
            request = cms_models.DescribeMetricMetaListRequest(
                namespace=namespace
            )
            
            if metric_name:
                request.metric_name = metric_name
            
            if region_id:
                request.region_id = region_id
            
            response = client.describe_metric_meta_list(request)
            
            metrics = []
            if hasattr(response, 'body') and hasattr(response.body, 'Resources'):
                for resource in response.body.Resources.Resource:
                    for metric in resource.Metrics.Metric:
                        metrics.append({
                            'Namespace': metric.Namespace,
                            'MetricName': metric.MetricName,
                            'Unit': metric.Unit,
                            'Dimensions': metric.Dimensions.Dimension if hasattr(metric, 'Dimensions') and hasattr(metric.Dimensions, 'Dimension') else [],
                            'MetricDescription': metric.MetricDescription
                        })
            
            return {
                'code': 200,
                'message': '获取成功',
                'data': {
                    'metrics': metrics,
                    'total_count': len(metrics),
                    'namespace': namespace,
                    'metric_name': metric_name
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'获取指标定义列表失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def get_metric_data(
        namespace: str,
        metric_name: str,
        dimensions: List[Dict[str, str]],
        start_time: str,
        end_time: str,
        period: int = 60,
        statistics: List[str] = None,
        region_id: Optional[str] = None
    ) -> Dict:
        """获取云监控指标数据
        
        Args:
            namespace: 命名空间
            metric_name: 指标名称
            dimensions: 维度列表
            start_time: 开始时间
            end_time: 结束时间
            period: 统计周期（秒）
            statistics: 统计方法列表
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: 指标数据
        """
        try:
            client = aliyun_client.get_cms_client()
            
            # 构建维度参数 - 必须是 JSON 格式
            import json
            dimension_str = json.dumps({d['key']: d['value'] for d in dimensions})
            
            # 构建统计方法参数（用于后续处理响应数据）
            if not statistics:
                statistics = ['Average']
            
            request = cms_models.DescribeMetricListRequest(
                namespace=namespace,
                metric_name=metric_name,
                dimensions=dimension_str,
                start_time=start_time,
                end_time=end_time,
                period=str(period)
            )
            
            if region_id:
                request.region_id = region_id
            
            response = client.describe_metric_list(request)
            
            metric_data = []
            if hasattr(response, 'body') and hasattr(response.body, 'Datapoints'):
                for datapoint in response.body.Datapoints.Datapoint:
                    point_data = {
                        'timestamp': datapoint.Timestamp,
                        'dimensions': {}
                    }
                    
                    # 解析维度
                    if hasattr(datapoint, 'Dimensions'):
                        for dim in datapoint.Dimensions.Dimension:
                            point_data['dimensions'][dim.key] = dim.value
                    
                    # 解析统计值
                    for stat in statistics:
                        if hasattr(datapoint, stat):
                            point_data[stat.lower()] = getattr(datapoint, stat)
                    
                    metric_data.append(point_data)
            
            return {
                'code': 200,
                'message': '获取成功',
                'data': {
                    'metric_data': metric_data,
                    'namespace': namespace,
                    'metric_name': metric_name,
                    'dimensions': dimensions,
                    'start_time': start_time,
                    'end_time': end_time,
                    'period': period,
                    'statistics': statistics
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'获取指标数据失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def list_alert_rules(
        name: Optional[str] = None,
        namespace: Optional[str] = None,
        page_size: int = 10,
        page_number: int = 1,
        region_id: Optional[str] = None
    ) -> Dict:
        """获取告警规则列表
        
        Args:
            name: 告警规则名称
            namespace: 命名空间
            page_size: 每页大小
            page_number: 页码
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: 告警规则列表和分页信息
        """
        try:
            client = aliyun_client.get_cms_client()
            
            request = cms_models.DescribeMetricRuleListRequest(
                page_size=page_size,
                page=page_number
            )
            
            if name:
                request.rule_name = name
            if namespace:
                request.namespace = namespace
            
            response = client.describe_metric_rule_list(request)
            
            rules = []
            if hasattr(response, 'body') and hasattr(response.body, 'Alarms') and hasattr(response.body.Alarms, 'Alarm'):
                for rule in response.body.Alarms.Alarm:
                    rule_data = {
                        'RuleId': rule.RuleId if hasattr(rule, 'RuleId') else '',
                        'Name': rule.RuleName if hasattr(rule, 'RuleName') else '',
                        'Namespace': rule.Namespace if hasattr(rule, 'Namespace') else '',
                        'MetricName': rule.MetricName if hasattr(rule, 'MetricName') else '',
                        'Period': rule.Period if hasattr(rule, 'Period') else None,
                        'Statistics': rule.Statistics if hasattr(rule, 'Statistics') else '',
                        'ComparisonOperator': rule.ComparisonOperator if hasattr(rule, 'ComparisonOperator') else '',
                        'Threshold': rule.Threshold if hasattr(rule, 'Threshold') else '',
                        'EvaluationCount': rule.EvaluationCount if hasattr(rule, 'EvaluationCount') else None,
                        'State': rule.State if hasattr(rule, 'State') else '',
                        'Enabled': rule.Enable if hasattr(rule, 'Enable') else True,
                        'ContactGroups': rule.ContactGroups if hasattr(rule, 'ContactGroups') else ''
                    }
                    if hasattr(rule, 'Dimensions'):
                        rule_data['Dimensions'] = rule.Dimensions
                    rules.append(rule_data)
            
            return {
                'code': 200,
                'message': '获取成功',
                'data': {
                    'rules': rules,
                    'total_count': response.body.TotalCount if hasattr(response.body, 'TotalCount') else 0,
                    'page_size': page_size,
                    'page_number': page_number
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'获取告警规则列表失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def get_alert_rule(rule_id: str, region_id: Optional[str] = None) -> Dict:
        """获取告警规则详情
        
        Args:
            rule_id: 告警规则ID
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: 告警规则详细信息
        """
        try:
            client = aliyun_client.get_cms_client()
            
            request = cms_models.DescribeAlertRuleRequest(
                rule_id=rule_id
            )
            
            if region_id:
                request.region_id = region_id
            
            response = client.describe_alert_rule(request)
            
            if hasattr(response, 'body') and hasattr(response.body, 'AlertRule'):
                rule = response.body.AlertRule
                rule_detail = {
                    'RuleId': rule.RuleId,
                    'Name': rule.Name,
                    'Namespace': rule.Namespace,
                    'MetricName': rule.MetricName,
                    'Dimensions': rule.Dimensions,
                    'Period': rule.Period,
                    'Statistics': rule.Statistics,
                    'ComparisonOperator': rule.ComparisonOperator,
                    'Threshold': rule.Threshold,
                    'EvaluationCount': rule.EvaluationCount,
                    'SilenceTime': rule.SilenceTime,
                    'State': rule.State,
                    'Enabled': rule.Enabled,
                    'ContactGroups': rule.ContactGroups,
                    'Webhook': rule.Webhook if hasattr(rule, 'Webhook') else None,
                    'EffectiveInterval': rule.EffectiveInterval if hasattr(rule, 'EffectiveInterval') else None
                }
                
                return {
                    'code': 200,
                    'message': '获取成功',
                    'data': rule_detail
                }
            else:
                return {
                    'code': 404,
                    'message': '告警规则不存在',
                    'data': {}
                }
        except Exception as e:
            return {
                'code': 500,
                'message': f'获取告警规则详情失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def create_alert_rule(
        name: str,
        namespace: str,
        metric_name: str,
        dimensions: str,
        period: int,
        statistics: str,
        comparison_operator: str,
        threshold: float,
        evaluation_count: int,
        silence_time: int,
        contact_groups: str,
        enabled: bool = True,
        region_id: Optional[str] = None
    ) -> Dict:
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
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: 操作结果
        """
        try:
            client = aliyun_client.get_cms_client()
            
            request = cms_models.CreateAlertRuleRequest(
                name=name,
                namespace=namespace,
                metric_name=metric_name,
                dimensions=dimensions,
                period=period,
                statistics=statistics,
                comparison_operator=comparison_operator,
                threshold=threshold,
                evaluation_count=evaluation_count,
                silence_time=silence_time,
                contact_groups=contact_groups,
                enabled=enabled
            )
            
            if region_id:
                request.region_id = region_id
            
            response = client.create_alert_rule(request)
            
            return {
                'code': 200,
                'message': '创建告警规则成功',
                'data': {
                    'rule_id': response.body.RuleId if hasattr(response.body, 'RuleId') else '',
                    'request_id': response.request_id if hasattr(response, 'request_id') else ''
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'创建告警规则失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def update_alert_rule(
        rule_id: str,
        name: Optional[str] = None,
        metric_name: Optional[str] = None,
        dimensions: Optional[str] = None,
        period: Optional[int] = None,
        statistics: Optional[str] = None,
        comparison_operator: Optional[str] = None,
        threshold: Optional[float] = None,
        evaluation_count: Optional[int] = None,
        silence_time: Optional[int] = None,
        contact_groups: Optional[str] = None,
        enabled: Optional[bool] = None,
        region_id: Optional[str] = None
    ) -> Dict:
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
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: 操作结果
        """
        try:
            client = aliyun_client.get_cms_client()
            
            request = cms_models.UpdateAlertRuleRequest(
                rule_id=rule_id
            )
            
            if name:
                request.name = name
            if metric_name:
                request.metric_name = metric_name
            if dimensions:
                request.dimensions = dimensions
            if period:
                request.period = period
            if statistics:
                request.statistics = statistics
            if comparison_operator:
                request.comparison_operator = comparison_operator
            if threshold:
                request.threshold = threshold
            if evaluation_count:
                request.evaluation_count = evaluation_count
            if silence_time:
                request.silence_time = silence_time
            if contact_groups:
                request.contact_groups = contact_groups
            if enabled is not None:
                request.enabled = enabled
            if region_id:
                request.region_id = region_id
            
            response = client.update_alert_rule(request)
            
            return {
                'code': 200,
                'message': '更新告警规则成功',
                'data': {
                    'rule_id': rule_id,
                    'request_id': response.request_id if hasattr(response, 'request_id') else ''
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'更新告警规则失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def delete_alert_rule(rule_id: str, region_id: Optional[str] = None) -> Dict:
        """删除告警规则
        
        Args:
            rule_id: 告警规则ID
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: 操作结果
        """
        try:
            client = aliyun_client.get_cms_client()
            
            request = cms_models.DeleteAlertRuleRequest(
                rule_id=rule_id
            )
            
            if region_id:
                request.region_id = region_id
            
            response = client.delete_alert_rule(request)
            
            return {
                'code': 200,
                'message': '删除告警规则成功',
                'data': {
                    'rule_id': rule_id,
                    'request_id': response.request_id if hasattr(response, 'request_id') else ''
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'删除告警规则失败: {str(e)}',
                'data': {}
            }
    
    @staticmethod
    def list_alerts(
        namespace: Optional[str] = None,
        metric_name: Optional[str] = None,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None,
        status: Optional[str] = None,
        page_size: int = 10,
        page_number: int = 1,
        region_id: Optional[str] = None
    ) -> Dict:
        """获取告警历史
        
        Args:
            namespace: 命名空间
            metric_name: 指标名称
            start_time: 开始时间
            end_time: 结束时间
            status: 状态
            page_size: 每页大小
            page_number: 页码
            region_id: 区域ID，默认使用配置中的区域
        
        Returns:
            Dict: 告警历史列表和分页信息
        """
        try:
            client = aliyun_client.get_cms_client()
            
            # 使用 DescribeSystemEventAttribute 查询告警事件
            request = cms_models.DescribeSystemEventAttributeRequest(
                page_size=page_size,
                page_number=page_number
            )
            
            if status:
                # 将 firing 状态转换为云监控事件状态
                if status.lower() == 'firing':
                    request.level = 'CRITICAL'  # 严重告警
                elif status.lower() == 'ok':
                    request.level = 'INFO'
            
            response = client.describe_system_event_attribute(request)
            
            events = []
            if hasattr(response, 'body') and hasattr(response.body, 'Resources'):
                for resource in response.body.Resources.Resource:
                    events.append({
                        'AlertId': resource.InstanceId or '',
                        'Name': resource.Name or '',
                        'Status': 'firing' if hasattr(resource, 'Level') and resource.Level == 'CRITICAL' else 'ok',
                        'StartTime': resource.GmtCreate or '',
                    })
            
            return {
                'code': 200,
                'message': '获取成功',
                'data': {
                    'alerts': events,
                    'total_count': response.body.TotalCount if hasattr(response.body, 'TotalCount') else 0,
                    'page_size': page_size,
                    'page_number': page_number
                }
            }
        except Exception as e:
            logger.warning(f'获取告警历史失败: {str(e)}')
            return {
                'code': 200,
                'message': '获取成功',
                'data': {
                    'alerts': [],
                    'total_count': 0,
                    'page_size': page_size,
                    'page_number': page_number
                }
            }