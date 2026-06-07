from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime

from app.database import get_db
from app.models import Training, Enrollment, Instructor, TrainingStatus
from app.schemas import TrainingCreate, TrainingUpdate, TrainingResponse, TrainingListResponse
from app.routers.auth import get_current_active_user

router = APIRouter()

@router.get("", response_model=dict)
def list_trainings(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = None,
    keyword: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    query = db.query(Training)
    
    if status:
        query = query.filter(Training.status == status)
    
    if keyword:
        query = query.filter(Training.title.contains(keyword))
    
    total = query.count()
    trainings = query.order_by(Training.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    
    # 获取每个培训班的报名人数
    result = []
    for training in trainings:
        enrollment_count = db.query(Enrollment).filter(Enrollment.training_id == training.id).count()
        result.append({
            "id": training.id,
            "title": training.title,
            "start_date": training.start_date,
            "end_date": training.end_date,
            "location": training.location,
            "status": training.status,
            "max_students": training.max_students,
            "enrollment_count": enrollment_count,
            "instructor_name": training.instructor.name if training.instructor else None
        })
    
    return {
        "items": result,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size
    }

@router.get("/options", response_model=list)
def get_training_options(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """获取培训班选项列表（用于下拉选择）"""
    trainings = db.query(Training).filter(
        Training.status.in_([TrainingStatus.PUBLISHED, TrainingStatus.IN_PROGRESS])
    ).all()
    return [{"id": t.id, "title": t.title} for t in trainings]

@router.post("", response_model=TrainingResponse)
def create_training(
    training: TrainingCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    # 检查讲师是否存在
    instructor = db.query(Instructor).filter(Instructor.id == training.instructor_id).first()
    if not instructor:
        raise HTTPException(status_code=404, detail="讲师不存在")
    
    db_training = Training(**training.dict())
    db.add(db_training)
    db.commit()
    db.refresh(db_training)
    return db_training

@router.get("/{training_id}", response_model=dict)
def get_training(
    training_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    training = db.query(Training).filter(Training.id == training_id).first()
    if not training:
        raise HTTPException(status_code=404, detail="培训班不存在")
    
    enrollment_count = db.query(Enrollment).filter(Enrollment.training_id == training.id).count()
    
    return {
        "id": training.id,
        "title": training.title,
        "description": training.description,
        "instructor_id": training.instructor_id,
        "start_date": training.start_date,
        "end_date": training.end_date,
        "location": training.location,
        "max_students": training.max_students,
        "status": training.status,
        "created_at": training.created_at,
        "updated_at": training.updated_at,
        "enrollment_count": enrollment_count,
        "instructor": {
            "id": training.instructor.id,
            "name": training.instructor.name,
            "title": training.instructor.title,
            "email": training.instructor.email
        } if training.instructor else None
    }

@router.put("/{training_id}", response_model=TrainingResponse)
def update_training(
    training_id: int,
    training_update: TrainingUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    training = db.query(Training).filter(Training.id == training_id).first()
    if not training:
        raise HTTPException(status_code=404, detail="培训班不存在")
    
    # 检查讲师是否存在
    if training_update.instructor_id:
        instructor = db.query(Instructor).filter(Instructor.id == training_update.instructor_id).first()
        if not instructor:
            raise HTTPException(status_code=404, detail="讲师不存在")
    
    for field, value in training_update.dict(exclude_unset=True).items():
        setattr(training, field, value)
    
    training.updated_at = datetime.now()
    db.commit()
    db.refresh(training)
    return training

@router.delete("/{training_id}")
def delete_training(
    training_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    training = db.query(Training).filter(Training.id == training_id).first()
    if not training:
        raise HTTPException(status_code=404, detail="培训班不存在")
    
    # 检查是否有关联的报名记录
    enrollment_count = db.query(Enrollment).filter(Enrollment.training_id == training_id).count()
    if enrollment_count > 0:
        raise HTTPException(status_code=400, detail="该培训班已有报名记录，无法删除")
    
    db.delete(training)
    db.commit()
    return {"message": "删除成功"}

@router.post("/{training_id}/publish")
def publish_training(
    training_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    training = db.query(Training).filter(Training.id == training_id).first()
    if not training:
        raise HTTPException(status_code=404, detail="培训班不存在")
    
    if training.status != TrainingStatus.DRAFT:
        raise HTTPException(status_code=400, detail="只有草稿状态的培训班可以发布")
    
    training.status = TrainingStatus.PUBLISHED
    training.updated_at = datetime.now()
    db.commit()
    return {"message": "发布成功"}

@router.post("/{training_id}/start")
def start_training(
    training_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    training = db.query(Training).filter(Training.id == training_id).first()
    if not training:
        raise HTTPException(status_code=404, detail="培训班不存在")
    
    if training.status != TrainingStatus.PUBLISHED:
        raise HTTPException(status_code=400, detail="只有已发布的培训班可以开始")
    
    training.status = TrainingStatus.IN_PROGRESS
    training.updated_at = datetime.now()
    db.commit()
    return {"message": "培训已开始"}

@router.post("/{training_id}/complete")
def complete_training(
    training_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    training = db.query(Training).filter(Training.id == training_id).first()
    if not training:
        raise HTTPException(status_code=404, detail="培训班不存在")
    
    if training.status != TrainingStatus.IN_PROGRESS:
        raise HTTPException(status_code=400, detail="只有进行中的培训班可以完成")
    
    training.status = TrainingStatus.COMPLETED
    training.updated_at = datetime.now()
    
    # 更新所有已确认报名的状态为已完成
    enrollments = db.query(Enrollment).filter(
        Enrollment.training_id == training_id,
        Enrollment.status == "confirmed"
    ).all()
    for enrollment in enrollments:
        enrollment.status = "completed"
    
    db.commit()
    return {"message": "培训已完成"}
