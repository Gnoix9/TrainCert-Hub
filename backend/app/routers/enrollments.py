from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.models import Enrollment, Training, Student, EnrollmentStatus
from app.schemas import EnrollmentCreate, EnrollmentUpdate, EnrollmentResponse
from app.routers.auth import get_current_active_user

router = APIRouter()

@router.get("", response_model=dict)
def list_enrollments(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    training_id: Optional[int] = None,
    student_id: Optional[int] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    query = db.query(Enrollment)
    
    if training_id:
        query = query.filter(Enrollment.training_id == training_id)
    
    if student_id:
        query = query.filter(Enrollment.student_id == student_id)
    
    if status:
        query = query.filter(Enrollment.status == status)
    
    total = query.count()
    enrollments = query.order_by(Enrollment.enrolled_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    
    result = []
    for enrollment in enrollments:
        result.append({
            "id": enrollment.id,
            "training_id": enrollment.training_id,
            "student_id": enrollment.student_id,
            "status": enrollment.status,
            "enrolled_at": enrollment.enrolled_at,
            "confirmed_at": enrollment.confirmed_at,
            "notes": enrollment.notes,
            "training": {
                "id": enrollment.training.id,
                "title": enrollment.training.title,
                "start_date": enrollment.training.start_date,
                "end_date": enrollment.training.end_date
            } if enrollment.training else None,
            "student": {
                "id": enrollment.student.id,
                "name": enrollment.student.name,
                "employee_id": enrollment.student.employee_id,
                "department": enrollment.student.department
            } if enrollment.student else None
        })
    
    return {
        "items": result,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size
    }

@router.post("", response_model=EnrollmentResponse)
def create_enrollment(
    enrollment: EnrollmentCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    # 检查培训班是否存在
    training = db.query(Training).filter(Training.id == enrollment.training_id).first()
    if not training:
        raise HTTPException(status_code=404, detail="培训班不存在")
    
    # 检查学员是否存在
    student = db.query(Student).filter(Student.id == enrollment.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="学员不存在")
    
    # 检查是否已报名
    existing = db.query(Enrollment).filter(
        Enrollment.training_id == enrollment.training_id,
        Enrollment.student_id == enrollment.student_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="该学员已报名此培训班")
    
    # 检查报名人数是否已满
    current_enrollments = db.query(Enrollment).filter(
        Enrollment.training_id == enrollment.training_id,
        Enrollment.status != EnrollmentStatus.CANCELLED
    ).count()
    if current_enrollments >= training.max_students:
        raise HTTPException(status_code=400, detail="培训班报名人数已满")
    
    db_enrollment = Enrollment(**enrollment.dict())
    db.add(db_enrollment)
    db.commit()
    db.refresh(db_enrollment)
    return db_enrollment

@router.get("/{enrollment_id}", response_model=dict)
def get_enrollment(
    enrollment_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    enrollment = db.query(Enrollment).filter(Enrollment.id == enrollment_id).first()
    if not enrollment:
        raise HTTPException(status_code=404, detail="报名记录不存在")
    
    return {
        "id": enrollment.id,
        "training_id": enrollment.training_id,
        "student_id": enrollment.student_id,
        "status": enrollment.status,
        "enrolled_at": enrollment.enrolled_at,
        "confirmed_at": enrollment.confirmed_at,
        "notes": enrollment.notes,
        "training": {
            "id": enrollment.training.id,
            "title": enrollment.training.title,
            "start_date": enrollment.training.start_date,
            "end_date": enrollment.training.end_date,
            "location": enrollment.training.location
        } if enrollment.training else None,
        "student": {
            "id": enrollment.student.id,
            "name": enrollment.student.name,
            "employee_id": enrollment.student.employee_id,
            "department": enrollment.student.department,
            "email": enrollment.student.email,
            "phone": enrollment.student.phone
        } if enrollment.student else None
    }

@router.put("/{enrollment_id}", response_model=EnrollmentResponse)
def update_enrollment(
    enrollment_id: int,
    enrollment_update: EnrollmentUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    enrollment = db.query(Enrollment).filter(Enrollment.id == enrollment_id).first()
    if not enrollment:
        raise HTTPException(status_code=404, detail="报名记录不存在")
    
    update_data = enrollment_update.dict(exclude_unset=True)
    
    # 如果状态变为已确认，设置确认时间
    if update_data.get("status") == EnrollmentStatus.CONFIRMED and enrollment.status != EnrollmentStatus.CONFIRMED:
        update_data["confirmed_at"] = datetime.now()
    
    for field, value in update_data.items():
        setattr(enrollment, field, value)
    
    db.commit()
    db.refresh(enrollment)
    return enrollment

@router.delete("/{enrollment_id}")
def delete_enrollment(
    enrollment_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    enrollment = db.query(Enrollment).filter(Enrollment.id == enrollment_id).first()
    if not enrollment:
        raise HTTPException(status_code=404, detail="报名记录不存在")
    
    db.delete(enrollment)
    db.commit()
    return {"message": "删除成功"}

@router.post("/{enrollment_id}/confirm")
def confirm_enrollment(
    enrollment_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    enrollment = db.query(Enrollment).filter(Enrollment.id == enrollment_id).first()
    if not enrollment:
        raise HTTPException(status_code=404, detail="报名记录不存在")
    
    if enrollment.status != EnrollmentStatus.PENDING:
        raise HTTPException(status_code=400, detail="只有待确认的报名可以确认")
    
    enrollment.status = EnrollmentStatus.CONFIRMED
    enrollment.confirmed_at = datetime.now()
    db.commit()
    return {"message": "报名已确认"}

@router.post("/{enrollment_id}/cancel")
def cancel_enrollment(
    enrollment_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    enrollment = db.query(Enrollment).filter(Enrollment.id == enrollment_id).first()
    if not enrollment:
        raise HTTPException(status_code=404, detail="报名记录不存在")
    
    if enrollment.status == EnrollmentStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="已完成的报名不能取消")
    
    enrollment.status = EnrollmentStatus.CANCELLED
    db.commit()
    return {"message": "报名已取消"}
