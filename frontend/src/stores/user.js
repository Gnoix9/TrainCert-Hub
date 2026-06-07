import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/utils/api'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(JSON.parse(localStorage.getItem('userInfo') || 'null'))

  const isLoggedIn = computed(() => !!token.value)
  const username = computed(() => userInfo.value?.full_name || userInfo.value?.username || '')
  const role = computed(() => userInfo.value?.role || '')

  const setToken = (newToken) => {
    token.value = newToken
    localStorage.setItem('token', newToken)
  }

  const setUserInfo = (info) => {
    userInfo.value = info
    localStorage.setItem('userInfo', JSON.stringify(info))
  }

  const login = async (credentials) => {
    const response = await api.post('/auth/login', credentials)
    const { access_token, user } = response.data
    setToken(access_token)
    setUserInfo(user)
    return user
  }

  const logout = () => {
    token.value = ''
    userInfo.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('userInfo')
  }

  const fetchUserInfo = async () => {
    try {
      const response = await api.get('/auth/me')
      setUserInfo(response.data)
      return response.data
    } catch (error) {
      logout()
      throw error
    }
  }

  return {
    token,
    userInfo,
    isLoggedIn,
    username,
    role,
    login,
    logout,
    fetchUserInfo,
    setToken,
    setUserInfo
  }
})
