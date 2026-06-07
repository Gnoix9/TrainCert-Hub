from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from app.models import TrainingStatus, EnrollmentStatus, CheckInStatus, CertificateStatus, UserRole

# 基础响应模型
class ResponseBase(BaseModel):
    code: int = 200
    message: str = "success"
    data: Optional[dict] = None

# 分页响应
class PaginatedResponse(BaseModel):
    items: List[dict]
    total: int
    page: int
    page_size: int
    pages: int

# 用户相关
class UserBase(BaseModel):
    username: str
    email: str
    full_name: str
    role: str = UserRole.STUDENT

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

# 讲师相关
class InstructorBase(BaseModel):
    name: str
    title: Optional[str] = None
    expertise: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    bio: Optional[str] = None

class InstructorCreate(InstructorBase):
    pass

class InstructorUpdate(InstructorBase):
    name: Optional[str] = None

class InstructorResponse(InstructorBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# 学员相关
class StudentBase(BaseModel):
    name: str
    employee_id: Optional[str] = None
    department: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None

class StudentCreate(StudentBase):
    pass

class StudentUpdate(StudentBase):
    name: Optional[str] = None

class StudentResponse(StudentBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# 培训班相关
class TrainingBase(BaseModel):
    title: str
    description: Optional[str] = None
    instructor_id: int
    start_date: datetime
    end_date: datetime
    location: Optional[str] = None
    max_students: int = 30
    status: str = TrainingStatus.DRAFT

class TrainingCreate(TrainingBase):
    pass

class TrainingUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    instructor_id: Optional[int] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    location: Optional[str] = None
    max_students: Optional[int] = None
    status: Optional[str] = None

class TrainingResponse(TrainingBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    instructor: Optional[InstructorResponse] = None
    enrollment_count: int = 0
    
    class Config:
        from_attributes = True

class TrainingListResponse(BaseModel):
    id: int
    title: str
    start_date: datetime
    end_date: datetime
    location: Optional[str] = None
    status: str
    max_students: int
    enrollment_count: int = 0
    instructor_name: Optional[str] = None

# 报名相关
class EnrollmentBase(BaseModel):
    training_id: int
    student_id: int
    notes: Optional[str] = None

class EnrollmentCreate(EnrollmentBase):
    pass

class EnrollmentUpdate(BaseModel):
    status: Optional[str] = None
    notes: Optional[str] = None

class EnrollmentResponse(EnrollmentBase):
    id: int
    status: str
    enrolled_at: datetime
    confirmed_at: Optional[datetime] = None
    training: Optional[TrainingResponse] = None
    student: Optional[StudentResponse] = None
    
    class Config:
        from_attributes = True

# 签到相关
class CheckInBase(BaseModel):
    training_id: int
    student_id: int
    check_in_date: datetime
    status: str = CheckInStatus.PRESENT
    notes: Optional[str] = None

class CheckInCreate(CheckInBase):
    pass

class CheckInUpdate(BaseModel):
    status: Optional[str] = None
    check_in_time: Optional[datetime] = None
    notes: Optional[str] = None

class CheckInResponse(CheckInBase):
    id: int
    check_in_time: Optional[datetime] = None
    created_at: datetime
    training_title: Optional[str] = None
    student_name: Optional[str] = None
    
    class Config:
        from_attributes = True

# 考试相关
class ExamBase(BaseModel):
    training_id: int
    student_id: int
    exam_date: Optional[datetime] = None
    score: Optional[float] = None
    max_score: float = 100
    pass_score: float = 60

class ExamCreate(ExamBase):
    pass

class ExamUpdate(BaseModel):
    score: Optional[float] = None
    exam_date: Optional[datetime] = None
    passed: Optional[bool] = None

class ExamResponse(ExamBase):
    id: int
    passed: bool
    created_at: datetime
    training_title: Optional[str] = None
    student_name: Optional[str] = None
    
    class Config:
        from_attributes = True

# 证书相关
class CertificateBase(BaseModel):
    enrollment_id: int
    certificate_no: Optional[str] = None

class CertificateCreate(CertificateBase):
    pass

class CertificateUpdate(BaseModel):
    status: Optional[str] = None
    issue_date: Optional[datetime] = None
    file_url: Optional[str] = None

class CertificateResponse(BaseModel):
    id: int
    enrollment_id: int
    certificate_no: Optional[str] = None
    issue_date: Optional[datetime] = None
    status: str
    file_url: Optional[str] = None
    created_at: datetime
    student_name: Optional[str] = None
    training_title: Optional[str] = None
    
    class Config:
        from_attributes = True

# 满意度相关
class SatisfactionBase(BaseModel):
    training_id: int
    student_id: int
    instructor_rating: int = Field(..., ge=1, le=5)
    content_rating: int = Field(..., ge=1, le=5)
    organization_rating: int = Field(..., ge=1, le=5)
    overall_rating: int = Field(..., ge=1, le=5)
    feedback: Optional[str] = None

class SatisfactionCreate(SatisfactionBase):
    pass

class SatisfactionResponse(SatisfactionBase):
    id: int
    submitted_at: datetime
    training_title: Optional[str] = None
    student_name: Optional[str] = None
    
    class Config:
        from_attributes = True

# 统计相关
class TrainingStatistics(BaseModel):
    total_trainings: int
    active_trainings: int
    completed_trainings: int
    total_students: int
    total_instructors: int

class EnrollmentStatistics(BaseModel):
    total_enrollments: int
    confirmed_enrollments: int
    completion_rate: float

class CheckInStatistics(BaseModel):
    total_checkins: int
    present_count: int
    absent_count: int
    late_count: int
    attendance_rate: float

class ExamStatistics(BaseModel):
    total_exams: int
    passed_count: int
    failed_count: int
    pass_rate: float
    average_score: float

class SatisfactionStatistics(BaseModel):
    total_surveys: int
    avg_instructor_rating: float
    avg_content_rating: float
    avg_organization_rating: float
    avg_overall_rating: float

class DashboardStatistics(BaseModel):
    training_stats: TrainingStatistics
    enrollment_stats: EnrollmentStatistics
    checkin_stats: CheckInStatistics
    exam_stats: ExamStatistics
    satisfaction_stats: SatisfactionStatistics

# 批量操作相关
class BatchCheckIn(BaseModel):
    training_id: int
    student_ids: List[int]
    check_in_date: str
    status: str = "present"

class BatchExam(BaseModel):
    training_id: int
    exams: List[dict]

class BatchCertificate(BaseModel):
    training_id: int
