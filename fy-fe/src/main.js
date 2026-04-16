import './assets/main.css'

import { createApp } from 'vue'
import App from './App.vue'

import { createPinia } from 'pinia'
import { router } from '@/router'
import { useUserStore } from '@/stores/user'

const app = createApp(App)
const pinia = createPinia()
app.use(pinia)
app.use(router)

// 初始化默认 user_id（满足“前端传 user_id”的约束）
const userStore = useUserStore(pinia)
userStore.initFromStorage()
// 若存在 token，尝试拉取 /auth/me 同步 role 与用户信息（失败则由 http 拦截器清 token）
userStore.fetchMe().catch(() => {})
app.mount('#app')
