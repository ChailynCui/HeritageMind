import { defineStore } from 'pinia'
import { http } from '@/api/http'

export const useUserStore = defineStore('user', {
  state: () => ({
    userId: 1,
    token: '',
    role: 0, // 0 普通用户；1 管理员
    phone: '',
    username: '',
    gender: 0,
  }),
  actions: {
    setUserId(id) {
      const n = Number(id)
      if (!Number.isFinite(n) || n <= 0) return
      this.userId = n
      try {
        window.localStorage.setItem('fy_user_id', String(n))
      } catch {
        // ignore
      }
    },
    setAuth({ token, userInfo } = {}) {
      if (typeof token === 'string') this.token = token
      if (userInfo && typeof userInfo === 'object') {
        if (userInfo.user_id != null) this.setUserId(userInfo.user_id)
        if (userInfo.role != null) this.role = Number(userInfo.role) || 0
        if (typeof userInfo.phone === 'string') this.phone = userInfo.phone
        if (typeof userInfo.username === 'string') this.username = userInfo.username
        if (userInfo.gender != null) this.gender = Number(userInfo.gender) || 0
      }

      try {
        if (this.token) window.localStorage.setItem('fy_token', this.token)
        window.localStorage.setItem('fy_role', String(this.role))
      } catch {
        // ignore
      }
    },
    clearAuth() {
      this.token = ''
      this.role = 0
      this.phone = ''
      this.username = ''
      this.gender = 0
      try {
        window.localStorage.removeItem('fy_token')
        window.localStorage.removeItem('fy_role')
      } catch {
        // ignore
      }
    },
    initFromStorage() {
      try {
        const raw = window.localStorage.getItem('fy_user_id')
        const n = Number(raw)
        if (Number.isFinite(n) && n > 0) this.userId = n
      } catch {
        // ignore
      }

      try {
        const t = window.localStorage.getItem('fy_token')
        if (t) this.token = t
        const r = window.localStorage.getItem('fy_role')
        const rn = Number(r)
        if (Number.isFinite(rn)) this.role = rn
      } catch {
        // ignore
      }
    },
    async fetchMe() {
      if (!this.token) return null
      const { data: res } = await http.get('/auth/me')
      // ApiResponse: { code, message, data }
      if (res?.code === 200 && res?.data) {
        this.setAuth({ token: this.token, userInfo: res.data })
      }
      return res
    },
  },
})

