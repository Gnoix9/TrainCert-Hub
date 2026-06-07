from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.models import Satisfaction, Training, Student
from app.schemas import SatisfactionCreate, SatisfactionResponse
from app.routers.auth import get_current_active_user

router = APIRouter()

@router.get("", response_model=dict)
def list_satisfactions(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    training_id: Optional[int] = None,
    student_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    query = db.query(Satisfaction)
    
    if training_id:
        query = query.filter(Satisfaction.training_id == training_id)
    
    if student_id:
        query = query.filter(Satisfaction.student_id == student_id)
    
    total = query.count()
    satisfactions = query.order_by(Satisfaction.submitted_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    
    result = []
    for s in satisfactions:
        result.append({
            "id": s.id,
            "training_id": s.training_id,
            "student_id": s.student_id,
            "instructor_rating": s.instructor_rating,
            "content_rating": s.content_rating,
            "organization_rating": s.organization_rating,
            "overall_rating": s.overall_rating,
            "feedback": s.feedback,
            "submitted_at": s.submitted_at,
            "training_title": s.training.title if s.training else None,
            "student_name": s.student.name if s.student else None
        })
    
    return {
        "items": result,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size
    }

@router.post("", response_model=SatisfactionResponse)
def create_satisfaction(
    satisfaction: SatisfactionCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    # 检查培训班是否存在
    training = db.query(Training).filter(Training.id == satisfaction.training_id).first()
    if not training:
        raise HTTPException(status_code=404, detail="培训班不存在")
    
    # 检查学员是否存在
    student = db.query(Student).filter(Student.id == satisfaction.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="学员不存在")
    
    # 检查是否已提交评价
    existing = db.query(Satisfaction).filter(
        Satisfaction.training_id == satisfaction.training_id,
        Satisfaction.student_id == satisfaction.student_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="该学员已提交过评价")
    
    db_satisfaction = Satisfaction(**satisfaction.dict())
    db.add(db_satisfaction)
    db.commit()
    db.refresh(db_satisfaction)
    return db_satisfaction

@router.get("/{satisfaction_id}", response_model=dict)
def get_satisfaction(
    satisfaction_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    s = db.query(Satisfaction).filter(Satisfaction.id == satisfaction_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="评价记录不存在")
    
    return {
        "id": s.id,
        "training_id": s.training_id,
        "student_id": s.student_id,
        "instructor_rating": s.instructor_rating,
        "content_rating": s.content_rating,
        "organization_rating": s.organization_rating,
        "overall_rating": s.overall_rating,
        "feedback": s.feedback,
        "submitted_at": s.submitted_at,
        "training_title": s.training.title if s.training else None,
        "student_name": s.student.name if s.student else None
    }

@router.get("/statistics/{training_id}")
def get_satisfaction_statistics(
    training_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """获取培训班的满意度统计"""
    from sqlalchemy import func
    
    training = db.query(Training).filter(Training.id == training_id).first()
    if not training:
        raise HTTPException(status_code=404, detail="培训班不存在")
    
    total_surveys = db.query(Satisfaction).filter(Satisfaction.training_id == training_id).count()
    
    avg_instructor_rating = db.query(func.avg(Satisfaction.instructor_rating)).filter(
        Satisfaction.training_id == training_id
    ).scalar() or 0
    
    avg_content_rating = db.query(func.avg(Satisfaction.content_rating)).filter(
        Satisfaction.training_id == training_id
    ).scalar() or 0
    
    avg_organization_rating = db.query(func.avg(Satisfaction.organization_rating)).filter(
        Satisfaction.training_id == training_id
    ).scalar() or 0
    
    avg_overall_rating = db.query(func.avg(Satisfaction.overall_rating)).filter(
        Satisfaction.training_id == training_id
    ).scalar() or 0
    
    # 评分分布
    rating_distribution = db.query(
        Satisfaction.overall_rating,
        func.count(Satisfaction.id).label('count')
    ).filter(Satisfaction.training_id == training_id).group_by(Satisfaction.overall_rating).all()
    
    return {
        "training_id": training_id,
        "total_surveys": total_surveys,
        "avg_instructor_rating": round(avg_instructor_rating, 2),
        "avg_content_rating": round(avg_content_rating, 2),
        "avg_organization_rating": round(avg_organization_rating, 2),
        "avg_overall_rating": round(avg_overall_rating, 2),
        "rating_distribution": [{"rating": r.overall_rating, "count": r.count} for r in rating_distribution]
    }

@router.delete("/{satisfaction_id}")
def delete_satisfaction(
    satisfaction_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    satisfaction = db.query(Satisfaction).filter(Satisfaction.id == satisfaction_id).first()
    if not satisfaction:
        raise HTTPException(status_code=404, detail="评价记录不存在")
    
    db.delete(satisfaction)
    db.commit()
    return {"message": "删除成功"}
