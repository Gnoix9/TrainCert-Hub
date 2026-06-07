from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os

from app.database import engine, Base, SessionLocal
from app.routers import auth, trainings, instructors, students, enrollments, checkins, exams, certificates, statistics, satisfaction
from app.seed import seed_data

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 创建数据库表
    Base.metadata.create_all(bind=engine)
    
    # 初始化种子数据
    db = SessionLocal()
    try:
        seed_data(db)
    finally:
        db.close()
    
    yield

app = FastAPI(
    title="培训签到与证书发放系统",
    description="线下培训签到与证书发放管理系统",
    version="1.0.0",
    lifespan=lifespan
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(trainings.router, prefix="/api/trainings", tags=["培训班"])
app.include_router(instructors.router, prefix="/api/instructors", tags=["讲师"])
app.include_router(students.router, prefix="/api/students", tags=["学员"])
app.include_router(enrollments.router, prefix="/api/enrollments", tags=["报名"])
app.include_router(checkins.router, prefix="/api/checkins", tags=["签到"])
app.include_router(exams.router, prefix="/api/exams", tags=["考试"])
app.include_router(certificates.router, prefix="/api/certificates", tags=["证书"])
app.include_router(statistics.router, prefix="/api/statistics", tags=["统计"])
app.include_router(satisfaction.router, prefix="/api/satisfaction", tags=["满意度"])

@app.get("/api/health")
def health_check():
    return {"status": "healthy", "message": "系统运行正常"}

frontend_path = os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "dist")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="static")
