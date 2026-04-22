from typing import List, Dict, Optional, Any
import json
import os
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.date import DateTrigger
from services.batch_service import BatchService

class AutoTaskService:
    """自动化任务管理服务"""
    
    def __init__(self):
        """初始化自动化任务服务"""
        # 创建后台调度器
        self.scheduler = BackgroundScheduler()
        self.task_store = []
        self.task_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'tasks.json')
        
        # 确保数据目录存在
        os.makedirs(os.path.dirname(self.task_file), exist_ok=True)
        
        # 加载任务
        self._load_tasks()
        
        # 启动调度器
        if not self.scheduler.running:
            self.scheduler.start()
    
    def _load_tasks(self):
        """从文件加载任务"""
        try:
            if os.path.exists(self.task_file):
                with open(self.task_file, 'r', encoding='utf-8') as f:
                    self.task_store = json.load(f)
                
                # 重新调度任务
                for task in self.task_store:
                    if task.get('status') == 'active':
                        self._add_task_to_scheduler(task)
        except Exception as e:
            print(f'加载任务失败: {str(e)}')
            self.task_store = []
    
    def _save_tasks(self):
        """保存任务到文件"""
        try:
            with open(self.task_file, 'w', encoding='utf-8') as f:
                json.dump(self.task_store, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f'保存任务失败: {str(e)}')
    
    def _add_task_to_scheduler(self, task: Dict[str, Any]):
        """将任务添加到调度器"""
        try:
            task_id = task.get('id')
            trigger_type = task.get('trigger_type')
            trigger_config = task.get('trigger_config', {})
            tasks = task.get('tasks', [])
            
            # 根据触发器类型创建触发器
            if trigger_type == 'cron':
                trigger = CronTrigger(**trigger_config)
            elif trigger_type == 'interval':
                trigger = IntervalTrigger(**trigger_config)
            elif trigger_type == 'date':
                trigger = DateTrigger(**trigger_config)
            else:
                print(f'不支持的触发器类型: {trigger_type}')
                return
            
            # 添加任务到调度器
            self.scheduler.add_job(
                func=self._execute_task,
                trigger=trigger,
                id=task_id,
                args=[tasks],
                replace_existing=True
            )
            print(f'任务 {task_id} 已添加到调度器')
        except Exception as e:
            print(f'添加任务到调度器失败: {str(e)}')
    
    def _execute_task(self, tasks: List[Dict[str, Any]]):
        """执行任务"""
        try:
            print(f'开始执行自动化任务，共 {len(tasks)} 个子任务')
            result = BatchService.parallel_execute_tasks(tasks)
            print(f'自动化任务执行完成: {result}')
            
            # 记录执行历史
            # 这里可以添加任务执行历史记录逻辑
        except Exception as e:
            print(f'执行任务失败: {str(e)}')
    
    def create_task(
        self,
        name: str,
        description: str,
        trigger_type: str,
        trigger_config: Dict[str, Any],
        tasks: List[Dict[str, Any]]
    ) -> Dict:
        """创建自动化任务
        
        Args:
            name: 任务名称
            description: 任务描述
            trigger_type: 触发器类型（cron、interval、date）
            trigger_config: 触发器配置
            tasks: 子任务列表
        
        Returns:
            Dict: 操作结果
        """
        try:
            # 验证参数
            if not name:
                return {
                    'code': 400,
                    'message': '任务名称不能为空',
                    'data': {}
                }
            
            if trigger_type not in ['cron', 'interval', 'date']:
                return {
                    'code': 400,
                    'message': f'不支持的触发器类型: {trigger_type}',
                    'data': {}
                }
            
            if not tasks or len(tasks) == 0:
                return {
                    'code': 400,
                    'message': '子任务列表不能为空',
                    'data': {}
                }
            
            # 创建任务
            task_id = f'task_{datetime.now().strftime("%Y%m%d%H%M%S")}_{len(self.task_store)}'
            task = {
                'id': task_id,
                'name': name,
                'description': description,
                'trigger_type': trigger_type,
                'trigger_config': trigger_config,
                'tasks': tasks,
                'status': 'active',
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat()
            }
            
            # 添加到任务存储
            self.task_store.append(task)
            
            # 添加到调度器
            self._add_task_to_scheduler(task)
            
            # 保存任务
            self._save_tasks()
            
            return {
                'code': 200,
                'message': '创建自动化任务成功',
                'data': {
                    'task_id': task_id,
                    'task': task
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'创建自动化任务失败: {str(e)}',
                'data': {}
            }
    
    def list_tasks(self) -> Dict:
        """获取自动化任务列表
        
        Returns:
            Dict: 任务列表
        """
        try:
            return {
                'code': 200,
                'message': '获取成功',
                'data': {
                    'tasks': self.task_store,
                    'total_count': len(self.task_store)
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'获取任务列表失败: {str(e)}',
                'data': {}
            }
    
    def get_task(self, task_id: str) -> Dict:
        """获取自动化任务详情
        
        Args:
            task_id: 任务ID
        
        Returns:
            Dict: 任务详情
        """
        try:
            task = next((t for t in self.task_store if t.get('id') == task_id), None)
            if not task:
                return {
                    'code': 404,
                    'message': '任务不存在',
                    'data': {}
                }
            
            return {
                'code': 200,
                'message': '获取成功',
                'data': task
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'获取任务详情失败: {str(e)}',
                'data': {}
            }
    
    def update_task(
        self,
        task_id: str,
        name: Optional[str] = None,
        description: Optional[str] = None,
        trigger_type: Optional[str] = None,
        trigger_config: Optional[Dict[str, Any]] = None,
        tasks: Optional[List[Dict[str, Any]]] = None,
        status: Optional[str] = None
    ) -> Dict:
        """更新自动化任务
        
        Args:
            task_id: 任务ID
            name: 任务名称
            description: 任务描述
            trigger_type: 触发器类型
            trigger_config: 触发器配置
            tasks: 子任务列表
            status: 任务状态
        
        Returns:
            Dict: 操作结果
        """
        try:
            # 查找任务
            task_index = next((i for i, t in enumerate(self.task_store) if t.get('id') == task_id), -1)
            if task_index == -1:
                return {
                    'code': 404,
                    'message': '任务不存在',
                    'data': {}
                }
            
            task = self.task_store[task_index]
            
            # 更新任务
            if name is not None:
                task['name'] = name
            if description is not None:
                task['description'] = description
            if trigger_type is not None:
                if trigger_type not in ['cron', 'interval', 'date']:
                    return {
                        'code': 400,
                        'message': f'不支持的触发器类型: {trigger_type}',
                        'data': {}
                    }
                task['trigger_type'] = trigger_type
            if trigger_config is not None:
                task['trigger_config'] = trigger_config
            if tasks is not None:
                task['tasks'] = tasks
            if status is not None:
                task['status'] = status
            
            task['updated_at'] = datetime.now().isoformat()
            
            # 更新任务存储
            self.task_store[task_index] = task
            
            # 更新调度器
            if task.get('status') == 'active':
                self._add_task_to_scheduler(task)
            else:
                self.scheduler.remove_job(task_id)
                print(f'任务 {task_id} 已从调度器移除')
            
            # 保存任务
            self._save_tasks()
            
            return {
                'code': 200,
                'message': '更新自动化任务成功',
                'data': task
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'更新自动化任务失败: {str(e)}',
                'data': {}
            }
    
    def delete_task(self, task_id: str) -> Dict:
        """删除自动化任务
        
        Args:
            task_id: 任务ID
        
        Returns:
            Dict: 操作结果
        """
        try:
            # 查找任务
            task_index = next((i for i, t in enumerate(self.task_store) if t.get('id') == task_id), -1)
            if task_index == -1:
                return {
                    'code': 404,
                    'message': '任务不存在',
                    'data': {}
                }
            
            # 从调度器移除
            try:
                self.scheduler.remove_job(task_id)
                print(f'任务 {task_id} 已从调度器移除')
            except Exception as e:
                print(f'从调度器移除任务失败: {str(e)}')
            
            # 从任务存储移除
            self.task_store.pop(task_index)
            
            # 保存任务
            self._save_tasks()
            
            return {
                'code': 200,
                'message': '删除自动化任务成功',
                'data': {
                    'task_id': task_id
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'删除自动化任务失败: {str(e)}',
                'data': {}
            }
    
    def execute_task(self, task_id: str) -> Dict:
        """立即执行自动化任务
        
        Args:
            task_id: 任务ID
        
        Returns:
            Dict: 操作结果
        """
        try:
            # 查找任务
            task = next((t for t in self.task_store if t.get('id') == task_id), None)
            if not task:
                return {
                    'code': 404,
                    'message': '任务不存在',
                    'data': {}
                }
            
            tasks = task.get('tasks', [])
            if not tasks:
                return {
                    'code': 400,
                    'message': '任务没有子任务',
                    'data': {}
                }
            
            # 立即执行任务
            result = BatchService.parallel_execute_tasks(tasks)
            
            return {
                'code': 200,
                'message': '执行自动化任务成功',
                'data': {
                    'task_id': task_id,
                    'result': result
                }
            }
        except Exception as e:
            return {
                'code': 500,
                'message': f'执行自动化任务失败: {str(e)}',
                'data': {}
            }

# 创建全局自动化任务服务实例
auto_task_service = AutoTaskService()