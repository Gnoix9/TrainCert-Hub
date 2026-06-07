from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.models import Exam, Training, Student
from app.schemas import ExamCreate, ExamUpdate, ExamResponse
from app.routers.auth import get_current_active_user

router = APIRouter()

@router.get("", response_model=dict)
def list_exams(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    training_id: Optional[int] = None,
    student_id: Optional[int] = None,
    passed: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    query = db.query(Exam)
    
    if training_id:
        query = query.filter(Exam.training_id == training_id)
    
    if student_id:
        query = query.filter(Exam.student_id == student_id)
    
    if passed is not None:
        query = query.filter(Exam.passed == passed)
    
    total = query.count()
    exams = query.order_by(Exam.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    
    result = []
    for exam in exams:
        result.append({
            "id": exam.id,
            "training_id": exam.training_id,
            "student_id": exam.student_id,
            "exam_date": exam.exam_date,
            "score": exam.score,
            "max_score": exam.max_score,
            "passed": exam.passed,
            "pass_score": exam.pass_score,
            "created_at": exam.created_at,
            "training_title": exam.training.title if exam.training else None,
            "student_name": exam.student.name if exam.student else None
        })
    
    return {
        "items": result,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size
    }

@router.post("", response_model=ExamResponse)
def create_exam(
    exam: ExamCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    # 检查培训班是否存在
    training = db.query(Training).filter(Training.id == exam.training_id).first()
    if not training:
        raise HTTPException(status_code=404, detail="培训班不存在")
    
    # 检查学员是否存在
    student = db.query(Student).filter(Student.id == exam.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="学员不存在")
    
    # 检查是否已有成绩
    existing = db.query(Exam).filter(
        Exam.training_id == exam.training_id,
        Exam.student_id == exam.student_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="该学员已有考试成绩")
    
    # 自动判断是否及格
    passed = exam.score >= exam.pass_score if exam.score is not None else False
    
    db_exam = Exam(**exam.dict(), passed=passed)
    db.add(db_exam)
    db.commit()
    db.refresh(db_exam)
    return db_exam

@router.post("/batch")
def batch_create_exams(
    batch_data: dict,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """批量录入成绩"""
    training_id = batch_data.get("training_id")
    exams = batch_data.get("exams", [])
    
    # 检查培训班是否存在
    training = db.query(Training).filter(Training.id == training_id).first()
    if not training:
        raise HTTPException(status_code=404, detail="培训班不存在")
    
    created_count = 0
    for exam_data in exams:
        student_id = exam_data.get("student_id")
        score = exam_data.get("score")
        
        # 检查是否已有成绩
        existing = db.query(Exam).filter(
            Exam.training_id == training_id,
            Exam.student_id == student_id
        ).first()
        
        if not existing:
            pass_score = exam_data.get("pass_score", 60)
            exam = Exam(
                training_id=training_id,
                student_id=student_id,
                score=score,
                max_score=exam_data.get("max_score", 100),
                pass_score=pass_score,
                passed=score >= pass_score if score is not None else False,
                exam_date=exam_data.get("exam_date") or datetime.now()
            )
            db.add(exam)
            created_count += 1
        else:
            # 更新成绩
            pass_score = exam_data.get("pass_score", existing.pass_score)
            existing.score = score
            existing.pass_score = pass_score
            existing.passed = score >= pass_score if score is not None else False
            existing.exam_date = exam_data.get("exam_date") or datetime.now()
    
    db.commit()
    return {"message": f"成功录入 {created_count} 条成绩"}

@router.get("/{exam_id}", response_model=dict)
def get_exam(
    exam_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="考试记录不存在")
    
    return {
        "id": exam.id,
        "training_id": exam.training_id,
        "student_id": exam.student_id,
        "exam_date": exam.exam_date,
        "score": exam.score,
        "max_score": exam.max_score,
        "passed": exam.passed,
        "pass_score": exam.pass_score,
        "created_at": exam.created_at,
        "training_title": exam.training.title if exam.training else None,
        "student_name": exam.student.name if exam.student else None,
        "student_employee_id": exam.student.employee_id if exam.student else None
    }

@router.put("/{exam_id}", response_model=ExamResponse)
def update_exam(
    exam_id: int,
    exam_update: ExamUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="考试记录不存在")
    
    update_data = exam_update.dict(exclude_unset=True)
    
    # 如果更新了分数，自动更新及格状态
    if "score" in update_data and update_data["score"] is not None:
        update_data["passed"] = update_data["score"] >= exam.pass_score
    
    for field, value in update_data.items():
        setattr(exam, field, value)
    
    db.commit()
    db.refresh(exam)
    return exam

@router.delete("/{exam_id}")
def delete_exam(
    exam_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="考试记录不存在")
    
    db.delete(exam)
    db.commit()
    return {"message": "删除成功"}

@router.get("/statistics/{training_id}")
def get_exam_statistics(
    training_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """获取培训班的考试统计"""
    from sqlalchemy import func
    
    training = db.query(Training).filter(Training.id == training_id).first()
    if not training:
        raise HTTPException(status_code=404, detail="培训班不存在")
    
    total_exams = db.query(Exam).filter(Exam.training_id == training_id).count()
    passed_count = db.query(Exam).filter(
        Exam.training_id == training_id,
        Exam.passed == True
    ).count()
    failed_count = total_exams - passed_count
    
    avg_score = db.query(func.avg(Exam.score)).filter(
        Exam.training_id == training_id
    ).scalar() or 0
    
    pass_rate = (passed_count / total_exams * 100) if total_exams > 0 else 0
    
    return {
        "training_id": training_id,
        "total_exams": total_exams,
        "passed_count": passed_count,
        "failed_count": failed_count,
        "pass_rate": round(pass_rate, 2),
        "average_score": round(avg_score, 2)
    }
