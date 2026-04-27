from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from models.workorder import WorkOrder, WorkOrderComment
from models.user import User
from datetime import datetime


class WorkOrderService:
    @staticmethod
    def create(db: Session, creator_id: int, title: str, description: str,
               category: str, priority: str, resource_type: Optional[str] = None,
               resource_id: Optional[str] = None) -> Dict[str, Any]:
        order = WorkOrder(
            title=title,
            description=description,
            category=category,
            priority=priority,
            creator_id=creator_id,
            resource_type=resource_type,
            resource_id=resource_id,
        )
        db.add(order)
        db.commit()
        db.refresh(order)
        return {"code": 200, "message": "工单创建成功", "data": WorkOrderService._to_dict(order)}

    @staticmethod
    def get_list(db: Session, user: User, page: int = 1, page_size: int = 20,
                 status: Optional[str] = None, category: Optional[str] = None,
                 priority: Optional[str] = None, tab: Optional[str] = None,
                 keyword: Optional[str] = None) -> Dict[str, Any]:
        query = db.query(WorkOrder)

        if tab == "assigned_to_me":
            query = query.filter(WorkOrder.assignee_id == user.id)
        elif tab == "created_by_me":
            query = query.filter(WorkOrder.creator_id == user.id)

        if status:
            query = query.filter(WorkOrder.status == status)
        if category:
            query = query.filter(WorkOrder.category == category)
        if priority:
            query = query.filter(WorkOrder.priority == priority)
        if keyword:
            query = query.filter(
                WorkOrder.title.contains(keyword) | WorkOrder.description.contains(keyword)
            )

        total = query.count()
        orders = query.order_by(WorkOrder.created_at.desc()) \
            .offset((page - 1) * page_size).limit(page_size).all()

        return {
            "code": 200,
            "message": "success",
            "data": {
                "items": [WorkOrderService._to_dict(o) for o in orders],
                "total": total,
                "page": page,
                "page_size": page_size,
            },
        }

    @staticmethod
    def get_detail(db: Session, order_id: int) -> Dict[str, Any]:
        order = db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
        if not order:
            return {"code": 404, "message": "工单不存在"}
        return {"code": 200, "message": "success", "data": WorkOrderService._to_dict(order)}

    @staticmethod
    def update(db: Session, order_id: int, user: User, **kwargs) -> Dict[str, Any]:
        order = db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
        if not order:
            return {"code": 404, "message": "工单不存在"}
        if order.creator_id != user.id and user.role != "admin":
            return {"code": 403, "message": "无权限编辑此工单"}

        allowed = {"title", "description", "category", "priority", "resource_type", "resource_id"}
        for key in allowed:
            if key in kwargs and kwargs[key] is not None:
                setattr(order, key, kwargs[key])

        db.commit()
        db.refresh(order)
        return {"code": 200, "message": "更新成功", "data": WorkOrderService._to_dict(order)}

    @staticmethod
    def assign(db: Session, order_id: int, assignee_id: int, user: User) -> Dict[str, Any]:
        if user.role != "admin":
            return {"code": 403, "message": "无权限分派工单"}
        order = db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
        if not order:
            return {"code": 404, "message": "工单不存在"}
        if order.status != "pending":
            return {"code": 400, "message": "工单当前状态不允许分派"}
        assignee = db.query(User).filter(User.id == assignee_id).first()
        if not assignee:
            return {"code": 404, "message": "指定的处理人不存在"}

        order.assignee_id = assignee_id
        order.status = "processing"
        order.assigned_at = datetime.utcnow()
        db.commit()
        db.refresh(order)
        return {"code": 200, "message": "分派成功", "data": WorkOrderService._to_dict(order)}

    @staticmethod
    def claim(db: Session, order_id: int, user: User) -> Dict[str, Any]:
        order = db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
        if not order:
            return {"code": 404, "message": "工单不存在"}
        if order.status != "pending":
            return {"code": 400, "message": "工单当前状态不允许认领"}
        if order.assignee_id and order.assignee_id != user.id:
            return {"code": 400, "message": "该工单已被其他人认领"}
        if order.assignee_id == user.id:
            return {"code": 400, "message": "您已认领此工单"}

        order.assignee_id = user.id
        order.status = "processing"
        order.assigned_at = datetime.utcnow()
        db.commit()
        db.refresh(order)
        return {"code": 200, "message": "认领成功", "data": WorkOrderService._to_dict(order)}

    @staticmethod
    def complete(db: Session, order_id: int, user: User) -> Dict[str, Any]:
        order = db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
        if not order:
            return {"code": 404, "message": "工单不存在"}
        if order.status != "processing":
            return {"code": 400, "message": "工单当前状态不允许完成"}
        if order.assignee_id != user.id and user.role != "admin":
            return {"code": 403, "message": "无权限完成此工单"}

        order.status = "closed"
        order.closed_at = datetime.utcnow()
        db.commit()
        db.refresh(order)
        return {"code": 200, "message": "工单已关闭", "data": WorkOrderService._to_dict(order)}

    @staticmethod
    def reopen(db: Session, order_id: int, user: User) -> Dict[str, Any]:
        if user.role != "admin":
            return {"code": 403, "message": "无权限重新打开工单"}
        order = db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
        if not order:
            return {"code": 404, "message": "工单不存在"}
        if order.status != "closed":
            return {"code": 400, "message": "工单当前状态不允许重新打开"}

        order.status = "processing"
        order.closed_at = None
        db.commit()
        db.refresh(order)
        return {"code": 200, "message": "工单已重新打开", "data": WorkOrderService._to_dict(order)}

    @staticmethod
    def add_comment(db: Session, order_id: int, user_id: int, content: str) -> Dict[str, Any]:
        order = db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
        if not order:
            return {"code": 404, "message": "工单不存在"}

        comment = WorkOrderComment(workorder_id=order_id, user_id=user_id, content=content)
        db.add(comment)
        db.commit()
        db.refresh(comment)
        return {"code": 200, "message": "评论成功", "data": WorkOrderService._comment_to_dict(comment)}

    @staticmethod
    def get_comments(db: Session, order_id: int) -> Dict[str, Any]:
        order = db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
        if not order:
            return {"code": 404, "message": "工单不存在"}

        comments = db.query(WorkOrderComment).filter(
            WorkOrderComment.workorder_id == order_id
        ).order_by(WorkOrderComment.created_at.asc()).all()

        return {
            "code": 200,
            "message": "success",
            "data": [WorkOrderService._comment_to_dict(c) for c in comments],
        }

    @staticmethod
    def _to_dict(order: WorkOrder) -> dict:
        return {
            "id": order.id,
            "title": order.title,
            "description": order.description,
            "category": order.category,
            "priority": order.priority,
            "status": order.status,
            "creator_id": order.creator_id,
            "creator_name": order.creator.username if order.creator else None,
            "assignee_id": order.assignee_id,
            "assignee_name": order.assignee.username if order.assignee else None,
            "resource_type": order.resource_type,
            "resource_id": order.resource_id,
            "created_at": str(order.created_at) if order.created_at else None,
            "updated_at": str(order.updated_at) if order.updated_at else None,
            "assigned_at": str(order.assigned_at) if order.assigned_at else None,
            "closed_at": str(order.closed_at) if order.closed_at else None,
            "comments": [WorkOrderService._comment_to_dict(c) for c in order.comments] if order.comments else [],
        }

    @staticmethod
    def _comment_to_dict(comment: WorkOrderComment) -> dict:
        return {
            "id": comment.id,
            "workorder_id": comment.workorder_id,
            "user_id": comment.user_id,
            "user_name": comment.user.username if comment.user else None,
            "content": comment.content,
            "created_at": str(comment.created_at) if comment.created_at else None,
        }
