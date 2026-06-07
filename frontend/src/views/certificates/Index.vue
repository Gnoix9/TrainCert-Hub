<template>
  <div>
    <n-h2>证书管理</n-h2>
    
    <n-card>
      <n-space vertical>
        <n-space>
          <n-input v-model:value="searchForm.certificate_no" placeholder="证书编号" clearable style="width: 200px;" />
          <n-select v-model:value="searchForm.status" placeholder="状态" clearable :options="statusOptions" style="width: 150px;" />
          <n-button type="primary" @click="handleSearch">搜索</n-button>
          <n-button @click="resetSearch">重置</n-button>
          <n-button type="primary" @click="showBatchModal = true">批量发放</n-button>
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

    <n-modal v-model:show="showBatchModal" title="批量发放证书" preset="card" style="width: 500px;">
      <n-form :model="batchForm" label-placement="left" label-width="100">
        <n-form-item label="培训班" required>
          <n-select v-model:value="batchForm.training_id" :options="trainingOptions" placeholder="请选择培训班" />
        </n-form-item>
        <n-alert type="info">将为该培训班所有通过考试的学员自动发放证书</n-alert>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showBatchModal = false">取消</n-button>
          <n-button type="primary" :loading="submitting" @click="handleBatchSubmit">批量发放</n-button>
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
const searchForm = ref({ certificate_no: '', status: null })
const trainingOptions = ref([])

const showBatchModal = ref(false)
const submitting = ref(false)
const batchForm = ref({ training_id: null })

const statusOptions = [
  { label: '未发放', value: 'not_issued' },
  { label: '已发放', value: 'issued' },
  { label: '已吊销', value: 'revoked' }
]

const getStatusTag = (status) => {
  const map = { not_issued: 'default', issued: 'success', revoked: 'error' }
  const text = { not_issued: '未发放', issued: '已发放', revoked: '已吊销' }
  return h(NTag, { type: map[status] || 'default' }, { default: () => text[status] || status })
}

const columns = [
  { title: 'ID', key: 'id', width: 60 },
  { title: '证书编号', key: 'certificate_no' },
  { title: '培训班', key: 'training_title' },
  { title: '学员姓名', key: 'student_name' },
  { title: '发放日期', key: 'issue_date', width: 160 },
  { title: '状态', key: 'status', width: 100, render: (row) => getStatusTag(row.status) },
  {
    title: '操作',
    key: 'actions',
    width: 150,
    render: (row) => h(NSpace, null, {
      default: () => [
        row.status === 'issued' && h(NButton, { size: 'small', type: 'warning', onClick: () => revokeCertificate(row) }, { default: () => '吊销' }),
        h(NButton, { size: 'small', type: 'error', onClick: () => deleteCertificate(row) }, { default: () => '删除' })
      ]
    })
  }
]

const fetchData = async () => {
  loading.value = true
  try {
    const params = { page: pagination.value.page, page_size: pagination.value.pageSize }
    if (searchForm.value.status) params.status = searchForm.value.status
    
    const response = await api.get('/certificates', { params })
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

const handleSearch = () => { pagination.value.page = 1; fetchData() }
const resetSearch = () => { searchForm.value = { certificate_no: '', status: null }; handleSearch() }
const handlePageChange = (page) => { pagination.value.page = page; fetchData() }
const handlePageSizeChange = (pageSize) => { pagination.value.pageSize = pageSize; pagination.value.page = 1; fetchData() }

const handleBatchSubmit = async () => {
  try {
    submitting.value = true
    await api.post('/certificates/batch-issue', {
      training_id: batchForm.value.training_id
    })
    message.success('批量发放成功')
    showBatchModal.value = false
    fetchData()
  } catch (error) {
    message.error(error.response?.data?.detail || '批量发放失败')
  } finally {
    submitting.value = false
  }
}

const revokeCertificate = async (row) => {
  try {
    await api.post(`/certificates/${row.id}/revoke`)
    message.success('证书已吊销')
    fetchData()
  } catch (error) {
    message.error(error.response?.data?.detail || '吊销失败')
  }
}

const deleteCertificate = (row) => {
  dialog.warning({
    title: '确认删除',
    content: '确定要删除这张证书吗？',
    positiveText: '确定',
    negativeText: '取消',
    onPositiveClick: async () => {
      try {
        await api.delete(`/certificates/${row.id}`)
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
