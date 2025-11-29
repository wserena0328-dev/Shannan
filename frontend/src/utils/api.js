import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: process.env.VUE_APP_API_URL || 'http://localhost:8000',
  timeout: 30000
})

// 请求拦截器
api.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  response => {
    return response
  },
  async error => {
    if (error.response) {
      switch (error.response.status) {
        case 401:
          // Token过期，尝试刷新
          const refreshToken = localStorage.getItem('refreshToken')
          if (refreshToken) {
            try {
              const response = await axios.post('/api/users/token/refresh/', {
                refresh: refreshToken
              })
              localStorage.setItem('token', response.data.access)
              // 重试原请求
              error.config.headers.Authorization = `Bearer ${response.data.access}`
              return api.request(error.config)
            } catch (refreshError) {
              // 刷新失败，跳转登录
              localStorage.clear()
              window.location.href = '/login'
            }
          } else {
            window.location.href = '/login'
          }
          break
        case 403:
          ElMessage.error('无权限访问')
          break
        case 404:
          ElMessage.error('请求的资源不存在')
          break
        case 500:
          ElMessage.error('服务器错误')
          break
        default:
          ElMessage.error(error.response.data.message || '请求失败')
      }
    } else {
      ElMessage.error('网络错误')
    }
    return Promise.reject(error)
  }
)

export default api
