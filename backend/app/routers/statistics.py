from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import (
    Training, Student, Instructor, Enrollment, 
    CheckIn, Exam, Certificate, Satisfaction,
    TrainingStatus, CheckInStatus, CertificateStatus
)
from app.routers.auth import get_current_active_user

router = APIRouter()

@router.get("/dashboard")
def get_dashboard_statistics(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """获取仪表盘统计数据"""
    
    # 培训班统计
    total_trainings = db.query(Training).count()
    active_trainings = db.query(Training).filter(
        Training.status.in_([TrainingStatus.PUBLISHED, TrainingStatus.IN_PROGRESS])
    ).count()
    completed_trainings = db.query(Training).filter(
        Training.status == TrainingStatus.COMPLETED
    ).count()
    total_students = db.query(Student).count()
    total_instructors = db.query(Instructor).count()
    
    # 报名统计
    total_enrollments = db.query(Enrollment).count()
    confirmed_enrollments = db.query(Enrollment).filter(
        Enrollment.status == "confirmed"
    ).count()
    completion_rate = (confirmed_enrollments / total_enrollments * 100) if total_enrollments > 0 else 0
    
    # 签到统计
    total_checkins = db.query(CheckIn).count()
    present_count = db.query(CheckIn).filter(CheckIn.status == CheckInStatus.PRESENT).count()
    absent_count = db.query(CheckIn).filter(CheckIn.status == CheckInStatus.ABSENT).count()
    late_count = db.query(CheckIn).filter(CheckIn.status == CheckInStatus.LATE).count()
    attendance_rate = (present_count / total_checkins * 100) if total_checkins > 0 else 0
    
    # 考试统计
    total_exams = db.query(Exam).count()
    passed_count = db.query(Exam).filter(Exam.passed == True).count()
    failed_count = total_exams - passed_count
    pass_rate = (passed_count / total_exams * 100) if total_exams > 0 else 0
    avg_score = db.query(func.avg(Exam.score)).scalar() or 0
    
    # 满意度统计
    total_surveys = db.query(Satisfaction).count()
    avg_instructor_rating = db.query(func.avg(Satisfaction.instructor_rating)).scalar() or 0
    avg_content_rating = db.query(func.avg(Satisfaction.content_rating)).scalar() or 0
    avg_organization_rating = db.query(func.avg(Satisfaction.organization_rating)).scalar() or 0
    avg_overall_rating = db.query(func.avg(Satisfaction.overall_rating)).scalar() or 0
    
    return {
        "training_stats": {
            "total_trainings": total_trainings,
            "active_trainings": active_trainings,
            "completed_trainings": completed_trainings,
            "total_students": total_students,
            "total_instructors": total_instructors
        },
        "enrollment_stats": {
            "total_enrollments": total_enrollments,
            "confirmed_enrollments": confirmed_enrollments,
            "completion_rate": round(completion_rate, 2)
        },
        "checkin_stats": {
            "total_checkins": total_checkins,
            "present_count": present_count,
            "absent_count": absent_count,
            "late_count": late_count,
            "attendance_rate": round(attendance_rate, 2)
        },
        "exam_stats": {
            "total_exams": total_exams,
            "passed_count": passed_count,
            "failed_count": failed_count,
            "pass_rate": round(pass_rate, 2),
            "average_score": round(avg_score, 2)
        },
        "satisfaction_stats": {
            "total_surveys": total_surveys,
            "avg_instructor_rating": round(avg_instructor_rating, 2),
            "avg_content_rating": round(avg_content_rating, 2),
            "avg_organization_rating": round(avg_organization_rating, 2),
            "avg_overall_rating": round(avg_overall_rating, 2)
        }
    }

@router.get("/trainings")
def get_training_statistics(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """获取培训班统计"""
    from sqlalchemy import extract
    
    # 按月统计培训班数量
    monthly_stats = db.query(
        extract('year', Training.start_date).label('year'),
        extract('month', Training.start_date).label('month'),
        func.count(Training.id).label('count')
    ).group_by('year', 'month').order_by('year', 'month').all()
    
    # 按状态统计
    status_stats = db.query(
        Training.status,
        func.count(Training.id).label('count')
    ).group_by(Training.status).all()
    
    # 热门培训班（按报名人数）
    popular_trainings = db.query(
        Training.id,
        Training.title,
        func.count(Enrollment.id).label('enrollment_count')
    ).join(Enrollment).group_by(Training.id).order_by(func.count(Enrollment.id).desc()).limit(5).all()
    
    return {
        "monthly_stats": [{"year": int(s.year), "month": int(s.month), "count": s.count} for s in monthly_stats],
        "status_stats": [{"status": s.status, "count": s.count} for s in status_stats],
        "popular_trainings": [{"id": t.id, "title": t.title, "enrollment_count": t.enrollment_count} for t in popular_trainings]
    }

@router.get("/students")
def get_student_statistics(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """获取学员统计"""
    # 按部门统计
    dept_stats = db.query(
        Student.department,
        func.count(Student.id).label('count')
    ).filter(Student.department != None).group_by(Student.department).all()
    
    # 培训完成率统计
    completion_stats = db.query(
        Student.id,
        Student.name,
        func.count(Enrollment.id).label('total_enrollments'),
        func.sum(case([(Enrollment.status == 'completed', 1)], else_=0)).label('completed_count')
    ).join(Enrollment).group_by(Student.id).all()
    
    return {
        "department_stats": [{"department": s.department or "未分配", "count": s.count} for s in dept_stats],
        "completion_stats": [
            {
                "student_id": s.id,
                "student_name": s.name,
                "total_enrollments": s.total_enrollments,
                "completed_count": s.completed_count or 0,
                "completion_rate": round((s.completed_count or 0) / s.total_enrollments * 100, 2)
            } for s in completion_stats[:10]
        ]
    }

@router.get("/instructors")
def get_instructor_statistics(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """获取讲师统计"""
    # 讲师授课统计
    instructor_stats = db.query(
        Instructor.id,
        Instructor.name,
        func.count(Training.id).label('training_count'),
        func.avg(Satisfaction.instructor_rating).label('avg_rating')
    ).outerjoin(Training).outerjoin(Satisfaction, Satisfaction.training_id == Training.id).group_by(Instructor.id).all()
    
    return {
        "instructor_stats": [
            {
                "id": s.id,
                "name": s.name,
                "training_count": s.training_count,
                "avg_rating": round(s.avg_rating or 0, 2)
            } for s in instructor_stats
        ]
    }

# 辅助函数
from sqlalchemy import case
