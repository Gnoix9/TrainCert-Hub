<template>
  <div>
    <n-h2>讲师管理</n-h2>
    
    <n-card>
      <n-space vertical>
        <n-space>
          <n-input v-model:value="searchForm.keyword" placeholder="搜索讲师姓名" clearable style="width: 200px;" />
          <n-button type="primary" @click="handleSearch">搜索</n-button>
          <n-button @click="resetSearch">重置</n-button>
          <n-button type="primary" @click="showCreateModal = true">添加讲师</n-button>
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

    <!-- 创建/编辑讲师弹窗 -->
    <n-modal v-model:show="showCreateModal" :title="isEdit ? '编辑讲师' : '添加讲师'" preset="card" style="width: 600px;">
      <n-form ref="formRef" :model="form" :rules="rules" label-placement="left" label-width="80">
        <n-form-item label="姓名" path="name">
          <n-input v-model:value="form.name" placeholder="请输入姓名" />
        </n-form-item>
        <n-form-item label="职称" path="title">
          <n-input v-model:value="form.title" placeholder="请输入职称" />
        </n-form-item>
        <n-form-item label="专业领域" path="expertise">
          <n-input v-model:value="form.expertise" placeholder="请输入专业领域" />
        </n-form-item>
        <n-form-item label="邮箱" path="email">
          <n-input v-model:value="form.email" placeholder="请输入邮箱" />
        </n-form-item>
        <n-form-item label="电话" path="phone">
          <n-input v-model:value="form.phone" placeholder="请输入电话" />
        </n-form-item>
        <n-form-item label="简介" path="bio">
          <n-input v-model:value="form.bio" type="textarea" placeholder="请输入简介" />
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
import { useMessage, useDialog, NButton, NSpace } from 'naive-ui'
import api from '@/utils/api'

const message = useMessage()
const dialog = useDialog()

const loading = ref(false)
const tableData = ref([])
const pagination = ref({ page: 1, pageSize: 10, itemCount: 0 })
const searchForm = ref({ keyword: '' })

const showCreateModal = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const submitting = ref(false)
const form = ref({ name: '', title: '', expertise: '', email: '', phone: '', bio: '' })

const rules = {
  name: { required: true, message: '请输入姓名', trigger: 'blur' },
  email: { required: true, message: '请输入邮箱', trigger: 'blur' }
}

const columns = [
  { title: 'ID', key: 'id', width: 60 },
  { title: '姓名', key: 'name' },
  { title: '职称', key: 'title' },
  { title: '专业领域', key: 'expertise', ellipsis: { tooltip: true } },
  { title: '邮箱', key: 'email' },
  { title: '电话', key: 'phone' },
  {
    title: '操作',
    key: 'actions',
    width: 150,
    render: (row) => h(NSpace, null, {
      default: () => [
        h(NButton, { size: 'small', onClick: () => editInstructor(row) }, { default: () => '编辑' }),
        h(NButton, { size: 'small', type: 'error', onClick: () => deleteInstructor(row) }, { default: () => '删除' })
      ]
    })
  }
]

const fetchData = async () => {
  loading.value = true
  try {
    const response = await api.get('/instructors', {
      params: { page: pagination.value.page, page_size: pagination.value.pageSize, keyword: searchForm.value.keyword || undefined }
    })
    tableData.value = response.data.items
    pagination.value.itemCount = response.data.total
  } catch (error) {
    message.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => { pagination.value.page = 1; fetchData() }
const resetSearch = () => { searchForm.value.keyword = ''; handleSearch() }
const handlePageChange = (page) => { pagination.value.page = page; fetchData() }
const handlePageSizeChange = (pageSize) => { pagination.value.pageSize = pageSize; pagination.value.page = 1; fetchData() }

const editInstructor = (row) => {
  isEdit.value = true
  form.value = { ...row }
  showCreateModal.value = true
}

const handleSubmit = async () => {
  try {
    await formRef.value?.validate()
    submitting.value = true
    if (isEdit.value) {
      await api.put(`/instructors/${form.value.id}`, form.value)
      message.success('更新成功')
    } else {
      await api.post('/instructors', form.value)
      message.success('创建成功')
    }
    showCreateModal.value = false
    fetchData()
  } catch (error) {
    message.error(error.response?.data?.detail || '操作失败')
  } finally {
    submitting.value = false
  }
}

const deleteInstructor = (row) => {
  dialog.warning({
    title: '确认删除',
    content: `确定要删除讲师 "${row.name}" 吗？`,
    positiveText: '确定',
    negativeText: '取消',
    onPositiveClick: async () => {
      try {
        await api.delete(`/instructors/${row.id}`)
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
