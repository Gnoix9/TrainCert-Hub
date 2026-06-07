<template>
  <div>
    <n-h2>签到管理</n-h2>
    
    <n-card>
      <n-space vertical>
        <n-space>
          <n-select v-model:value="searchForm.training_id" placeholder="培训班" clearable :options="trainingOptions" style="width: 200px;" />
          <n-date-picker v-model:value="searchForm.check_date" type="date" placeholder="签到日期" style="width: 150px;" />
          <n-select v-model:value="searchForm.status" placeholder="状态" clearable :options="statusOptions" style="width: 150px;" />
          <n-button type="primary" @click="handleSearch">搜索</n-button>
          <n-button @click="resetSearch">重置</n-button>
          <n-button type="primary" @click="showBatchModal = true">批量签到</n-button>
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

    <n-modal v-model:show="showBatchModal" title="批量签到" preset="card" style="width: 600px;">
      <n-form :model="batchForm" label-placement="left" label-width="100">
        <n-form-item label="培训班" required>
          <n-select v-model:value="batchForm.training_id" :options="trainingOptions" placeholder="请选择培训班" />
        </n-form-item>
        <n-form-item label="签到日期" required>
          <n-date-picker v-model:value="batchForm.check_date" type="date" style="width: 100%;" />
        </n-form-item>
        <n-form-item label="签到状态" required>
          <n-select v-model:value="batchForm.status" :options="statusOptions" />
        </n-form-item>
        <n-form-item label="选择学员" required>
          <n-transfer v-model:value="batchForm.student_ids" :options="studentOptions" source-title="未签到" target-title="已选择" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showBatchModal = false">取消</n-button>
          <n-button type="primary" :loading="submitting" @click="handleBatchSubmit">批量签到</n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<script setup>
import { ref, onMounted, h } from 'vue'
import { useMessage, NTag } from 'naive-ui'
import api from '@/utils/api'
import { format } from 'date-fns'

const message = useMessage()

const loading = ref(false)
const tableData = ref([])
const pagination = ref({ page: 1, pageSize: 10, itemCount: 0 })
const searchForm = ref({ training_id: null, check_date: null, status: null })
const trainingOptions = ref([])
const studentOptions = ref([])

const showBatchModal = ref(false)
const submitting = ref(false)
const batchForm = ref({ training_id: null, check_date: null, status: 'present', student_ids: [] })

const statusOptions = [
  { label: '已签到', value: 'present' },
  { label: '缺席', value: 'absent' },
  { label: '迟到', value: 'late' },
  { label: '请假', value: 'leave' }
]

const getStatusTag = (status) => {
  const map = { present: 'success', absent: 'error', late: 'warning', leave: 'default' }
  const text = { present: '已签到', absent: '缺席', late: '迟到', leave: '请假' }
  return h(NTag, { type: map[status] || 'default' }, { default: () => text[status] || status })
}

const columns = [
  { title: 'ID', key: 'id', width: 60 },
  { title: '培训班', key: 'training_title' },
  { title: '学员姓名', key: 'student_name' },
  { title: '签到日期', key: 'check_in_date', width: 160 },
  { title: '签到时间', key: 'check_in_time', width: 160 },
  { title: '状态', key: 'status', width: 100, render: (row) => getStatusTag(row.status) },
  { title: '备注', key: 'notes', ellipsis: { tooltip: true } }
]

const fetchData = async () => {
  loading.value = true
  try {
    const params = { page: pagination.value.page, page_size: pagination.value.pageSize }
    if (searchForm.value.training_id) params.training_id = searchForm.value.training_id
    if (searchForm.value.status) params.status = searchForm.value.status
    if (searchForm.value.check_date) params.check_date = format(new Date(searchForm.value.check_date), 'yyyy-MM-dd')
    
    const response = await api.get('/checkins', { params })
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
const resetSearch = () => { searchForm.value = { training_id: null, check_date: null, status: null }; handleSearch() }
const handlePageChange = (page) => { pagination.value.page = page; fetchData() }
const handlePageSizeChange = (pageSize) => { pagination.value.pageSize = pageSize; pagination.value.page = 1; fetchData() }

const handleBatchSubmit = async () => {
  try {
    submitting.value = true
    await api.post('/checkins/batch', {
      training_id: batchForm.value.training_id,
      student_ids: batchForm.value.student_ids,
      check_in_date: format(new Date(batchForm.value.check_date), 'yyyy-MM-dd'),
      status: batchForm.value.status
    })
    message.success('批量签到成功')
    showBatchModal.value = false
    fetchData()
  } catch (error) {
    message.error(error.response?.data?.detail || '批量签到失败')
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  fetchData()
  fetchOptions()
})
</script>
