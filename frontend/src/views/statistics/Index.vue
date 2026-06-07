<template>
  <div>
    <n-h2>统计报表</n-h2>
    
    <n-grid :x-gap="16" :y-gap="16" :cols="2">
      <n-grid-item>
        <n-card title="培训班统计">
          <n-descriptions :column="2" bordered>
            <n-descriptions-item label="总培训班数">{{ stats.training_stats?.total_trainings || 0 }}</n-descriptions-item>
            <n-descriptions-item label="进行中">{{ stats.training_stats?.active_trainings || 0 }}</n-descriptions-item>
            <n-descriptions-item label="已完成">{{ stats.training_stats?.completed_trainings || 0 }}</n-descriptions-item>
            <n-descriptions-item label="总学员数">{{ stats.training_stats?.total_students || 0 }}</n-descriptions-item>
            <n-descriptions-item label="总讲师数">{{ stats.training_stats?.total_instructors || 0 }}</n-descriptions-item>
          </n-descriptions>
        </n-card>
      </n-grid-item>
      
      <n-grid-item>
        <n-card title="报名统计">
          <n-descriptions :column="2" bordered>
            <n-descriptions-item label="总报名数">{{ stats.enrollment_stats?.total_enrollments || 0 }}</n-descriptions-item>
            <n-descriptions-item label="已确认">{{ stats.enrollment_stats?.confirmed_enrollments || 0 }}</n-descriptions-item>
            <n-descriptions-item label="完成率">{{ stats.enrollment_stats?.completion_rate || 0 }}%</n-descriptions-item>
          </n-descriptions>
        </n-card>
      </n-grid-item>
      
      <n-grid-item>
        <n-card title="签到统计">
          <n-descriptions :column="2" bordered>
            <n-descriptions-item label="总签到数">{{ stats.checkin_stats?.total_checkins || 0 }}</n-descriptions-item>
            <n-descriptions-item label="正常出勤">{{ stats.checkin_stats?.present_count || 0 }}</n-descriptions-item>
            <n-descriptions-item label="缺席">{{ stats.checkin_stats?.absent_count || 0 }}</n-descriptions-item>
            <n-descriptions-item label="迟到">{{ stats.checkin_stats?.late_count || 0 }}</n-descriptions-item>
            <n-descriptions-item label="出勤率">{{ stats.checkin_stats?.attendance_rate || 0 }}%</n-descriptions-item>
          </n-descriptions>
        </n-card>
      </n-grid-item>
      
      <n-grid-item>
        <n-card title="考试统计">
          <n-descriptions :column="2" bordered>
            <n-descriptions-item label="总考试数">{{ stats.exam_stats?.total_exams || 0 }}</n-descriptions-item>
            <n-descriptions-item label="通过">{{ stats.exam_stats?.passed_count || 0 }}</n-descriptions-item>
            <n-descriptions-item label="未通过">{{ stats.exam_stats?.failed_count || 0 }}</n-descriptions-item>
            <n-descriptions-item label="通过率">{{ stats.exam_stats?.pass_rate || 0 }}%</n-descriptions-item>
            <n-descriptions-item label="平均分">{{ stats.exam_stats?.average_score || 0 }}</n-descriptions-item>
          </n-descriptions>
        </n-card>
      </n-grid-item>
    </n-grid>

    <n-card title="满意度统计" style="margin-top: 16px;">
      <n-grid :x-gap="16" :y-gap="16" :cols="5">
        <n-grid-item>
          <n-statistic label="总评价数" :value="stats.satisfaction_stats?.total_surveys || 0" />
        </n-grid-item>
        <n-grid-item>
          <n-statistic label="讲师评分" :value="stats.satisfaction_stats?.avg_instructor_rating || 0" />
        </n-grid-item>
        <n-grid-item>
          <n-statistic label="内容评分" :value="stats.satisfaction_stats?.avg_content_rating || 0" />
        </n-grid-item>
        <n-grid-item>
          <n-statistic label="组织评分" :value="stats.satisfaction_stats?.avg_organization_rating || 0" />
        </n-grid-item>
        <n-grid-item>
          <n-statistic label="总体评分" :value="stats.satisfaction_stats?.avg_overall_rating || 0" />
        </n-grid-item>
      </n-grid>
    </n-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useMessage } from 'naive-ui'
import api from '@/utils/api'

const message = useMessage()
const stats = ref({})

const fetchStats = async () => {
  try {
    const response = await api.get('/statistics/dashboard')
    stats.value = response.data
  } catch (error) {
    message.error('获取统计数据失败')
  }
}

onMounted(fetchStats)
</script>
