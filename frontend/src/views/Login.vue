<template>
  <div class="login-container">
    <n-card class="login-card" title="培训签到与证书发放系统">
      <n-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-placement="left"
        label-width="auto"
        require-mark-placement="right-hanging"
      >
        <n-form-item label="用户名" path="username">
          <n-input v-model:value="form.username" placeholder="请输入用户名" />
        </n-form-item>
        <n-form-item label="密码" path="password">
          <n-input
            v-model:value="form.password"
            type="password"
            placeholder="请输入密码"
            @keyup.enter="handleLogin"
          />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-button type="primary" block :loading="loading" @click="handleLogin">
          登录
        </n-button>
      </template>
    </n-card>
    <div class="login-tips">
      <n-alert type="info" :show-icon="false">
        <p>测试账号：</p>
        <p>管理员：admin / admin123</p>
        <p>讲师：instructor1 / 123456</p>
        <p>学员：student1 / 123456</p>
      </n-alert>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useMessage } from 'naive-ui'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const message = useMessage()
const userStore = useUserStore()

const formRef = ref(null)
const loading = ref(false)

const form = ref({
  username: '',
  password: ''
})

const rules = {
  username: { required: true, message: '请输入用户名', trigger: 'blur' },
  password: { required: true, message: '请输入密码', trigger: 'blur' }
}

const handleLogin = async () => {
  try {
    await formRef.value?.validate()
    loading.value = true
    
    const params = new URLSearchParams()
    params.append('username', form.value.username)
    params.append('password', form.value.password)
    
    await userStore.login(params)
    message.success('登录成功')
    router.push('/')
  } catch (error) {
    if (error.response?.data?.detail) {
      message.error(error.response.data.detail)
    } else if (error.message) {
      message.error(error.message)
    }
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.login-card {
  width: 100%;
  max-width: 400px;
}

.login-tips {
  margin-top: 20px;
  width: 100%;
  max-width: 400px;
}
</style>
