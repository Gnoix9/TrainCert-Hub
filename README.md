# 培训签到与证书发放系统

一个完整的线下培训管理系统，包含培训班管理、讲师管理、学员管理、报名管理、签到管理、考试成绩管理、证书发放和满意度调查等功能。

## 技术栈

- **后端**: FastAPI + SQLAlchemy + SQLite
- **前端**: Vue3 + Naive UI + Pinia
- **认证**: JWT Token
- **部署**: Docker + Docker Compose

## 功能模块

### 1. 培训班管理
- 培训班的增删改查
- 培训班状态流转：草稿 → 已发布 → 进行中 → 已完成
- 培训班详情查看，包含报名学员列表

### 2. 讲师管理
- 讲师信息的增删改查
- 讲师与培训班的关联

### 3. 学员管理
- 学员信息的增删改查
- 按部门筛选学员
- 学员培训完成率统计

### 4. 报名管理
- 学员报名培训班
- 报名状态管理：待确认 → 已确认 → 已完成
- 报名取消功能

### 5. 签到管理
- 学员签到记录管理
- 批量签到功能
- 签到状态：已签到、缺席、迟到、请假

### 6. 考试成绩
- 考试成绩录入
- 批量录入成绩
- 及格/不及格自动判定
- 考试统计（通过率、平均分）

### 7. 证书管理
- 证书发放（只有通过考试的学员才能发放）
- 批量发放证书
- 证书状态管理：未发放、已发放、已吊销
- 证书真伪验证接口

### 8. 满意度调查
- 培训满意度评价提交
- 多维度评分：讲师、内容、组织、总体
- 满意度统计分析

### 9. 统计报表
- 仪表盘数据概览
- 培训班统计
- 报名统计
- 签到统计
- 考试统计
- 满意度统计

## 测试账号

系统启动时会自动创建以下测试账号：

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | admin | admin123 |
| 讲师 | instructor1 | 123456 |
| 学员 | student1 | 123456 |

> 注：系统还创建了 instructor2-4、student2-10 等测试账号，密码均为 123456

## 快速开始

### 一键启动（推荐）

```bash
# 添加执行权限
chmod +x start.sh stop.sh

# 启动服务
./start.sh

# 停止服务
./stop.sh
```

启动后访问：
- 前端：http://localhost:3000
- 后端API文档：http://localhost:8000/docs

### 使用 Docker 运行

```bash
# 构建并启动
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

访问地址：http://localhost:8000

### 本地开发

#### 后端启动

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 启动服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

后端API文档：http://localhost:8000/docs

#### 前端启动

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端访问：http://localhost:3000

#### 生产构建

```bash
cd frontend
npm run build
```

构建后的文件位于 `frontend/dist` 目录，FastAPI 会自动提供静态文件服务。

## 数据模型

### 核心实体

1. **User** - 用户（管理员、讲师、学员）
2. **Instructor** - 讲师信息
3. **Student** - 学员信息
4. **Training** - 培训班
5. **Enrollment** - 报名记录
6. **CheckIn** - 签到记录
7. **Exam** - 考试成绩
8. **Certificate** - 证书
9. **Satisfaction** - 满意度评价

### 状态流转

**培训班状态**:
```
draft → published → in_progress → completed
  ↑                                    ↓
  └──────────── cancelled ←────────────┘
```

**报名状态**:
```
pending → confirmed → completed
   ↓
cancelled
```

## API 接口

### 认证
- `POST /api/auth/login` - 登录
- `POST /api/auth/register` - 注册
- `GET /api/auth/me` - 获取当前用户信息

### 培训班
- `GET /api/trainings` - 培训班列表
- `POST /api/trainings` - 创建培训班
- `GET /api/trainings/{id}` - 培训班详情
- `PUT /api/trainings/{id}` - 更新培训班
- `DELETE /api/trainings/{id}` - 删除培训班
- `POST /api/trainings/{id}/publish` - 发布培训班
- `POST /api/trainings/{id}/start` - 开始培训
- `POST /api/trainings/{id}/complete` - 完成培训

### 讲师
- `GET /api/instructors` - 讲师列表
- `POST /api/instructors` - 创建讲师
- `GET /api/instructors/{id}` - 讲师详情
- `PUT /api/instructors/{id}` - 更新讲师
- `DELETE /api/instructors/{id}` - 删除讲师

### 学员
- `GET /api/students` - 学员列表
- `POST /api/students` - 创建学员
- `GET /api/students/{id}` - 学员详情
- `PUT /api/students/{id}` - 更新学员
- `DELETE /api/students/{id}` - 删除学员

### 报名
- `GET /api/enrollments` - 报名列表
- `POST /api/enrollments` - 创建报名
- `GET /api/enrollments/{id}` - 报名详情
- `PUT /api/enrollments/{id}` - 更新报名
- `DELETE /api/enrollments/{id}` - 删除报名
- `POST /api/enrollments/{id}/confirm` - 确认报名
- `POST /api/enrollments/{id}/cancel` - 取消报名

### 签到
- `GET /api/checkins` - 签到列表
- `POST /api/checkins` - 创建签到
- `POST /api/checkins/batch` - 批量签到
- `GET /api/checkins/statistics/{training_id}` - 签到统计

### 考试
- `GET /api/exams` - 考试列表
- `POST /api/exams` - 创建考试
- `POST /api/exams/batch` - 批量录入成绩
- `GET /api/exams/statistics/{training_id}` - 考试统计

### 证书
- `GET /api/certificates` - 证书列表
- `POST /api/certificates` - 创建证书
- `POST /api/certificates/batch-issue` - 批量发放证书
- `GET /api/certificates/verify/{certificate_no}` - 验证证书
- `POST /api/certificates/{id}/revoke` - 吊销证书

### 满意度
- `GET /api/satisfaction` - 满意度列表
- `POST /api/satisfaction` - 提交满意度评价
- `GET /api/satisfaction/statistics/{training_id}` - 满意度统计

### 统计
- `GET /api/statistics/dashboard` - 仪表盘统计

## 项目结构

```
.
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI 入口
│   │   ├── database.py      # 数据库配置
│   │   ├── models.py        # SQLAlchemy 模型
│   │   ├── schemas.py       # Pydantic 模型
│   │   ├── seed.py          # 种子数据
│   │   └── routers/         # API 路由
│   │       ├── auth.py
│   │       ├── trainings.py
│   │       ├── instructors.py
│   │       ├── students.py
│   │       ├── enrollments.py
│   │       ├── checkins.py
│   │       ├── exams.py
│   │       ├── certificates.py
│   │       ├── satisfaction.py
│   │       └── statistics.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── main.js          # Vue 入口
│   │   ├── App.vue
│   │   ├── router/          # Vue Router
│   │   ├── stores/          # Pinia Store
│   │   ├── utils/           # 工具函数
│   │   └── views/           # 页面组件
│   ├── package.json
│   └── vite.config.js
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## 核心功能入口

1. **仪表盘**: http://localhost:8000/ - 查看系统整体统计数据
2. **培训班管理**: http://localhost:8000/trainings - 管理培训班
3. **讲师管理**: http://localhost:8000/instructors - 管理讲师
4. **学员管理**: http://localhost:8000/students - 管理学员
5. **报名管理**: http://localhost:8000/enrollments - 管理报名
6. **签到管理**: http://localhost:8000/checkins - 管理签到
7. **考试成绩**: http://localhost:8000/exams - 管理考试成绩
8. **证书管理**: http://localhost:8000/certificates - 管理证书
9. **满意度调查**: http://localhost:8000/satisfaction - 满意度评价
10. **统计报表**: http://localhost:8000/statistics - 详细统计

## 开发说明

### 数据库

系统使用 SQLite 数据库，数据文件默认保存在 `./training_system.db`。首次启动时会自动：
1. 创建所有数据表
2. 初始化种子数据（测试账号、讲师、学员、培训班等）

### 前端开发

前端使用 Vite 构建工具，开发时支持热更新。代理配置在 `vite.config.js` 中：
- 前端: http://localhost:3000
- 后端API: http://localhost:8000/api

### 后端开发

后端使用 FastAPI，启动后自动访问：
- API文档: http://localhost:8000/docs
- 健康检查: http://localhost:8000/api/health

## 许可证

MIT License

## 更新日志

### v1.0.2 (2026-05-22)

#### 重要修复
1. **Python 3.13兼容性问题**：修复了pydantic-core 2.14.6与Python 3.13不兼容的问题，更新依赖版本以支持Python 3.13
2. **依赖版本更新**：更新了FastAPI、Pydantic、SQLAlchemy等核心依赖到最新稳定版本

#### 修复的问题
1. **Dashboard页面图表问题**：修复了Dashboard页面中图表引用但未渲染的问题，改用进度条展示培训班状态和签到状态分布
2. **批量接口参数接收问题**：修复了后端批量签到、批量录入成绩、批量发放证书接口的参数接收方式，确保前后端数据传递正确
3. **前端批量操作调用方式**：修正了前端调用批量接口时的参数格式，确保与后端接口一致

#### 新增功能
1. **一键启动脚本**：添加了 `start.sh` 和 `stop.sh` 脚本，简化项目启动和停止流程
2. **批量操作模型**：在schemas中添加了批量操作的Pydantic模型，提高代码可维护性

#### 优化改进
1. **数据可视化**：Dashboard页面使用进度条替代空白图表，提供更好的数据展示
2. **错误处理**：批量操作接口增加了更完善的参数验证和错误提示
3. **依赖管理**：优化了requirements.txt，使用更灵活的版本约束，提高兼容性

### v1.0.1 (2026-05-22)

#### 修复的问题
1. **Dashboard页面图表问题**：修复了Dashboard页面中图表引用但未渲染的问题，改用进度条展示培训班状态和签到状态分布
2. **批量接口参数接收问题**：修复了后端批量签到、批量录入成绩、批量发放证书接口的参数接收方式，确保前后端数据传递正确
3. **前端批量操作调用方式**：修正了前端调用批量接口时的参数格式，确保与后端接口一致

#### 新增功能
1. **一键启动脚本**：添加了 `start.sh` 和 `stop.sh` 脚本，简化项目启动和停止流程
2. **批量操作模型**：在schemas中添加了批量操作的Pydantic模型，提高代码可维护性

#### 优化改进
1. **数据可视化**：Dashboard页面使用进度条替代空白图表，提供更好的数据展示
2. **错误处理**：批量操作接口增加了更完善的参数验证和错误提示
