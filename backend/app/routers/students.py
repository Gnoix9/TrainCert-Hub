from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.models import Student, User, UserRole, Enrollment
from app.schemas import StudentCreate, StudentUpdate, StudentResponse
from app.routers.auth import get_current_active_user, get_password_hash

router = APIRouter()

@router.get("", response_model=dict)
def list_students(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    keyword: Optional[str] = None,
    department: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    query = db.query(Student)
    
    if keyword:
        query = query.filter(
            (Student.name.contains(keyword)) | 
            (Student.employee_id.contains(keyword))
        )
    
    if department:
        query = query.filter(Student.department == department)
    
    total = query.count()
    students = query.order_by(Student.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    
    return {
        "items": students,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size
    }

@router.get("/options", response_model=list)
def get_student_options(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """获取学员选项列表（用于下拉选择）"""
    students = db.query(Student).all()
    return [{"id": s.id, "name": s.name, "department": s.department} for s in students]

@router.get("/departments", response_model=list)
def get_departments(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """获取所有部门列表"""
    departments = db.query(Student.department).distinct().filter(Student.department != None).all()
    return [d[0] for d in departments if d[0]]

@router.post("", response_model=StudentResponse)
def create_student(
    student: StudentCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    # 检查工号是否已存在
    if student.employee_id:
        existing = db.query(Student).filter(Student.employee_id == student.employee_id).first()
        if existing:
            raise HTTPException(status_code=400, detail="工号已存在")
    
    # 创建关联的用户账号
    username = f"student_{student.employee_id}" if student.employee_id else f"student_{student.name}"
    user = User(
        username=username,
        email=student.email or f"{username}@example.com",
        hashed_password=get_password_hash("123456"),
        full_name=student.name,
        role=UserRole.STUDENT,
        is_active=True
    )
    db.add(user)
    db.flush()
    
    db_student = Student(
        user_id=user.id,
        **student.dict()
    )
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student

@router.get("/{student_id}", response_model=dict)
def get_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="学员不存在")
    
    # 获取培训统计
    enrollments = db.query(Enrollment).filter(Enrollment.student_id == student_id).all()
    completed_count = sum(1 for e in enrollments if e.status == "completed")
    
    return {
        "id": student.id,
        "name": student.name,
        "employee_id": student.employee_id,
        "department": student.department,
        "email": student.email,
        "phone": student.phone,
        "created_at": student.created_at,
        "enrollment_count": len(enrollments),
        "completed_count": completed_count
    }

@router.put("/{student_id}", response_model=StudentResponse)
def update_student(
    student_id: int,
    student_update: StudentUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="学员不存在")
    
    # 检查工号是否冲突
    if student_update.employee_id and student_update.employee_id != student.employee_id:
        existing = db.query(Student).filter(Student.employee_id == student_update.employee_id).first()
        if existing:
            raise HTTPException(status_code=400, detail="工号已存在")
    
    for field, value in student_update.dict(exclude_unset=True).items():
        setattr(student, field, value)
    
    db.commit()
    db.refresh(student)
    return student

@router.delete("/{student_id}")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="学员不存在")
    
    # 检查是否有报名记录
    enrollment_count = db.query(Enrollment).filter(Enrollment.student_id == student_id).count()
    if enrollment_count > 0:
        raise HTTPException(status_code=400, detail="该学员有报名记录，无法删除")
    
    db.delete(student)
    db.commit()
    return {"message": "删除成功"}
