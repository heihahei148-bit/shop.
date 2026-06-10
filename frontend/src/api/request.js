/**
 * HTTP 请求封装模块
 * 
 * 使用 axios 封装统一的请求处理，包含请求拦截器和响应拦截器。
 * 自动添加 Token、处理响应格式、统一错误处理。
 */
import axios from 'axios'
import { ElMessage } from 'element-plus'

/**
 * 创建 axios 实例
 * 
 * @type {axios.AxiosInstance}
 */
const request = axios.create({
  // 从环境变量读取 API 基础地址
  baseURL: import.meta.env.VITE_API_BASE_URL,
  // 请求超时时间（10秒）
  timeout: 10000,
})

/**
 * 请求拦截器
 * 
 * 在发送请求之前做一些处理：
 * - 自动添加 Authorization 请求头（携带 JWT Token）
 */
request.interceptors.request.use(
  (config) => {
    // 从 localStorage 获取 Token
    const token = localStorage.getItem('token')

    // 如果存在 Token，添加到请求头
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }

    return config
  },
  (error) => {
    // 请求错误处理
    return Promise.reject(error)
  },
)

/**
 * 响应拦截器
 * 
 * 在收到响应之后做一些处理：
 * - 统一处理响应格式
 * - 处理登录过期（401）
 * - 统一错误提示
 */
request.interceptors.response.use(
  (response) => {
    const res = response.data

    // 如果响应码不为 0，表示业务错误
    if (res.code !== 0) {
      // 显示错误提示
      ElMessage.error(res.message || '请求失败')

      // 如果是 401，表示登录过期，需要重新登录
      if (res.code === 401) {
        // 清除本地存储的 Token 和角色信息
        localStorage.removeItem('token')
        localStorage.removeItem('role')
        // 触发登录过期事件，通知页面进行跳转
        window.dispatchEvent(new Event('auth-expired'))
      }

      return Promise.reject(res)
    }

    // 成功响应，返回数据
    return res
  },
  (error) => {
    // HTTP 状态码错误处理
    if (error.response?.status === 401) {
      // 401 未授权，清除登录信息
      localStorage.removeItem('token')
      localStorage.removeItem('role')
      window.dispatchEvent(new Event('auth-expired'))
    }

    // 显示错误提示
    ElMessage.error(error.response?.data?.message || '网络异常')
    return Promise.reject(error)
  },
)

export default request
