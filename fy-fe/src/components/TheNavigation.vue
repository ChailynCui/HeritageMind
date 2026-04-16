<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const logoutConfirmOpen = ref(false)

const isLoggedIn = computed(() => !!userStore.token)

const isAdmin = computed(() => Number(userStore.role) === 1 && !!userStore.token)

const active = computed(() => {
  const path = route.path || ''
  if (path.startsWith('/admin')) return 'admin'
  if (path.startsWith('/ai')) return 'ai'
  if (path.startsWith('/my') || path === '/favorites' || path === '/curation') return 'my'
  return 'home'
})

function go(tab) {
  const routes = {
    home: 'home',
    ai: 'ai',
    my: 'my'
  }
  if (routes[tab]) router.push({ name: routes[tab] })
}

function onLogo() {
  if (isAdmin.value) router.push({ name: 'admin' })
  else router.push({ name: 'home' })
}

function requestLogout() {
  logoutConfirmOpen.value = true
}

function cancelLogout() {
  logoutConfirmOpen.value = false
}

function confirmLogout() {
  logoutConfirmOpen.value = false
  userStore.clearAuth()
  router.push({ name: 'login' })
}
</script>

<template>
  <nav class="site-nav">
    <div class="nav-container">
      <div class="nav-content">
        <div class="logo-wrapper" @click="onLogo">
          <span class="logo-icon">🏮</span>
          <span class="logo-text">非遗智汇</span>
          <span class="logo-divider"></span>
          <span class="logo-sub">HeritageAI</span>
        </div>

        <div v-if="isAdmin" class="nav-links">
          <button
            type="button"
            class="nav-item"
            :class="{ 'is-active': active === 'admin' }"
            @click="router.push({ name: 'admin' })"
          >
            管理后台
          </button>
          <button type="button" class="nav-item" @click="requestLogout">退出登录</button>
        </div>
        <div v-else class="nav-links">
          <button
              class="nav-item"
              :class="{ 'is-active': active === 'home' }"
              @click="go('home')"
          >
            探索非遗
          </button>
          <button
              class="nav-item"
              :class="{ 'is-active': active === 'ai' }"
              @click="go('ai')"
          >
            AI共创
          </button>
          <button
              class="nav-item"
              :class="{ 'is-active': active === 'my' }"
              @click="go('my')"
          >
            我的
          </button>
          <button
            v-if="isLoggedIn"
            type="button"
            class="nav-item"
            @click="requestLogout"
          >
            退出登录
          </button>
        </div>
      </div>
    </div>
  </nav>

  <Teleport to="body">
    <Transition name="logout-dialog-fade">
      <div
        v-if="logoutConfirmOpen"
        class="logout-dialog-root"
        role="dialog"
        aria-modal="true"
        aria-labelledby="logout-dialog-title"
      >
        <button type="button" class="logout-dialog-backdrop" aria-label="关闭" @click="cancelLogout" />
        <div class="logout-dialog-panel">
          <h4 id="logout-dialog-title" class="logout-dialog-title">确认退出</h4>
          <p class="logout-dialog-body">确定要退出登录吗？</p>
          <div class="logout-dialog-actions">
            <button type="button" class="logout-dialog-btn logout-dialog-btn--muted" @click="cancelLogout">
              取消
            </button>
            <button type="button" class="logout-dialog-btn logout-dialog-btn--primary" @click="confirmLogout">
              退出登录
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
/* 导航容器：高度压缩，背景更通透 */
.site-nav {
  position: sticky;
  top: 0;
  z-index: 100;
  height: 48px; /* 压缩高度至 48px */
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid rgba(0, 0, 0, 0.06);
}

.nav-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 1.5rem;
  height: 100%;
}

.nav-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 100%;
}

/* Logo 样式：更紧凑的排版 */
.logo-wrapper {
  display: flex;
  align-items: center;
  cursor: pointer;
  transition: opacity 0.2s;
}

.logo-wrapper:hover {
  opacity: 0.8;
}

.logo-icon {
  font-size: 1.2rem;
  margin-right: 6px;
}

.logo-text {
  font-size: 1rem; /* 减小字号 */
  font-weight: 800;
  color: #991b1b;
  letter-spacing: 0.5px;
}

.logo-divider {
  width: 1px;
  height: 12px;
  background: #e5e7eb;
  margin: 0 8px;
}

.logo-sub {
  font-size: 0.75rem;
  color: #78716c;
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
}

/* 导航项样式：扁平化，去掉笨重的 Border-bottom */
.nav-links {
  display: flex;
  gap: 1.5rem;
  height: 100%;
}

.nav-item {
  position: relative;
  border: none;
  background: none;
  font-size: 0.875rem; /* 14px */
  font-weight: 500;
  color: #57534e;
  padding: 0 4px;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
}

.nav-item:hover {
  color: #991b1b;
}

/* 激活状态：使用精致的指示点或细线，而不是厚重的 2px 线条 */
.nav-item.is-active {
  color: #991b1b;
  font-weight: 700;
}

.nav-item.is-active::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: #991b1b;
  border-radius: 2px 2px 0 0;
}

/* 移动端适配：如果屏幕太小，隐藏次要文字 */
@media (max-width: 640px) {
  .logo-sub, .logo-divider {
    display: none;
  }
  .nav-links {
    gap: 1rem;
  }
}

/* 退出确认（独立于顶栏 nav-item 样式） */
.logout-dialog-root {
  position: fixed;
  inset: 0;
  z-index: 1000;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem;
}

.logout-dialog-backdrop {
  position: absolute;
  inset: 0;
  border: none;
  padding: 0;
  margin: 0;
  background: rgba(28, 25, 23, 0.45);
  cursor: pointer;
}

.logout-dialog-panel {
  position: relative;
  width: min(400px, 100%);
  background: #fff;
  border-radius: 16px;
  border: 1px solid #e7e5e4;
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.12);
  padding: 1.25rem 1.5rem 1.5rem;
}

.logout-dialog-title {
  margin: 0 0 0.5rem;
  font-size: 1.125rem;
  font-weight: 800;
  color: #1c1917;
}

.logout-dialog-body {
  margin: 0 0 1.25rem;
  font-size: 0.9375rem;
  line-height: 1.5;
  color: #57534e;
}

.logout-dialog-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
}

.logout-dialog-btn {
  padding: 0.5rem 1.25rem;
  border-radius: 12px;
  font-weight: 700;
  font-size: 0.875rem;
  cursor: pointer;
  border: none;
}

.logout-dialog-btn--muted {
  background: #f5f5f4;
  color: #57534e;
}

.logout-dialog-btn--muted:hover {
  background: #e7e5e4;
  color: #1c1917;
}

.logout-dialog-btn--primary {
  background: #991b1b;
  color: #fff;
}

.logout-dialog-btn--primary:hover {
  background: #7f1d1d;
}

.logout-dialog-fade-enter-active,
.logout-dialog-fade-leave-active {
  transition: opacity 0.2s ease;
}

.logout-dialog-fade-enter-active .logout-dialog-panel,
.logout-dialog-fade-leave-active .logout-dialog-panel {
  transition: transform 0.2s ease;
}

.logout-dialog-fade-enter-from,
.logout-dialog-fade-leave-to {
  opacity: 0;
}

.logout-dialog-fade-enter-from .logout-dialog-panel,
.logout-dialog-fade-leave-to .logout-dialog-panel {
  transform: scale(0.96) translateY(8px);
}
</style>
