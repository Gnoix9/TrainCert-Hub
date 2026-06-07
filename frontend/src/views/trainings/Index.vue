<template>
  <div>
    <n-h2>培训班管理</n-h2>
    
    <n-card>
      <n-space vertical>
        <n-space>
          <n-input v-model:value="searchForm.keyword" placeholder="搜索培训班名称" clearable style="width: 200px;" />
          <n-select v-model:value="searchForm.status" placeholder="状态" clearable :options="statusOptions" style="width: 150px;" />
          <n-button type="primary" @click="handleSearch">搜索</n-button>
          <n-button @click="resetSearch">重置</n-button>
          <n-button type="primary" @click="$router.push('/trainings/create')">创建培训班</n-button>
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
  </div>
</template>

<script setup>
import { ref, onMounted, h } from 'vue'
import { useRouter } from 'vue-router'
import { useMessage, useDialog, NButton, NSpace, NTag } from 'naive-ui'
import api from '@/utils/api'

const router = useRouter()
const message = useMessage()
const dialog = useDialog()

const loading = ref(false)
const tableData = ref([])
const pagination = ref({
  page: 1,
  pageSize: 10,
  itemCount: 0,
  pageSizes: [10, 20, 50]
})

const searchForm = ref({
  keyword: '',
  status: null
})

const statusOptions = [
  { label: '草稿', value: 'draft' },
  { label: '已发布', value: 'published' },
  { label: '进行中', value: 'in_progress' },
  { label: '已完成', value: 'completed' },
  { label: '已取消', value: 'cancelled' }
]

const getStatusTag = (status) => {
  const statusMap = {
    draft: { type: 'default', text: '草稿' },
    published: { type: 'success', text: '已发布' },
    in_progress: { type: 'warning', text: '进行中' },
    completed: { type: 'info', text: '已完成' },
    cancelled: { type: 'error', text: '已取消' }
  }
  const config = statusMap[status] || { type: 'default', text: status }
  return h(NTag, { type: config.type }, { default: () => config.text })
}

const columns = [
  { title: 'ID', key: 'id', width: 60 },
  { title: '培训班名称', key: 'title', ellipsis: { tooltip: true } },
  { title: '讲师', key: 'instructor_name', width: 120 },
  { title: '开始日期', key: 'start_date', width: 160 },
  { title: '结束日期', key: 'end_date', width: 160 },
  { title: '地点', key: 'location', width: 120 },
  { title: '报名人数', key: 'enrollment_count', width: 100 },
  { title: '状态', key: 'status', width: 100, render: (row) => getStatusTag(row.status) },
  {
    title: '操作',
    key: 'actions',
    width: 280,
    render: (row) => h(NSpace, null, {
      default: () => [
        h(NButton, { size: 'small', onClick: () => viewDetail(row) }, { default: () => '详情' }),
        h(NButton, { size: 'small', onClick: () => editTraining(row) }, { default: () => '编辑' }),
        row.status === 'draft' && h(NButton, { size: 'small', type: 'primary', onClick: () => publishTraining(row) }, { default: () => '发布' }),
        row.status === 'published' && h(NButton, { size: 'small', type: 'warning', onClick: () => startTraining(row) }, { default: () => '开始' }),
        row.status === 'in_progress' && h(NButton, { size: 'small', type: 'success', onClick: () => completeTraining(row) }, { default: () => '完成' }),
        h(NButton, { size: 'small', type: 'error', onClick: () => deleteTraining(row) }, { default: () => '删除' })
      ]
    })
  }
]

const fetchData = async () => {
  loading.value = true
  try {
    const response = await api.get('/trainings', {
      params: {
        page: pagination.value.page,
        page_size: pagination.value.pageSize,
        keyword: searchForm.value.keyword || undefined,
        status: searchForm.value.status || undefined
      }
    })
    tableData.value = response.data.items
    pagination.value.itemCount = response.data.total
  } catch (error) {
    message.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.value.page = 1
  fetchData()
}

const resetSearch = () => {
  searchForm.value = { keyword: '', status: null }
  handleSearch()
}

const handlePageChange = (page) => {
  pagination.value.page = page
  fetchData()
}

const handlePageSizeChange = (pageSize) => {
  pagination.value.pageSize = pageSize
  pagination.value.page = 1
  fetchData()
}

const viewDetail = (row) => {
  router.push(`/trainings/detail/${row.id}`)
}

const editTraining = (row) => {
  router.push(`/trainings/edit/${row.id}`)
}

const publishTraining = async (row) => {
  try {
    await api.post(`/trainings/${row.id}/publish`)
    message.success('发布成功')
    fetchData()
  } catch (error) {
    message.error(error.response?.data?.detail || '发布失败')
  }
}

const startTraining = async (row) => {
  try {
    await api.post(`/trainings/${row.id}/start`)
    message.success('培训已开始')
    fetchData()
  } catch (error) {
    message.error(error.response?.data?.detail || '操作失败')
  }
}

const completeTraining = async (row) => {
  try {
    await api.post(`/trainings/${row.id}/complete`)
    message.success('培训已完成')
    fetchData()
  } catch (error) {
    message.error(error.response?.data?.detail || '操作失败')
  }
}

const deleteTraining = (row) => {
  dialog.warning({
    title: '确认删除',
    content: `确定要删除培训班 "${row.title}" 吗？`,
    positiveText: '确定',
    negativeText: '取消',
    onPositiveClick: async () => {
      try {
        await api.delete(`/trainings/${row.id}`)
        message.success('删除成功')
        fetchData()
      } catch (error) {
        message.error(error.response?.data?.detail || '删除失败')
      }
    }
  })
}

onMounted(fetchData)
</script>
