<template>
  <div>
    <n-h2>学员管理</n-h2>
    
    <n-card>
      <n-space vertical>
        <n-space>
          <n-input v-model:value="searchForm.keyword" placeholder="搜索姓名/工号" clearable style="width: 200px;" />
          <n-select v-model:value="searchForm.department" placeholder="部门" clearable :options="departmentOptions" style="width: 150px;" />
          <n-button type="primary" @click="handleSearch">搜索</n-button>
          <n-button @click="resetSearch">重置</n-button>
          <n-button type="primary" @click="showCreateModal = true">添加学员</n-button>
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

    <n-modal v-model:show="showCreateModal" :title="isEdit ? '编辑学员' : '添加学员'" preset="card" style="width: 600px;">
      <n-form ref="formRef" :model="form" :rules="rules" label-placement="left" label-width="80">
        <n-form-item label="姓名" path="name">
          <n-input v-model:value="form.name" placeholder="请输入姓名" />
        </n-form-item>
        <n-form-item label="工号" path="employee_id">
          <n-input v-model:value="form.employee_id" placeholder="请输入工号" />
        </n-form-item>
        <n-form-item label="部门" path="department">
          <n-input v-model:value="form.department" placeholder="请输入部门" />
        </n-form-item>
        <n-form-item label="邮箱" path="email">
          <n-input v-model:value="form.email" placeholder="请输入邮箱" />
        </n-form-item>
        <n-form-item label="电话" path="phone">
          <n-input v-model:value="form.phone" placeholder="请输入电话" />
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
const searchForm = ref({ keyword: '', department: null })
const departmentOptions = ref([])

const showCreateModal = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const submitting = ref(false)
const form = ref({ name: '', employee_id: '', department: '', email: '', phone: '' })

const rules = {
  name: { required: true, message: '请输入姓名', trigger: 'blur' }
}

const columns = [
  { title: 'ID', key: 'id', width: 60 },
  { title: '姓名', key: 'name' },
  { title: '工号', key: 'employee_id' },
  { title: '部门', key: 'department' },
  { title: '邮箱', key: 'email' },
  { title: '电话', key: 'phone' },
  {
    title: '操作',
    key: 'actions',
    width: 150,
    render: (row) => h(NSpace, null, {
      default: () => [
        h(NButton, { size: 'small', onClick: () => editStudent(row) }, { default: () => '编辑' }),
        h(NButton, { size: 'small', type: 'error', onClick: () => deleteStudent(row) }, { default: () => '删除' })
      ]
    })
  }
]

const fetchData = async () => {
  loading.value = true
  try {
    const response = await api.get('/students', {
      params: { page: pagination.value.page, page_size: pagination.value.pageSize, keyword: searchForm.value.keyword || undefined, department: searchForm.value.department || undefined }
    })
    tableData.value = response.data.items
    pagination.value.itemCount = response.data.total
  } catch (error) {
    message.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

const fetchDepartments = async () => {
  try {
    const response = await api.get('/students/departments')
    departmentOptions.value = response.data.map(d => ({ label: d, value: d }))
  } catch (error) {
    console.error('获取部门列表失败')
  }
}

const handleSearch = () => { pagination.value.page = 1; fetchData() }
const resetSearch = () => { searchForm.value = { keyword: '', department: null }; handleSearch() }
const handlePageChange = (page) => { pagination.value.page = page; fetchData() }
const handlePageSizeChange = (pageSize) => { pagination.value.pageSize = pageSize; pagination.value.page = 1; fetchData() }

const editStudent = (row) => {
  isEdit.value = true
  form.value = { ...row }
  showCreateModal.value = true
}

const handleSubmit = async () => {
  try {
    await formRef.value?.validate()
    submitting.value = true
    if (isEdit.value) {
      await api.put(`/students/${form.value.id}`, form.value)
      message.success('更新成功')
    } else {
      await api.post('/students', form.value)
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

const deleteStudent = (row) => {
  dialog.warning({
    title: '确认删除',
    content: `确定要删除学员 "${row.name}" 吗？`,
    positiveText: '确定',
    negativeText: '取消',
    onPositiveClick: async () => {
      try {
        await api.delete(`/students/${row.id}`)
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
  fetchDepartments()
})
</script>
