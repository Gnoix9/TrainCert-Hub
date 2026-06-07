from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, date

from app.database import get_db
from app.models import CheckIn, Training, Student, CheckInStatus
from app.schemas import CheckInCreate, CheckInUpdate, CheckInResponse
from app.routers.auth import get_current_active_user

router = APIRouter()

@router.get("", response_model=dict)
def list_checkins(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    training_id: Optional[int] = None,
    student_id: Optional[int] = None,
    status: Optional[str] = None,
    check_date: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    query = db.query(CheckIn)
    
    if training_id:
        query = query.filter(CheckIn.training_id == training_id)
    
    if student_id:
        query = query.filter(CheckIn.student_id == student_id)
    
    if status:
        query = query.filter(CheckIn.status == status)
    
    if check_date:
        try:
            check_date_obj = datetime.strptime(check_date, "%Y-%m-%d").date()
            query = query.filter(
                CheckIn.check_in_date >= datetime.combine(check_date_obj, datetime.min.time()),
                CheckIn.check_in_date < datetime.combine(check_date_obj, datetime.max.time())
            )
        except ValueError:
            pass
    
    total = query.count()
    checkins = query.order_by(CheckIn.check_in_date.desc()).offset((page - 1) * page_size).limit(page_size).all()
    
    result = []
    for checkin in checkins:
        result.append({
            "id": checkin.id,
            "training_id": checkin.training_id,
            "student_id": checkin.student_id,
            "check_in_date": checkin.check_in_date,
            "status": checkin.status,
            "check_in_time": checkin.check_in_time,
            "notes": checkin.notes,
            "created_at": checkin.created_at,
            "training_title": checkin.training.title if checkin.training else None,
            "student_name": checkin.student.name if checkin.student else None
        })
    
    return {
        "items": result,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size
    }

@router.post("", response_model=CheckInResponse)
def create_checkin(
    checkin: CheckInCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    # 检查培训班是否存在
    training = db.query(Training).filter(Training.id == checkin.training_id).first()
    if not training:
        raise HTTPException(status_code=404, detail="培训班不存在")
    
    # 检查学员是否存在
    student = db.query(Student).filter(Student.id == checkin.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="学员不存在")
    
    # 检查是否已签到
    existing = db.query(CheckIn).filter(
        CheckIn.training_id == checkin.training_id,
        CheckIn.student_id == checkin.student_id,
        CheckIn.check_in_date == checkin.check_in_date
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="该学员当天已签到")
    
    db_checkin = CheckIn(**checkin.dict())
    if checkin.status == CheckInStatus.PRESENT:
        db_checkin.check_in_time = datetime.now()
    
    db.add(db_checkin)
    db.commit()
    db.refresh(db_checkin)
    return db_checkin

@router.post("/batch")
def batch_checkin(
    batch_data: dict,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """批量签到"""
    training_id = batch_data.get("training_id")
    student_ids = batch_data.get("student_ids", [])
    check_in_date = batch_data.get("check_in_date")
    status = batch_data.get("status", CheckInStatus.PRESENT)
    
    try:
        check_date = datetime.strptime(check_in_date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="日期格式错误")
    
    # 检查培训班是否存在
    training = db.query(Training).filter(Training.id == training_id).first()
    if not training:
        raise HTTPException(status_code=404, detail="培训班不存在")
    
    created_count = 0
    for student_id in student_ids:
        # 检查是否已签到
        existing = db.query(CheckIn).filter(
            CheckIn.training_id == training_id,
            CheckIn.student_id == student_id,
            CheckIn.check_in_date == check_date
        ).first()
        
        if not existing:
            checkin = CheckIn(
                training_id=training_id,
                student_id=student_id,
                check_in_date=check_date,
                status=status,
                check_in_time=datetime.now() if status == CheckInStatus.PRESENT else None
            )
            db.add(checkin)
            created_count += 1
    
    db.commit()
    return {"message": f"成功签到 {created_count} 人"}

@router.get("/statistics/{training_id}")
def get_checkin_statistics(
    training_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """获取培训班的签到统计"""
    training = db.query(Training).filter(Training.id == training_id).first()
    if not training:
        raise HTTPException(status_code=404, detail="培训班不存在")
    
    total_checkins = db.query(CheckIn).filter(CheckIn.training_id == training_id).count()
    present_count = db.query(CheckIn).filter(
        CheckIn.training_id == training_id,
        CheckIn.status == CheckInStatus.PRESENT
    ).count()
    absent_count = db.query(CheckIn).filter(
        CheckIn.training_id == training_id,
        CheckIn.status == CheckInStatus.ABSENT
    ).count()
    late_count = db.query(CheckIn).filter(
        CheckIn.training_id == training_id,
        CheckIn.status == CheckInStatus.LATE
    ).count()
    
    attendance_rate = (present_count / total_checkins * 100) if total_checkins > 0 else 0
    
    return {
        "training_id": training_id,
        "total_checkins": total_checkins,
        "present_count": present_count,
        "absent_count": absent_count,
        "late_count": late_count,
        "attendance_rate": round(attendance_rate, 2)
    }

@router.put("/{checkin_id}", response_model=CheckInResponse)
def update_checkin(
    checkin_id: int,
    checkin_update: CheckInUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    checkin = db.query(CheckIn).filter(CheckIn.id == checkin_id).first()
    if not checkin:
        raise HTTPException(status_code=404, detail="签到记录不存在")
    
    for field, value in checkin_update.dict(exclude_unset=True).items():
        setattr(checkin, field, value)
    
    db.commit()
    db.refresh(checkin)
    return checkin

@router.delete("/{checkin_id}")
def delete_checkin(
    checkin_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    checkin = db.query(CheckIn).filter(CheckIn.id == checkin_id).first()
    if not checkin:
        raise HTTPException(status_code=404, detail="签到记录不存在")
    
    db.delete(checkin)
    db.commit()
    return {"message": "删除成功"}
