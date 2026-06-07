<template>
  <div>
    <n-h2>满意度调查</n-h2>
    
    <n-card>
      <n-space vertical>
        <n-space>
          <n-select v-model:value="searchForm.training_id" placeholder="培训班" clearable :options="trainingOptions" style="width: 200px;" />
          <n-button type="primary" @click="handleSearch">搜索</n-button>
          <n-button @click="resetSearch">重置</n-button>
          <n-button type="primary" @click="showCreateModal = true">提交评价</n-button>
        </n-space>

        <n-data-table
          :columns="columns"
          :data="tableData"
          :loading="loading"
          :pagination="pagination"
          @update:page="handlePageChange"
          @update:page-size="handlePageSizeChange"
        />
      </n-space>
    </n-card>

    <n-modal v-model:show="showCreateModal" title="提交满意度评价" preset="card" style="width: 600px;">
      <n-form ref="formRef" :model="form" :rules="rules" label-placement="left" label-width="100">
        <n-form-item label="培训班" path="training_id">
          <n-select v-model:value="form.training_id" :options="trainingOptions" placeholder="请选择培训班" />
        </n-form-item>
        <n-form-item label="学员" path="student_id">
          <n-select v-model:value="form.student_id" :options="studentOptions" placeholder="请选择学员" />
        </n-form-item>
        <n-form-item label="讲师评分" path="instructor_rating">
          <n-rate v-model:value="form.instructor_rating" />
        </n-form-item>
        <n-form-item label="内容评分" path="content_rating">
          <n-rate v-model:value="form.content_rating" />
        </n-form-item>
        <n-form-item label="组织评分" path="organization_rating">
          <n-rate v-model:value="form.organization_rating" />
        </n-form-item>
        <n-form-item label="总体评分" path="overall_rating">
          <n-rate v-model:value="form.overall_rating" />
        </n-form-item>
        <n-form-item label="意见建议" path="feedback">
          <n-input v-model:value="form.feedback" type="textarea" placeholder="请输入您的意见建议" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showCreateModal = false">取消</n-button>
          <n-button type="primary" :loading="submitting" @click="handleSubmit">提交</n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<script setup>
import { ref, onMounted, h } from 'vue'
import { useMessage, NRate, NButton } from 'naive-ui'
import api from '@/utils/api'

const message = useMessage()

const loading = ref(false)
const tableData = ref([])
const pagination = ref({ page: 1, pageSize: 10, itemCount: 0 })
const searchForm = ref({ training_id: null })
const trainingOptions = ref([])
const studentOptions = ref([])

const showCreateModal = ref(false)
const formRef = ref(null)
const submitting = ref(false)
const form = ref({ training_id: null, student_id: null, instructor_rating: 5, content_rating: 5, organization_rating: 5, overall_rating: 5, feedback: '' })

const rules = {
  training_id: { required: true, type: 'number', message: '请选择培训班', trigger: 'change' },
  student_id: { required: true, type: 'number', message: '请选择学员', trigger: 'change' },
  instructor_rating: { required: true, type: 'number', message: '请评分', trigger: 'change' },
  content_rating: { required: true, type: 'number', message: '请评分', trigger: 'change' },
  organization_rating: { required: true, type: 'number', message: '请评分', trigger: 'change' },
  overall_rating: { required: true, type: 'number', message: '请评分', trigger: 'change' }
}

const columns = [
  { title: 'ID', key: 'id', width: 60 },
  { title: '培训班', key: 'training_title' },
  { title: '学员', key: 'student_name' },
  { title: '讲师评分', key: 'instructor_rating', render: (row) => h(NRate, { value: row.instructor_rating, readonly: true }) },
  { title: '内容评分', key: 'content_rating', render: (row) => h(NRate, { value: row.content_rating, readonly: true }) },
  { title: '组织评分', key: 'organization_rating', render: (row) => h(NRate, { value: row.organization_rating, readonly: true }) },
  { title: '总体评分', key: 'overall_rating', render: (row) => h(NRate, { value: row.overall_rating, readonly: true }) },
  { title: '提交时间', key: 'submitted_at', width: 160 }
]

const fetchData = async () => {
  loading.value = true
  try {
    const params = { page: pagination.value.page, page_size: pagination.value.pageSize }
    if (searchForm.value.training_id) params.training_id = searchForm.value.training_id
    
    const response = await api.get('/satisfaction', { params })
    tableData.value = response.data.items
    pagination.value.itemCount = response.data.total
  } catch (error) {
    message.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

const fetchOptions = async () => {
  try {
    const [trainingRes, studentRes] = await Promise.all([
      api.get('/trainings/options'),
      api.get('/students/options')
    ])
    trainingOptions.value = trainingRes.data.map(t => ({ label: t.title, value: t.id }))
    studentOptions.value = studentRes.data.map(s => ({ label: s.name, value: s.id }))
  } catch (error) {
    console.error('获取选项失败')
  }
}

const handleSearch = () => { pagination.value.page = 1; fetchData() }
const resetSearch = () => { searchForm.value = { training_id: null }; handleSearch() }
const handlePageChange = (page) => { pagination.value.page = page; fetchData() }
const handlePageSizeChange = (pageSize) => { pagination.value.pageSize = pageSize; pagination.value.page = 1; fetchData() }

const handleSubmit = async () => {
  try {
    await formRef.value?.validate()
    submitting.value = true
    await api.post('/satisfaction', form.value)
    message.success('评价提交成功')
    showCreateModal.value = false
    fetchData()
  } catch (error) {
    message.error(error.response?.data?.detail || '提交失败')
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  fetchData()
  fetchOptions()
})
</script>
