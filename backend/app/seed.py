from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from passlib.context import CryptContext
from app.models import (
    User, Instructor, Student, Training, Enrollment, 
    CheckIn, Exam, Certificate, Satisfaction,
    TrainingStatus, EnrollmentStatus, CheckInStatus, CertificateStatus, UserRole
)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def seed_data(db: Session):
    """初始化种子数据"""
    
    # 检查是否已有数据
    if db.query(User).first():
        return
    
    print("开始初始化种子数据...")
    
    # 创建管理员用户
    admin_user = User(
        username="admin",
        email="admin@example.com",
        hashed_password=get_password_hash("admin123"),
        full_name="系统管理员",
        role=UserRole.ADMIN,
        is_active=True
    )
    db.add(admin_user)
    
    # 创建讲师用户和数据
    instructors_data = [
        {"name": "张教授", "title": "高级讲师", "expertise": "Python开发, 人工智能", "email": "zhang@example.com"},
        {"name": "李老师", "title": "资深工程师", "expertise": "数据分析, 机器学习", "email": "li@example.com"},
        {"name": "王专家", "title": "技术总监", "expertise": "系统架构, 云计算", "email": "wang@example.com"},
        {"name": "陈博士", "title": "研究员", "expertise": "深度学习, 计算机视觉", "email": "chen@example.com"},
    ]
    
    instructors = []
    for i, inst_data in enumerate(instructors_data):
        # 创建用户
        user = User(
            username=f"instructor{i+1}",
            email=inst_data["email"],
            hashed_password=get_password_hash("123456"),
            full_name=inst_data["name"],
            role=UserRole.INSTRUCTOR,
            is_active=True
        )
        db.add(user)
        db.flush()
        
        # 创建讲师档案
        instructor = Instructor(
            user_id=user.id,
            name=inst_data["name"],
            title=inst_data["title"],
            expertise=inst_data["expertise"],
            email=inst_data["email"],
            phone=f"1380013{i:04d}",
            bio=f"{inst_data['name']}是一位经验丰富的{inst_data['title']}，专注于{inst_data['expertise']}领域。",
            is_active=True
        )
        db.add(instructor)
        instructors.append(instructor)
    
    db.flush()
    
    # 创建学员数据
    students_data = [
        {"name": "学员A", "department": "技术部", "employee_id": "EMP001"},
        {"name": "学员B", "department": "产品部", "employee_id": "EMP002"},
        {"name": "学员C", "department": "运营部", "employee_id": "EMP003"},
        {"name": "学员D", "department": "技术部", "employee_id": "EMP004"},
        {"name": "学员E", "department": "市场部", "employee_id": "EMP005"},
        {"name": "学员F", "department": "技术部", "employee_id": "EMP006"},
        {"name": "学员G", "department": "财务部", "employee_id": "EMP007"},
        {"name": "学员H", "department": "人事部", "employee_id": "EMP008"},
        {"name": "学员I", "department": "技术部", "employee_id": "EMP009"},
        {"name": "学员J", "department": "产品部", "employee_id": "EMP010"},
    ]
    
    students = []
    for i, stu_data in enumerate(students_data):
        # 创建用户
        user = User(
            username=f"student{i+1}",
            email=f"student{i+1}@example.com",
            hashed_password=get_password_hash("123456"),
            full_name=stu_data["name"],
            role=UserRole.STUDENT,
            is_active=True
        )
        db.add(user)
        db.flush()
        
        # 创建学员档案
        student = Student(
            user_id=user.id,
            name=stu_data["name"],
            employee_id=stu_data["employee_id"],
            department=stu_data["department"],
            email=f"student{i+1}@example.com",
            phone=f"1390013{i:04d}"
        )
        db.add(student)
        students.append(student)
    
    db.flush()
    
    # 创建培训班数据
    now = datetime.now()
    trainings_data = [
        {
            "title": "Python基础编程培训",
            "description": "从零开始学习Python编程，掌握基础语法和常用库",
            "instructor_id": instructors[0].id,
            "start_date": now - timedelta(days=30),
            "end_date": now - timedelta(days=25),
            "location": "会议室A",
            "max_students": 20,
            "status": TrainingStatus.COMPLETED
        },
        {
            "title": "数据分析与可视化",
            "description": "学习使用Pandas、Matplotlib进行数据分析和可视化",
            "instructor_id": instructors[1].id,
            "start_date": now - timedelta(days=15),
            "end_date": now - timedelta(days=10),
            "location": "会议室B",
            "max_students": 15,
            "status": TrainingStatus.COMPLETED
        },
        {
            "title": "机器学习入门",
            "description": "了解机器学习基础概念和常用算法",
            "instructor_id": instructors[2].id,
            "start_date": now - timedelta(days=5),
            "end_date": now + timedelta(days=2),
            "location": "培训室C",
            "max_students": 25,
            "status": TrainingStatus.IN_PROGRESS
        },
        {
            "title": "深度学习实战",
            "description": "使用TensorFlow和PyTorch构建深度学习模型",
            "instructor_id": instructors[3].id,
            "start_date": now + timedelta(days=7),
            "end_date": now + timedelta(days=14),
            "location": "在线培训",
            "max_students": 30,
            "status": TrainingStatus.PUBLISHED
        },
        {
            "title": "系统架构设计",
            "description": "学习大型系统架构设计原则和最佳实践",
            "instructor_id": instructors[2].id,
            "start_date": now + timedelta(days=21),
            "end_date": now + timedelta(days=28),
            "location": "会议室A",
            "max_students": 20,
            "status": TrainingStatus.DRAFT
        },
    ]
    
    trainings = []
    for train_data in trainings_data:
        training = Training(**train_data)
        db.add(training)
        trainings.append(training)
    
    db.flush()
    
    # 创建报名数据
    for i, training in enumerate(trainings):
        # 为每个培训班报名5-8个学员
        num_enrollments = min(5 + i, len(students))
        for j in range(num_enrollments):
            status = EnrollmentStatus.COMPLETED if training.status == TrainingStatus.COMPLETED else \
                     EnrollmentStatus.CONFIRMED if training.status in [TrainingStatus.IN_PROGRESS, TrainingStatus.PUBLISHED] else \
                     EnrollmentStatus.PENDING
            
            enrollment = Enrollment(
                training_id=training.id,
                student_id=students[j].id,
                status=status,
                enrolled_at=training.start_date - timedelta(days=7),
                confirmed_at=training.start_date - timedelta(days=5) if status != EnrollmentStatus.PENDING else None
            )
            db.add(enrollment)
            db.flush()
            
            # 为已完成的培训班创建签到记录
            if training.status == TrainingStatus.COMPLETED:
                for day in range((training.end_date - training.start_date).days + 1):
                    check_in_date = training.start_date + timedelta(days=day)
                    # 随机签到状态
                    import random
                    status_options = [CheckInStatus.PRESENT, CheckInStatus.PRESENT, CheckInStatus.PRESENT, 
                                     CheckInStatus.LATE, CheckInStatus.ABSENT]
                    checkin_status = random.choice(status_options)
                    
                    checkin = CheckIn(
                        training_id=training.id,
                        student_id=students[j].id,
                        check_in_date=check_in_date,
                        status=checkin_status,
                        check_in_time=check_in_date + timedelta(hours=9, minutes=random.randint(0, 30)) if checkin_status != CheckInStatus.ABSENT else None
                    )
                    db.add(checkin)
                
                # 创建考试成绩
                score = random.randint(55, 100)
                exam = Exam(
                    training_id=training.id,
                    student_id=students[j].id,
                    exam_date=training.end_date,
                    score=score,
                    max_score=100,
                    passed=score >= 60,
                    pass_score=60
                )
                db.add(exam)
                
                # 为通过考试的学员发放证书
                if score >= 60:
                    cert_no = f"CERT{training.id:03d}{students[j].id:03d}{datetime.now().strftime('%Y%m%d')}"
                    certificate = Certificate(
                        enrollment_id=enrollment.id,
                        certificate_no=cert_no,
                        issue_date=training.end_date + timedelta(days=3),
                        status=CertificateStatus.ISSUED,
                        file_url=f"/certificates/{cert_no}.pdf"
                    )
                    db.add(certificate)
                
                # 创建满意度调查
                satisfaction = Satisfaction(
                    training_id=training.id,
                    student_id=students[j].id,
                    instructor_rating=random.randint(3, 5),
                    content_rating=random.randint(3, 5),
                    organization_rating=random.randint(3, 5),
                    overall_rating=random.randint(3, 5),
                    feedback="培训内容很实用，讲师讲解清晰，收获很大！" if random.random() > 0.5 else None
                )
                db.add(satisfaction)
    
    # 为进行中的培训班创建部分签到记录
    training = trainings[2]  # 进行中的培训班
    for j in range(5):
        for day in range(5):  # 已过去的5天
            check_in_date = training.start_date + timedelta(days=day)
            import random
            checkin_status = random.choice([CheckInStatus.PRESENT, CheckInStatus.PRESENT, CheckInStatus.LATE])
            
            checkin = CheckIn(
                training_id=training.id,
                student_id=students[j].id,
                check_in_date=check_in_date,
                status=checkin_status,
                check_in_time=check_in_date + timedelta(hours=9, minutes=random.randint(0, 30))
            )
            db.add(checkin)
    
    db.commit()
    print("种子数据初始化完成！")
