from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.models import Instructor, User, UserRole
from app.schemas import InstructorCreate, InstructorUpdate, InstructorResponse
from app.routers.auth import get_current_active_user, get_password_hash

router = APIRouter()

@router.get("", response_model=dict)
def list_instructors(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    keyword: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    query = db.query(Instructor)
    
    if keyword:
        query = query.filter(Instructor.name.contains(keyword))
    
    if is_active is not None:
        query = query.filter(Instructor.is_active == is_active)
    
    total = query.count()
    instructors = query.order_by(Instructor.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    
    return {
        "items": instructors,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size
    }

@router.get("/options", response_model=list)
def get_instructor_options(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """获取讲师选项列表（用于下拉选择）"""
    instructors = db.query(Instructor).filter(Instructor.is_active == True).all()
    return [{"id": i.id, "name": i.name, "title": i.title} for i in instructors]

@router.post("", response_model=InstructorResponse)
def create_instructor(
    instructor: InstructorCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    # 创建关联的用户账号
    username = f"instructor_{instructor.email.split('@')[0]}"
    user = User(
        username=username,
        email=instructor.email,
        hashed_password=get_password_hash("123456"),
        full_name=instructor.name,
        role=UserRole.INSTRUCTOR,
        is_active=True
    )
    db.add(user)
    db.flush()
    
    db_instructor = Instructor(
        user_id=user.id,
        **instructor.dict()
    )
    db.add(db_instructor)
    db.commit()
    db.refresh(db_instructor)
    return db_instructor

@router.get("/{instructor_id}", response_model=dict)
def get_instructor(
    instructor_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    instructor = db.query(Instructor).filter(Instructor.id == instructor_id).first()
    if not instructor:
        raise HTTPException(status_code=404, detail="讲师不存在")
    
    # 获取培训数量
    training_count = len(instructor.trainings) if instructor.trainings else 0
    
    return {
        "id": instructor.id,
        "name": instructor.name,
        "title": instructor.title,
        "expertise": instructor.expertise,
        "email": instructor.email,
        "phone": instructor.phone,
        "bio": instructor.bio,
        "is_active": instructor.is_active,
        "created_at": instructor.created_at,
        "training_count": training_count
    }

@router.put("/{instructor_id}", response_model=InstructorResponse)
def update_instructor(
    instructor_id: int,
    instructor_update: InstructorUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    instructor = db.query(Instructor).filter(Instructor.id == instructor_id).first()
    if not instructor:
        raise HTTPException(status_code=404, detail="讲师不存在")
    
    for field, value in instructor_update.dict(exclude_unset=True).items():
        setattr(instructor, field, value)
    
    db.commit()
    db.refresh(instructor)
    return instructor

@router.delete("/{instructor_id}")
def delete_instructor(
    instructor_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    instructor = db.query(Instructor).filter(Instructor.id == instructor_id).first()
    if not instructor:
        raise HTTPException(status_code=404, detail="讲师不存在")
    
    # 检查是否有培训课程关联
    if instructor.trainings and len(instructor.trainings) > 0:
        raise HTTPException(status_code=400, detail="该讲师有关联的培训课程，无法删除")
    
    db.delete(instructor)
    db.commit()
    return {"message": "删除成功"}
