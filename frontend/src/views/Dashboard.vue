<template>
  <div class="dashboard">
    <n-h2>仪表盘</n-h2>
    
    <n-grid :x-gap="16" :y-gap="16" :cols="4">
      <n-grid-item>
        <n-card>
          <n-statistic label="总培训班数" :value="stats.training_stats?.total_trainings || 0">
            <template #prefix>
              <n-icon :component="SchoolOutline" />
            </template>
          </n-statistic>
        </n-card>
      </n-grid-item>
      <n-grid-item>
        <n-card>
          <n-statistic label="总学员数" :value="stats.training_stats?.total_students || 0">
            <template #prefix>
              <n-icon :component="PeopleOutline" />
            </template>
          </n-statistic>
        </n-card>
      </n-grid-item>
      <n-grid-item>
        <n-card>
          <n-statistic label="总讲师数" :value="stats.training_stats?.total_instructors || 0">
            <template #prefix>
              <n-icon :component="PersonOutline" />
            </template>
          </n-statistic>
        </n-card>
      </n-grid-item>
      <n-grid-item>
        <n-card>
          <n-statistic label="总报名数" :value="stats.enrollment_stats?.total_enrollments || 0">
            <template #prefix>
              <n-icon :component="CreateOutline" />
            </template>
          </n-statistic>
        </n-card>
      </n-grid-item>
    </n-grid>

    <n-grid :x-gap="16" :y-gap="16" :cols="4" style="margin-top: 16px;">
      <n-grid-item>
        <n-card>
          <n-statistic label="出勤率" :value="stats.checkin_stats?.attendance_rate || 0" suffix="%">
            <template #prefix>
              <n-icon :component="CheckmarkCircleOutline" />
            </template>
          </n-statistic>
        </n-card>
      </n-grid-item>
      <n-grid-item>
        <n-card>
          <n-statistic label="考试通过率" :value="stats.exam_stats?.pass_rate || 0" suffix="%">
            <template #prefix>
              <n-icon :component="NewspaperOutline" />
            </template>
          </n-statistic>
        </n-card>
      </n-grid-item>
      <n-grid-item>
        <n-card>
          <n-statistic label="平均分数" :value="stats.exam_stats?.average_score || 0">
            <template #prefix>
              <n-icon :component="TrendingUpOutline" />
            </template>
          </n-statistic>
        </n-card>
      </n-grid-item>
      <n-grid-item>
        <n-card>
          <n-statistic label="平均满意度" :value="stats.satisfaction_stats?.avg_overall_rating || 0">
            <template #prefix>
              <n-icon :component="ThumbsUpOutline" />
            </template>
          </n-statistic>
        </n-card>
      </n-grid-item>
    </n-grid>

    <n-grid :x-gap="16" :y-gap="16" :cols="2" style="margin-top: 16px;">
      <n-grid-item>
        <n-card title="培训班状态分布">
          <n-space vertical>
            <n-progress type="line" :percentage="getTrainingPercentage('completed')" status="success" :height="24">
              <span>已完成: {{ stats.training_stats?.completed_trainings || 0 }}</span>
            </n-progress>
            <n-progress type="line" :percentage="getTrainingPercentage('in_progress')" status="warning" :height="24">
              <span>进行中: {{ stats.training_stats?.active_trainings || 0 }}</span>
            </n-progress>
            <n-progress type="line" :percentage="getTrainingPercentage('draft')" :height="24">
              <span>草稿/其他: {{ (stats.training_stats?.total_trainings || 0) - (stats.training_stats?.completed_trainings || 0) - (stats.training_stats?.active_trainings || 0) }}</span>
            </n-progress>
          </n-space>
        </n-card>
      </n-grid-item>
      <n-grid-item>
        <n-card title="签到状态分布">
          <n-space vertical>
            <n-progress type="line" :percentage="getCheckinPercentage('present')" status="success" :height="24">
              <span>正常出勤: {{ stats.checkin_stats?.present_count || 0 }}</span>
            </n-progress>
            <n-progress type="line" :percentage="getCheckinPercentage('late')" status="warning" :height="24">
              <span>迟到: {{ stats.checkin_stats?.late_count || 0 }}</span>
            </n-progress>
            <n-progress type="line" :percentage="getCheckinPercentage('absent')" status="error" :height="24">
              <span>缺席: {{ stats.checkin_stats?.absent_count || 0 }}</span>
            </n-progress>
          </n-space>
        </n-card>
      </n-grid-item>
    </n-grid>

    <n-card title="快捷操作" style="margin-top: 16px;">
      <n-space>
        <n-button type="primary" @click="$router.push('/trainings/create')">
          创建培训班
        </n-button>
        <n-button @click="$router.push('/enrollments')">
          查看报名
        </n-button>
        <n-button @click="$router.push('/checkins')">
          签到管理
        </n-button>
        <n-button @click="$router.push('/certificates')">
          证书管理
        </n-button>
      </n-space>
    </n-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/utils/api'
import {
  SchoolOutline,
  PeopleOutline,
  PersonOutline,
  CreateOutline,
  CheckmarkCircleOutline,
  NewspaperOutline,
  TrendingUpOutline,
  ThumbsUpOutline
} from '@vicons/ionicons5'

const stats = ref({})

const fetchStats = async () => {
  try {
    const response = await api.get('/statistics/dashboard')
    stats.value = response.data
  } catch (error) {
    console.error('获取统计数据失败:', error)
  }
}

const getTrainingPercentage = (type) => {
  const total = stats.value.training_stats?.total_trainings || 0
  if (total === 0) return 0
  
  if (type === 'completed') {
    return Math.round((stats.value.training_stats?.completed_trainings || 0) / total * 100)
  } else if (type === 'in_progress') {
    return Math.round((stats.value.training_stats?.active_trainings || 0) / total * 100)
  } else {
    const others = total - (stats.value.training_stats?.completed_trainings || 0) - (stats.value.training_stats?.active_trainings || 0)
    return Math.round(others / total * 100)
  }
}

const getCheckinPercentage = (type) => {
  const total = stats.value.checkin_stats?.total_checkins || 0
  if (total === 0) return 0
  
  if (type === 'present') {
    return Math.round((stats.value.checkin_stats?.present_count || 0) / total * 100)
  } else if (type === 'late') {
    return Math.round((stats.value.checkin_stats?.late_count || 0) / total * 100)
  } else {
    return Math.round((stats.value.checkin_stats?.absent_count || 0) / total * 100)
  }
}

onMounted(() => {
  fetchStats()
})
</script>

<style scoped>
.dashboard {
  padding: 0;
}

:deep(.n-statistic__value) {
  font-size: 32px;
  font-weight: bold;
}
</style>
