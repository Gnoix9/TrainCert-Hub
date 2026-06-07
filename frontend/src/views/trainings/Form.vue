<template>
  <div>
    <n-h2>{{ isEdit ? '编辑培训班' : '创建培训班' }}</n-h2>
    
    <n-card style="max-width: 800px;">
      <n-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-placement="left"
        label-width="100"
        require-mark-placement="right-hanging"
      >
        <n-form-item label="培训班名称" path="title">
          <n-input v-model:value="form.title" placeholder="请输入培训班名称" />
        </n-form-item>
        
        <n-form-item label="培训班描述" path="description">
          <n-input v-model:value="form.description" type="textarea" placeholder="请输入培训班描述" />
        </n-form-item>
        
        <n-form-item label="讲师" path="instructor_id">
          <n-select v-model:value="form.instructor_id" :options="instructorOptions" placeholder="请选择讲师" />
        </n-form-item>
        
        <n-form-item label="开始日期" path="start_date">
          <n-date-picker v-model:value="form.start_date" type="datetime" style="width: 100%;" />
        </n-form-item>
        
        <n-form-item label="结束日期" path="end_date">
          <n-date-picker v-model:value="form.end_date" type="datetime" style="width: 100%;" />
        </n-form-item>
        
        <n-form-item label="培训地点" path="location">
          <n-input v-model:value="form.location" placeholder="请输入培训地点" />
        </n-form-item>
        
        <n-form-item label="最大学员数" path="max_students">
          <n-input-number v-model:value="form.max_students" :min="1" :max="1000" style="width: 100%;" />
        </n-form-item>
        
        <n-form-item label="状态" path="status">
          <n-select v-model:value="form.status" :options="statusOptions" placeholder="请选择状态" />
        </n-form-item>
      </n-form>
      
      <template #footer>
        <n-space justify="center">
          <n-button @click="$router.back()">取消</n-button>
          <n-button type="primary" :loading="submitting" @click="handleSubmit">保存</n-button>
        </n-space>
      </template>
    </n-card>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useMessage } from 'naive-ui'
import api from '@/utils/api'

const route = useRoute()
const router = useRouter()
const message = useMessage()

const isEdit = computed(() => !!route.params.id)
const formRef = ref(null)
const submitting = ref(false)
const instructorOptions = ref([])

const form = ref({
  title: '',
  description: '',
  instructor_id: null,
  start_date: null,
  end_date: null,
  location: '',
  max_students: 30,
  status: 'draft'
})

const rules = {
  title: { required: true, message: '请输入培训班名称', trigger: 'blur' },
  instructor_id: { required: true, type: 'number', message: '请选择讲师', trigger: 'change' },
  start_date: { required: true, type: 'number', message: '请选择开始日期', trigger: 'change' },
  end_date: { required: true, type: 'number', message: '请选择结束日期', trigger: 'change' },
  max_students: { required: true, type: 'number', message: '请输入最大学员数', trigger: 'blur' }
}

const statusOptions = [
  { label: '草稿', value: 'draft' },
  { label: '已发布', value: 'published' },
  { label: '进行中', value: 'in_progress' },
  { label: '已完成', value: 'completed' },
  { label: '已取消', value: 'cancelled' }
]

const fetchInstructors = async () => {
  try {
    const response = await api.get('/instructors/options')
    instructorOptions.value = response.data.map(item => ({
      label: `${item.name} (${item.title})`,
      value: item.id
    }))
  } catch (error) {
    message.error('获取讲师列表失败')
  }
}

const fetchTraining = async () => {
  if (!isEdit.value) return
  try {
    const response = await api.get(`/trainings/${route.params.id}`)
    const data = response.data
    form.value = {
      title: data.title,
      description: data.description || '',
      instructor_id: data.instructor_id,
      start_date: new Date(data.start_date).getTime(),
      end_date: new Date(data.end_date).getTime(),
      location: data.location || '',
      max_students: data.max_students,
      status: data.status
    }
  } catch (error) {
    message.error('获取培训班信息失败')
  }
}

const handleSubmit = async () => {
  try {
    await formRef.value?.validate()
    submitting.value = true
    
    const payload = {
      ...form.value,
      start_date: new Date(form.value.start_date).toISOString(),
      end_date: new Date(form.value.end_date).toISOString()
    }
    
    if (isEdit.value) {
      await api.put(`/trainings/${route.params.id}`, payload)
      message.success('更新成功')
    } else {
      await api.post('/trainings', payload)
      message.success('创建成功')
    }
    router.push('/trainings')
  } catch (error) {
    if (error.response?.data?.detail) {
      message.error(error.response.data.detail)
    }
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  fetchInstructors()
  fetchTraining()
})
</script>
