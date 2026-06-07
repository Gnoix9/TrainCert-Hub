from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.models import Certificate, Enrollment, Exam, CertificateStatus
from app.schemas import CertificateCreate, CertificateUpdate, CertificateResponse
from app.routers.auth import get_current_active_user

router = APIRouter()

@router.get("", response_model=dict)
def list_certificates(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = None,
    student_id: Optional[int] = None,
    training_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    query = db.query(Certificate).join(Enrollment)
    
    if status:
        query = query.filter(Certificate.status == status)
    
    if student_id:
        query = query.filter(Enrollment.student_id == student_id)
    
    if training_id:
        query = query.filter(Enrollment.training_id == training_id)
    
    total = query.count()
    certificates = query.order_by(Certificate.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    
    result = []
    for cert in certificates:
        result.append({
            "id": cert.id,
            "enrollment_id": cert.enrollment_id,
            "certificate_no": cert.certificate_no,
            "issue_date": cert.issue_date,
            "status": cert.status,
            "file_url": cert.file_url,
            "created_at": cert.created_at,
            "student_name": cert.enrollment.student.name if cert.enrollment and cert.enrollment.student else None,
            "training_title": cert.enrollment.training.title if cert.enrollment and cert.enrollment.training else None
        })
    
    return {
        "items": result,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size
    }

@router.post("", response_model=CertificateResponse)
def create_certificate(
    certificate: CertificateCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    # 检查报名记录是否存在
    enrollment = db.query(Enrollment).filter(Enrollment.id == certificate.enrollment_id).first()
    if not enrollment:
        raise HTTPException(status_code=404, detail="报名记录不存在")
    
    # 检查是否已有证书
    existing = db.query(Certificate).filter(Certificate.enrollment_id == certificate.enrollment_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="该报名记录已有证书")
    
    # 检查是否通过考试
    exam = db.query(Exam).filter(
        Exam.training_id == enrollment.training_id,
        Exam.student_id == enrollment.student_id,
        Exam.passed == True
    ).first()
    
    if not exam:
        raise HTTPException(status_code=400, detail="学员未通过考试，无法发放证书")
    
    # 生成证书编号
    if not certificate.certificate_no:
        certificate.certificate_no = f"CERT{enrollment.training_id:03d}{enrollment.student_id:03d}{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    db_certificate = Certificate(
        **certificate.dict(),
        status=CertificateStatus.ISSUED,
        issue_date=datetime.now()
    )
    db.add(db_certificate)
    db.commit()
    db.refresh(db_certificate)
    return db_certificate

@router.post("/batch-issue")
def batch_issue_certificates(
    batch_data: dict,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """批量发放证书 - 为所有通过考试的学员发放证书"""
    from app.models import Training
    
    training_id = batch_data.get("training_id")
    
    training = db.query(Training).filter(Training.id == training_id).first()
    if not training:
        raise HTTPException(status_code=404, detail="培训班不存在")
    
    # 获取所有通过考试的报名记录
    passed_exams = db.query(Exam).filter(
        Exam.training_id == training_id,
        Exam.passed == True
    ).all()
    
    issued_count = 0
    for exam in passed_exams:
        # 查找对应的报名记录
        enrollment = db.query(Enrollment).filter(
            Enrollment.training_id == training_id,
            Enrollment.student_id == exam.student_id
        ).first()
        
        if enrollment:
            # 检查是否已有证书
            existing = db.query(Certificate).filter(
                Certificate.enrollment_id == enrollment.id
            ).first()
            
            if not existing:
                cert_no = f"CERT{training_id:03d}{exam.student_id:03d}{datetime.now().strftime('%Y%m%d%H%M%S')}"
                certificate = Certificate(
                    enrollment_id=enrollment.id,
                    certificate_no=cert_no,
                    status=CertificateStatus.ISSUED,
                    issue_date=datetime.now(),
                    file_url=f"/certificates/{cert_no}.pdf"
                )
                db.add(certificate)
                issued_count += 1
    
    db.commit()
    return {"message": f"成功发放 {issued_count} 张证书"}

@router.get("/{certificate_id}", response_model=dict)
def get_certificate(
    certificate_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    cert = db.query(Certificate).filter(Certificate.id == certificate_id).first()
    if not cert:
        raise HTTPException(status_code=404, detail="证书不存在")
    
    return {
        "id": cert.id,
        "enrollment_id": cert.enrollment_id,
        "certificate_no": cert.certificate_no,
        "issue_date": cert.issue_date,
        "status": cert.status,
        "file_url": cert.file_url,
        "created_at": cert.created_at,
        "student_name": cert.enrollment.student.name if cert.enrollment and cert.enrollment.student else None,
        "student_employee_id": cert.enrollment.student.employee_id if cert.enrollment and cert.enrollment.student else None,
        "training_title": cert.enrollment.training.title if cert.enrollment and cert.enrollment.training else None,
        "training_start_date": cert.enrollment.training.start_date if cert.enrollment and cert.enrollment.training else None,
        "training_end_date": cert.enrollment.training.end_date if cert.enrollment and cert.enrollment.training else None
    }

@router.get("/verify/{certificate_no}")
def verify_certificate(
    certificate_no: str,
    db: Session = Depends(get_db)
):
    """验证证书真伪（公开接口）"""
    cert = db.query(Certificate).filter(Certificate.certificate_no == certificate_no).first()
    if not cert:
        raise HTTPException(status_code=404, detail="证书不存在")
    
    return {
        "valid": cert.status == CertificateStatus.ISSUED,
        "certificate_no": cert.certificate_no,
        "status": cert.status,
        "issue_date": cert.issue_date,
        "student_name": cert.enrollment.student.name if cert.enrollment and cert.enrollment.student else None,
        "training_title": cert.enrollment.training.title if cert.enrollment and cert.enrollment.training else None
    }

@router.put("/{certificate_id}", response_model=CertificateResponse)
def update_certificate(
    certificate_id: int,
    certificate_update: CertificateUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    certificate = db.query(Certificate).filter(Certificate.id == certificate_id).first()
    if not certificate:
        raise HTTPException(status_code=404, detail="证书不存在")
    
    for field, value in certificate_update.dict(exclude_unset=True).items():
        setattr(certificate, field, value)
    
    db.commit()
    db.refresh(certificate)
    return certificate

@router.post("/{certificate_id}/revoke")
def revoke_certificate(
    certificate_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """吊销证书"""
    certificate = db.query(Certificate).filter(Certificate.id == certificate_id).first()
    if not certificate:
        raise HTTPException(status_code=404, detail="证书不存在")
    
    if certificate.status != CertificateStatus.ISSUED:
        raise HTTPException(status_code=400, detail="只有已发放的证书可以吊销")
    
    certificate.status = CertificateStatus.REVOKED
    db.commit()
    return {"message": "证书已吊销"}

@router.delete("/{certificate_id}")
def delete_certificate(
    certificate_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    certificate = db.query(Certificate).filter(Certificate.id == certificate_id).first()
    if not certificate:
        raise HTTPException(status_code=404, detail="证书不存在")
    
    db.delete(certificate)
    db.commit()
    return {"message": "删除成功"}
