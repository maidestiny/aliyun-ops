from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel, field_validator

from models.database import get_db
from routers.auth import get_current_user
from models.user import User
from services.workorder_service import WorkOrderService

router = APIRouter()


class CreateOrderRequest(BaseModel):
    title: str
    description: str
    category: str = "other"
    priority: str = "medium"
    resource_type: Optional[str] = None
    resource_id: Optional[str] = None

    @field_validator('title')
    @classmethod
    def title_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('标题不能为空')
        if len(v) > 200:
            raise ValueError('标题不能超过200个字符')
        return v

    @field_validator('description')
    @classmethod
    def description_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('描述不能为空')
        return v


class UpdateOrderRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    priority: Optional[str] = None
    resource_type: Optional[str] = None
    resource_id: Optional[str] = None


class AssignRequest(BaseModel):
    assignee_id: int


class CommentRequest(BaseModel):
    content: str


@router.get("/list")
def get_order_list(page: int = 1, page_size: int = 20, status: Optional[str] = None,
                   category: Optional[str] = None, priority: Optional[str] = None,
                   tab: Optional[str] = None, keyword: Optional[str] = None,
                   db: Session = Depends(get_db),
                   user: User = Depends(get_current_user)):
    if page_size > 100:
        page_size = 100
    if page_size < 1:
        page_size = 1
    return WorkOrderService.get_list(db, user, page, page_size, status, category, priority, tab, keyword)


@router.get("/{order_id}")
def get_order_detail(order_id: int, db: Session = Depends(get_db),
                     user: User = Depends(get_current_user)):
    return WorkOrderService.get_detail(db, order_id)


@router.post("/create")
def create_order(request: CreateOrderRequest, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    return WorkOrderService.create(db, user.id, request.title, request.description,
                                   request.category, request.priority,
                                   request.resource_type, request.resource_id)


@router.put("/{order_id}")
def update_order(order_id: int, request: UpdateOrderRequest, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    data = request.model_dump(exclude_unset=True)
    return WorkOrderService.update(db, order_id, user, **data)


@router.post("/{order_id}/assign")
def assign_order(order_id: int, request: AssignRequest, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    return WorkOrderService.assign(db, order_id, request.assignee_id, user)


@router.post("/{order_id}/claim")
def claim_order(order_id: int, db: Session = Depends(get_db),
                user: User = Depends(get_current_user)):
    return WorkOrderService.claim(db, order_id, user)


@router.post("/{order_id}/complete")
def complete_order(order_id: int, db: Session = Depends(get_db),
                   user: User = Depends(get_current_user)):
    return WorkOrderService.complete(db, order_id, user)


@router.post("/{order_id}/reopen")
def reopen_order(order_id: int, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    return WorkOrderService.reopen(db, order_id, user)


@router.get("/{order_id}/comments")
def get_comments(order_id: int, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    return WorkOrderService.get_comments(db, order_id)


@router.post("/{order_id}/comments")
def add_comment(order_id: int, request: CommentRequest, db: Session = Depends(get_db),
                user: User = Depends(get_current_user)):
    return WorkOrderService.add_comment(db, order_id, user.id, request.content)
