import axios from 'axios'

/**
 * 后端统一响应：{ code, message, data }
 * 这里不强行把业务错误转换为异常，交由调用方按需处理。
 */
export const http = axios.create({
  baseURL: '/api',
  timeout: 20_000,
})

function getToken() {
  try {
    return window?.localStorage?.getItem?.('fy_token') || ''
  } catch {
    return ''
  }
}

http.interceptors.request.use((config) => {
  // Auth：若存在 token，则自动带 Authorization 头
  const token = getToken()
  if (token) {
    config.headers = config.headers || {}
    if (!config.headers.Authorization) config.headers.Authorization = `Bearer ${token}`
  }

  return config
})

http.interceptors.response.use(
  (res) => res,
  (err) => {
    const status = err?.response?.status
    // 401/403：清理本地 token，后续由路由守卫引导登录
    if (status === 401 || status === 403) {
      try {
        window.localStorage.removeItem('fy_token')
        window.localStorage.removeItem('fy_role')
      } catch {
        // ignore
      }
    }
    return Promise.reject(err)
  }
)

