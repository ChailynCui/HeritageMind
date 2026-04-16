import { createRouter, createWebHistory } from 'vue-router'

import HomeView from '@/views/Home/index.vue'
import DetailView from '@/views/Detail/index.vue'
import AiCenterView from '@/views/AICenter/index.vue'
import CurationView from '@/views/Curation/index.vue'
import FavoritesView from '@/views/User/Favorites.vue'
import AiHistoryView from '@/views/AICenter/History.vue'
import AiChatView from '@/views/AICenter/Chat.vue'
import MyHubView from '@/views/My/index.vue'
import MyCorrectionsView from '@/views/My/Corrections.vue'
import MyStoriesView from '@/views/My/Stories.vue'
import LoginView from '@/views/Auth/Login.vue'
import RegisterView from '@/views/Auth/Register.vue'
import AdminHomeView from '@/views/Admin/index.vue'
import AdminCorrectionsView from '@/views/Admin/Corrections.vue'
import AdminStoriesView from '@/views/Admin/Stories.vue'
import AdminProjectsView from '@/views/Admin/Projects.vue'
import AdminTimelineView from '@/views/Admin/Timeline.vue'

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'home', component: HomeView },
    { path: '/detail/:projectId', name: 'detail', component: DetailView },
    { path: '/ai', name: 'ai', component: AiCenterView },
    { path: '/ai/history', name: 'ai-history', component: AiHistoryView },
    { path: '/ai/chat', name: 'ai-chat', component: AiChatView },
    { path: '/curation', name: 'curation', component: CurationView },
    { path: '/login', name: 'login', component: LoginView },
    { path: '/register', name: 'register', component: RegisterView },
    { path: '/favorites', name: 'favorites', component: FavoritesView, meta: { requiresAuth: true } },
    { path: '/my', name: 'my', component: MyHubView, meta: { requiresAuth: true } },
    { path: '/my/corrections', name: 'my-corrections', component: MyCorrectionsView, meta: { requiresAuth: true } },
    { path: '/my/stories', name: 'my-stories', component: MyStoriesView, meta: { requiresAuth: true } },
    { path: '/admin', name: 'admin', component: AdminHomeView, meta: { requiresAdmin: true } },
    { path: '/admin/corrections', name: 'admin-corrections', component: AdminCorrectionsView, meta: { requiresAdmin: true } },
    { path: '/admin/stories', name: 'admin-stories', component: AdminStoriesView, meta: { requiresAdmin: true } },
    { path: '/admin/projects', name: 'admin-projects', component: AdminProjectsView, meta: { requiresAdmin: true } },
    { path: '/admin/timeline', name: 'admin-timeline', component: AdminTimelineView, meta: { requiresAdmin: true } },
  ],
})

function getToken() {
  try {
    return window.localStorage.getItem('fy_token') || ''
  } catch {
    return ''
  }
}

function getRole() {
  try {
    const n = Number(window.localStorage.getItem('fy_role'))
    return Number.isFinite(n) ? n : 0
  } catch {
    return 0
  }
}

/** 管理端路由（含子页）；管理员登录后仅允许在此命名空间内浏览 */
function isAdminNamespace(path) {
  return path === '/admin' || path.startsWith('/admin/')
}

router.beforeEach((to) => {
  const token = getToken()
  const role = getRole()

  if (to.meta?.requiresAuth && !token) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }

  if (to.meta?.requiresAdmin) {
    if (!token) return { name: 'login', query: { redirect: to.fullPath } }
    if (role !== 1) return { name: 'home' }
  }

  // 已登录管理员：仅可访问 /admin 及其子路由，禁止进入前台（首页、详情、AI、我的等）
  if (token && role === 1 && !isAdminNamespace(to.path)) {
    return { name: 'admin' }
  }

  // 已登录访问登录/注册：普通用户回首页，管理员回管理端首页
  if ((to.name === 'login' || to.name === 'register') && token) {
    return role === 1 ? { name: 'admin' } : { name: 'home' }
  }
})

