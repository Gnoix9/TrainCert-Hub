<template>
  <div>
    <n-h2>报名管理</n-h2>
    
    <n-card>
      <n-space vertical>
        <n-space>
          <n-select v-model:value="searchForm.training_id" placeholder="培训班" clearable :options="trainingOptions" style="width: 200px;" />
          <n-select v-model:value="searchForm.status" placeholder="状态" clearable :options="statusOptions" style="width: 150px;" />
          <n-button type="primary" @click="handleSearch">搜索</n-button>
          <n-button @click="resetSearch">重置</n-button>
          <n-button type="primary" @click="showCreateModal = true">新增报名</n-button>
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

    <n-modal v-model:show="showCreateModal" title="新增报名" preset="card" style="width: 500px;">
      <n-form ref="formRef" :model="form" :rules="rules" label-placement="left" label-width="80">
        <n-form-item label="培训班" path="training_id">
          <n-select v-model:value="form.training_id" :options="trainingOptions" placeholder="请选择培训班" />
        </n-form-item>
        <n-form-item label="学员" path="student_id">
          <n-select v-model:value="form.student_id" :options="studentOptions" placeholder="请选择学员" />
        </n-form-item>
        <n-form-item label="备注" path="notes">
          <n-input v-model:value="form.notes" type="textarea" placeholder="请输入备注" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showCreateModal = false">取消</n-button>
          <n-button type="primary" :loading="submitting" @click="handleSubmit">保存</n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<script setup>
import { ref, onMounted, h } from 'vue'
import { useMessage, useDialog, NButton, NSpace, NTag } from 'naive-ui'
import api from '@/utils/api'

const message = useMessage()
const dialog = useDialog()

const loading = ref(false)
const tableData = ref([])
const pagination = ref({ page: 1, pageSize: 10, itemCount: 0 })
const searchForm = ref({ training_id: null, status: null })
const trainingOptions = ref([])
const studentOptions = ref([])

const showCreateModal = ref(false)
const formRef = ref(null)
const submitting = ref(false)
const form = ref({ training_id: null, student_id: null, notes: '' })

const rules = {
  training_id: { required: true, type: 'number', message: '请选择培训班', trigger: 'change' },
  student_id: { required: true, type: 'number', message: '请选择学员', trigger: 'change' }
}

const statusOptions = [
  { label: '待确认', value: 'pending' },
  { label: '已确认', value: 'confirmed' },
  { label: '已取消', value: 'cancelled' },
  { label: '已完成', value: 'completed' }
]

const getStatusTag = (status) => {
  const map = { pending: 'warning', confirmed: 'success', cancelled: 'error', completed: 'info' }
  const text = { pending: '待确认', confirmed: '已确认', cancelled: '已取消', completed: '已完成' }
  return h(NTag, { type: map[status] || 'default' }, { default: () => text[status] || status })
}

const columns = [
  { title: 'ID', key: 'id', width: 60 },
  { title: '培训班', key: 'training_title', ellipsis: { tooltip: true } },
  { title: '学员姓名', key: 'student_name' },
  { title: '工号', key: 'student_employee_id' },
  { title: '部门', key: 'student_department' },
  { title: '报名时间', key: 'enrolled_at', width: 160 },
  { title: '状态', key: 'status', width: 100, render: (row) => getStatusTag(row.status) },
  {
    title: '操作',
    key: 'actions',
    width: 200,
    render: (row) => h(NSpace, null, {
      default: () => [
        row.status === 'pending' && h(NButton, { size: 'small', type: 'primary', onClick: () => confirmEnrollment(row) }, { default: () => '确认' }),
        row.status !== 'completed' && row.status !== 'cancelled' && h(NButton, { size: 'small', type: 'warning', onClick: () => cancelEnrollment(row) }, { default: () => '取消' }),
        h(NButton, { size: 'small', type: 'error', onClick: () => deleteEnrollment(row) }, { default: () => '删除' })
      ]
    })
  }
]

const fetchData = async () => {
  loading.value = true
  try {
    const response = await api.get('/enrollments', {
      params: { page: pagination.value.page, page_size: pagination.value.pageSize, training_id: searchForm.value.training_id || undefined, status: searchForm.value.status || undefined }
    })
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
    studentOptions.value = studentRes.data.map(s => ({ label: `${s.name} (${s.department})`, value: s.id }))
  } catch (error) {
    console.error('获取选项失败')
  }
}

const handleSearch = () => { pagination.value.page = 1; fetchData() }
const resetSearch = () => { searchForm.value = { training_id: null, status: null }; handleSearch() }
const handlePageChange = (page) => { pagination.value.page = page; fetchData() }
const handlePageSizeChange = (pageSize) => { pagination.value.pageSize = pageSize; pagination.value.page = 1; fetchData() }

const handleSubmit = async () => {
  try {
    await formRef.value?.validate()
    submitting.value = true
    await api.post('/enrollments', form.value)
    message.success('报名成功')
    showCreateModal.value = false
    fetchData()
  } catch (error) {
    message.error(error.response?.data?.detail || '报名失败')
  } finally {
    submitting.value = false
  }
}

const confirmEnrollment = async (row) => {
  try {
    await api.post(`/enrollments/${row.id}/confirm`)
    message.success('确认成功')
    fetchData()
  } catch (error) {
    message.error(error.response?.data?.detail || '确认失败')
  }
}

const cancelEnrollment = async (row) => {
  try {
    await api.post(`/enrollments/${row.id}/cancel`)
    message.success('取消成功')
    fetchData()
  } catch (error) {
    message.error(error.response?.data?.detail || '取消失败')
  }
}

const deleteEnrollment = (row) => {
  dialog.warning({
    title: '确认删除',
    content: '确定要删除这条报名记录吗？',
    positiveText: '确定',
    negativeText: '取消',
    onPositiveClick: async () => {
      try {
        await api.delete(`/enrollments/${row.id}`)
        message.success('删除成功')
        fetchData()
      } catch (error) {
        message.error(error.response?.data?.detail || '删除失败')
      }
    }
  })
}

onMounted(() => {
  fetchData()
  fetchOptions()
})
</script>
