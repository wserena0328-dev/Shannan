import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/utils/api'

export const useUserStore = defineStore('user', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || '')

  const isAuthenticated = computed(() => !!token.value)

  async function login(credentials) {
    const response = await api.post('/api/users/login/', credentials)
    user.value = response.data.user
    token.value = response.data.tokens.access
    localStorage.setItem('token', response.data.tokens.access)
    localStorage.setItem('refreshToken', response.data.tokens.refresh)
    return response.data
  }

  async function register(userData) {
    const response = await api.post('/api/users/register/', userData)
    user.value = response.data.user
    token.value = response.data.tokens.access
    localStorage.setItem('token', response.data.tokens.access)
    localStorage.setItem('refreshToken', response.data.tokens.refresh)
    return response.data
  }

  async function fetchUser() {
    if (!token.value) return
    const response = await api.get('/api/users/me/')
    user.value = response.data
  }

  function logout() {
    user.value = null
    token.value = ''
    localStorage.removeItem('token')
    localStorage.removeItem('refreshToken')
  }

  return {
    user,
    token,
    isAuthenticated,
    login,
    register,
    fetchUser,
    logout
  }
})
