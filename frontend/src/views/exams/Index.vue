<template>
  <div>
    <n-h2>考试成绩</n-h2>
    
    <n-card>
      <n-space vertical>
        <n-space>
          <n-select v-model:value="searchForm.training_id" placeholder="培训班" clearable :options="trainingOptions" style="width: 200px;" />
          <n-select v-model:value="searchForm.passed" placeholder="是否通过" clearable :options="[{label: '通过', value: true}, {label: '未通过', value: false}]" style="width: 150px;" />
          <n-button type="primary" @click="handleSearch">搜索</n-button>
          <n-button @click="resetSearch">重置</n-button>
          <n-button type="primary" @click="showBatchModal = true">批量录入</n-button>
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

    <n-modal v-model:show="showBatchModal" title="批量录入成绩" preset="card" style="width: 800px;">
      <n-form :model="batchForm" label-placement="left" label-width="100">
        <n-form-item label="培训班" required>
          <n-select v-model:value="batchForm.training_id" :options="trainingOptions" placeholder="请选择培训班" />
        </n-form-item>
        <n-form-item label="及格分数">
          <n-input-number v-model:value="batchForm.pass_score" :min="0" :max="100" style="width: 150px;" />
        </n-form-item>
      </n-form>
      <n-data-table :columns="scoreColumns" :data="scoreData" :pagination="false" max-height="400px" />
      <template #footer>
        <n-space justify="end">
          <n-button @click="showBatchModal = false">取消</n-button>
          <n-button type="primary" :loading="submitting" @click="handleBatchSubmit">保存成绩</n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<script setup>
import { ref, onMounted, h, watch } from 'vue'
import { useMessage, NTag, NInputNumber } from 'naive-ui'
import api from '@/utils/api'

const message = useMessage()

const loading = ref(false)
const tableData = ref([])
const pagination = ref({ page: 1, pageSize: 10, itemCount: 0 })
const searchForm = ref({ training_id: null, passed: null })
const trainingOptions = ref([])

const showBatchModal = ref(false)
const submitting = ref(false)
const batchForm = ref({ training_id: null, pass_score: 60 })
const scoreData = ref([])

const getPassTag = (passed) => h(NTag, { type: passed ? 'success' : 'error' }, { default: () => passed ? '通过' : '未通过' })

const columns = [
  { title: 'ID', key: 'id', width: 60 },
  { title: '培训班', key: 'training_title' },
  { title: '学员姓名', key: 'student_name' },
  { title: '考试日期', key: 'exam_date', width: 160 },
  { title: '分数', key: 'score', width: 100 },
  { title: '满分', key: 'max_score', width: 100 },
  { title: '及格分', key: 'pass_score', width: 100 },
  { title: '状态', key: 'passed', width: 100, render: (row) => getPassTag(row.passed) }
]

const scoreColumns = [
  { title: '学员', key: 'student_name', width: 150 },
  { title: '分数', key: 'score', width: 150, render: (row, index) => h(NInputNumber, { value: row.score, min: 0, max: 100, onUpdateValue: (v) => scoreData.value[index].score = v }) }
]

const fetchData = async () => {
  loading.value = true
  try {
    const params = { page: pagination.value.page, page_size: pagination.value.pageSize }
    if (searchForm.value.training_id) params.training_id = searchForm.value.training_id
    if (searchForm.value.passed !== null) params.passed = searchForm.value.passed
    
    const response = await api.get('/exams', { params })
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
    const response = await api.get('/trainings/options')
    trainingOptions.value = response.data.map(t => ({ label: t.title, value: t.id }))
  } catch (error) {
    console.error('获取选项失败')
  }
}

const fetchEnrollments = async (trainingId) => {
  if (!trainingId) return
  try {
    const response = await api.get('/enrollments', { params: { training_id: trainingId, status: 'confirmed', page_size: 100 } })
    scoreData.value = response.data.items.map(item => ({
      student_id: item.student_id,
      student_name: item.student?.name,
      score: null
    }))
  } catch (error) {
    console.error('获取学员列表失败')
  }
}

watch(() => batchForm.value.training_id, fetchEnrollments)

const handleSearch = () => { pagination.value.page = 1; fetchData() }
const resetSearch = () => { searchForm.value = { training_id: null, passed: null }; handleSearch() }
const handlePageChange = (page) => { pagination.value.page = page; fetchData() }
const handlePageSizeChange = (pageSize) => { pagination.value.pageSize = pageSize; pagination.value.page = 1; fetchData() }

const handleBatchSubmit = async () => {
  try {
    submitting.value = true
    const exams = scoreData.value.filter(s => s.score !== null).map(s => ({
      student_id: s.student_id,
      score: s.score,
      pass_score: batchForm.value.pass_score
    }))
    
    await api.post('/exams/batch', { training_id: batchForm.value.training_id, exams })
    message.success('成绩录入成功')
    showBatchModal.value = false
    fetchData()
  } catch (error) {
    message.error(error.response?.data?.detail || '录入失败')
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  fetchData()
  fetchOptions()
})
</script>
