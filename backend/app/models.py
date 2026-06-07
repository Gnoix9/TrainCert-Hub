from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum

# 枚举类型
class TrainingStatus(str, enum.Enum):
    DRAFT = "draft"           # 草稿
    PUBLISHED = "published"   # 已发布
    IN_PROGRESS = "in_progress"  # 进行中
    COMPLETED = "completed"   # 已完成
    CANCELLED = "cancelled"   # 已取消

class EnrollmentStatus(str, enum.Enum):
    PENDING = "pending"       # 待确认
    CONFIRMED = "confirmed"   # 已确认
    CANCELLED = "cancelled"   # 已取消
    COMPLETED = "completed"   # 已完成

class CheckInStatus(str, enum.Enum):
    PRESENT = "present"       # 已签到
    ABSENT = "absent"         # 缺席
    LATE = "late"             # 迟到
    LEAVE = "leave"           # 请假

class CertificateStatus(str, enum.Enum):
    NOT_ISSUED = "not_issued"  # 未发放
    ISSUED = "issued"          # 已发放
    REVOKED = "revoked"        # 已吊销

class UserRole(str, enum.Enum):
    ADMIN = "admin"           # 管理员
    INSTRUCTOR = "instructor" # 讲师
    STUDENT = "student"       # 学员

# 用户模型
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    role = Column(String(20), default=UserRole.STUDENT)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

# 讲师模型
class Instructor(Base):
    __tablename__ = "instructors"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    name = Column(String(100), nullable=False)
    title = Column(String(100))  # 职称
    expertise = Column(String(255))  # 专业领域
    email = Column(String(100))
    phone = Column(String(20))
    bio = Column(Text)  # 简介
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", backref="instructor_profile")
    trainings = relationship("Training", back_populates="instructor")

# 学员模型
class Student(Base):
    __tablename__ = "students"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    name = Column(String(100), nullable=False)
    employee_id = Column(String(50), unique=True, index=True)  # 工号
    department = Column(String(100))  # 部门
    email = Column(String(100))
    phone = Column(String(20))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", backref="student_profile")
    enrollments = relationship("Enrollment", back_populates="student")

# 培训班模型
class Training(Base):
    __tablename__ = "trainings"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    instructor_id = Column(Integer, ForeignKey("instructors.id"))
    start_date = Column(DateTime(timezone=True), nullable=False)
    end_date = Column(DateTime(timezone=True), nullable=False)
    location = Column(String(200))  # 培训地点
    max_students = Column(Integer, default=30)  # 最大学员数
    status = Column(String(20), default=TrainingStatus.DRAFT)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    instructor = relationship("Instructor", back_populates="trainings")
    enrollments = relationship("Enrollment", back_populates="training")
    checkins = relationship("CheckIn", back_populates="training")
    exams = relationship("Exam", back_populates="training")

# 报名模型
class Enrollment(Base):
    __tablename__ = "enrollments"
    
    id = Column(Integer, primary_key=True, index=True)
    training_id = Column(Integer, ForeignKey("trainings.id"))
    student_id = Column(Integer, ForeignKey("students.id"))
    status = Column(String(20), default=EnrollmentStatus.PENDING)
    enrolled_at = Column(DateTime(timezone=True), server_default=func.now())
    confirmed_at = Column(DateTime(timezone=True))
    notes = Column(Text)
    
    training = relationship("Training", back_populates="enrollments")
    student = relationship("Student", back_populates="enrollments")
    certificate = relationship("Certificate", back_populates="enrollment", uselist=False)

# 签到模型
class CheckIn(Base):
    __tablename__ = "checkins"
    
    id = Column(Integer, primary_key=True, index=True)
    training_id = Column(Integer, ForeignKey("trainings.id"))
    student_id = Column(Integer, ForeignKey("students.id"))
    check_in_date = Column(DateTime(timezone=True), nullable=False)  # 签到日期
    status = Column(String(20), default=CheckInStatus.PRESENT)
    check_in_time = Column(DateTime(timezone=True))  # 实际签到时间
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    training = relationship("Training", back_populates="checkins")
    student = relationship("Student")

# 考试模型
class Exam(Base):
    __tablename__ = "exams"
    
    id = Column(Integer, primary_key=True, index=True)
    training_id = Column(Integer, ForeignKey("trainings.id"))
    student_id = Column(Integer, ForeignKey("students.id"))
    exam_date = Column(DateTime(timezone=True))
    score = Column(Float)  # 分数
    max_score = Column(Float, default=100)
    passed = Column(Boolean, default=False)
    pass_score = Column(Float, default=60)  # 及格分数
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    training = relationship("Training", back_populates="exams")
    student = relationship("Student")

# 证书模型
class Certificate(Base):
    __tablename__ = "certificates"
    
    id = Column(Integer, primary_key=True, index=True)
    enrollment_id = Column(Integer, ForeignKey("enrollments.id"))
    certificate_no = Column(String(100), unique=True, index=True)  # 证书编号
    issue_date = Column(DateTime(timezone=True))
    status = Column(String(20), default=CertificateStatus.NOT_ISSUED)
    file_url = Column(String(500))  # 证书文件链接
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    enrollment = relationship("Enrollment", back_populates="certificate")

# 满意度调查模型
class Satisfaction(Base):
    __tablename__ = "satisfactions"
    
    id = Column(Integer, primary_key=True, index=True)
    training_id = Column(Integer, ForeignKey("trainings.id"))
    student_id = Column(Integer, ForeignKey("students.id"))
    instructor_rating = Column(Integer)  # 讲师评分 1-5
    content_rating = Column(Integer)  # 内容评分 1-5
    organization_rating = Column(Integer)  # 组织评分 1-5
    overall_rating = Column(Integer)  # 总体评分 1-5
    feedback = Column(Text)  # 意见建议
    submitted_at = Column(DateTime(timezone=True), server_default=func.now())
    
    training = relationship("Training")
    student = relationship("Student")
