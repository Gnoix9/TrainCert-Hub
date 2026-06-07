<template>
  <div>
    <n-space align="center">
      <n-h2 style="margin: 0;">{{ training.title }}</n-h2>
      <n-tag :type="getStatusType(training.status)">{{ getStatusText(training.status) }}</n-tag>
    </n-space>
    
    <n-grid :x-gap="16" :y-gap="16" :cols="3" style="margin-top: 16px;">
      <n-grid-item :span="2">
        <n-card title="基本信息">
          <n-descriptions :column="2">
            <n-descriptions-item label="培训班名称">{{ training.title }}</n-descriptions-item>
            <n-descriptions-item label="讲师">{{ training.instructor?.name }}</n-descriptions-item>
            <n-descriptions-item label="开始日期">{{ formatDate(training.start_date) }}</n-descriptions-item>
            <n-descriptions-item label="结束日期">{{ formatDate(training.end_date) }}</n-descriptions-item>
            <n-descriptions-item label="培训地点">{{ training.location }}</n-descriptions-item>
            <n-descriptions-item label="最大学员数">{{ training.max_students }}</n-descriptions-item>
            <n-descriptions-item label="报名人数">{{ training.enrollment_count }}</n-descriptions-item>
            <n-descriptions-item label="状态">{{ getStatusText(training.status) }}</n-descriptions-item>
          </n-descriptions>
          <n-divider />
          <div>
            <h4>培训描述</h4>
            <p>{{ training.description || '暂无描述' }}</p>
          </div>
        </n-card>
        
        <n-card title="报名学员" style="margin-top: 16px;">
          <n-data-table :columns="enrollmentColumns" :data="enrollments" :pagination="{ pageSize: 10 }" />
        </n-card>
      </n-grid-item>
      
      <n-grid-item>
        <n-card title="操作">
          <n-space vertical>
            <n-button v-if="training.status === 'draft'" type="primary" block @click="publishTraining">发布培训</n-button>
            <n-button v-if="training.status === 'published'" type="warning" block @click="startTraining">开始培训</n-button>
            <n-button v-if="training.status === 'in_progress'" type="success" block @click="completeTraining">完成培训</n-button>
            <n-button block @click="$router.push(`/trainings/edit/${training.id}`)">编辑信息</n-button>
            <n-button block @click="$router.push('/trainings')">返回列表</n-button>
          </n-space>
        </n-card>
        
        <n-card title="统计信息" style="margin-top: 16px;">
          <n-statistic label="签到率" :value="checkinStats.attendance_rate || 0" suffix="%" />
          <n-statistic label="考试通过率" :value="examStats.pass_rate || 0" suffix="%" style="margin-top: 12px;" />
          <n-statistic label="平均满意度" :value="satisfactionStats.avg_overall_rating || 0" style="margin-top: 12px;" />
        </n-card>
      </n-grid-item>
    </n-grid>
  </div>
</template>

<script setup>
import { ref, onMounted, h } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useMessage, NTag, NButton } from 'naive-ui'
import api from '@/utils/api'

const route = useRoute()
const router = useRouter()
const message = useMessage()

const training = ref({})
const enrollments = ref([])
const checkinStats = ref({})
const examStats = ref({})
const satisfactionStats = ref({})

const statusMap = {
  draft: { type: 'default', text: '草稿' },
  published: { type: 'success', text: '已发布' },
  in_progress: { type: 'warning', text: '进行中' },
  completed: { type: 'info', text: '已完成' },
  cancelled: { type: 'error', text: '已取消' }
}

const getStatusType = (status) => statusMap[status]?.type || 'default'
const getStatusText = (status) => statusMap[status]?.text || status

const formatDate = (date) => {
  if (!date) return '-'
  return new Date(date).toLocaleString('zh-CN')
}

const enrollmentColumns = [
  { title: '学员姓名', key: 'student_name' },
  { title: '工号', key: 'student_employee_id' },
  { title: '部门', key: 'student_department' },
  { title: '状态', key: 'status', render: (row) => h(NTag, { type: getEnrollmentStatusType(row.status) }, { default: () => getEnrollmentStatusText(row.status) }) }
]

const getEnrollmentStatusType = (status) => {
  const map = { pending: 'warning', confirmed: 'success', cancelled: 'error', completed: 'info' }
  return map[status] || 'default'
}

const getEnrollmentStatusText = (status) => {
  const map = { pending: '待确认', confirmed: '已确认', cancelled: '已取消', completed: '已完成' }
  return map[status] || status
}

const fetchData = async () => {
  const id = route.params.id
  try {
    const [trainingRes, enrollmentsRes, checkinRes, examRes, satisfactionRes] = await Promise.all([
      api.get(`/trainings/${id}`),
      api.get('/enrollments', { params: { training_id: id, page_size: 100 } }),
      api.get(`/checkins/statistics/${id}`),
      api.get(`/exams/statistics/${id}`),
      api.get(`/satisfaction/statistics/${id}`)
    ])
    
    training.value = trainingRes.data
    enrollments.value = enrollmentsRes.data.items.map(item => ({
      student_name: item.student?.name,
      student_employee_id: item.student?.employee_id,
      student_department: item.student?.department,
      status: item.status
    }))
    checkinStats.value = checkinRes.data
    examStats.value = examRes.data
    satisfactionStats.value = satisfactionRes.data
  } catch (error) {
    message.error('获取数据失败')
  }
}

const publishTraining = async () => {
  try {
    await api.post(`/trainings/${training.value.id}/publish`)
    message.success('发布成功')
    fetchData()
  } catch (error) {
    message.error(error.response?.data?.detail || '发布失败')
  }
}

const startTraining = async () => {
  try {
    await api.post(`/trainings/${training.value.id}/start`)
    message.success('培训已开始')
    fetchData()
  } catch (error) {
    message.error(error.response?.data?.detail || '操作失败')
  }
}

const completeTraining = async () => {
  try {
    await api.post(`/trainings/${training.value.id}/complete`)
    message.success('培训已完成')
    fetchData()
  } catch (error) {
    message.error(error.response?.data?.detail || '操作失败')
  }
}

onMounted(fetchData)
</script>
