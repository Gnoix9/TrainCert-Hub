import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { public: true }
  },
  {
    path: '/',
    name: 'Layout',
    component: () => import('@/views/Layout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '仪表盘', icon: 'HomeOutline' }
      },
      {
        path: 'trainings',
        name: 'Trainings',
        component: () => import('@/views/trainings/Index.vue'),
        meta: { title: '培训班管理', icon: 'SchoolOutline' }
      },
      {
        path: 'trainings/create',
        name: 'TrainingCreate',
        component: () => import('@/views/trainings/Form.vue'),
        meta: { title: '创建培训班', hidden: true }
      },
      {
        path: 'trainings/edit/:id',
        name: 'TrainingEdit',
        component: () => import('@/views/trainings/Form.vue'),
        meta: { title: '编辑培训班', hidden: true }
      },
      {
        path: 'trainings/detail/:id',
        name: 'TrainingDetail',
        component: () => import('@/views/trainings/Detail.vue'),
        meta: { title: '培训班详情', hidden: true }
      },
      {
        path: 'instructors',
        name: 'Instructors',
        component: () => import('@/views/instructors/Index.vue'),
        meta: { title: '讲师管理', icon: 'PeopleOutline' }
      },
      {
        path: 'students',
        name: 'Students',
        component: () => import('@/views/students/Index.vue'),
        meta: { title: '学员管理', icon: 'PersonOutline' }
      },
      {
        path: 'enrollments',
        name: 'Enrollments',
        component: () => import('@/views/enrollments/Index.vue'),
        meta: { title: '报名管理', icon: 'CreateOutline' }
      },
      {
        path: 'checkins',
        name: 'CheckIns',
        component: () => import('@/views/checkins/Index.vue'),
        meta: { title: '签到管理', icon: 'CheckmarkCircleOutline' }
      },
      {
        path: 'exams',
        name: 'Exams',
        component: () => import('@/views/exams/Index.vue'),
        meta: { title: '考试成绩', icon: 'NewspaperOutline' }
      },
      {
        path: 'certificates',
        name: 'Certificates',
        component: () => import('@/views/certificates/Index.vue'),
        meta: { title: '证书管理', icon: 'RibbonOutline' }
      },
      {
        path: 'satisfaction',
        name: 'Satisfaction',
        component: () => import('@/views/satisfaction/Index.vue'),
        meta: { title: '满意度调查', icon: 'ThumbsUpOutline' }
      },
      {
        path: 'statistics',
        name: 'Statistics',
        component: () => import('@/views/statistics/Index.vue'),
        meta: { title: '统计报表', icon: 'BarChartOutline' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  
  if (!to.meta.public && !userStore.token) {
    next('/login')
  } else if (to.path === '/login' && userStore.token) {
    next('/')
  } else {
    next()
  }
})

export default router
