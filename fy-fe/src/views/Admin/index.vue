<script setup>
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()

const cards = [
  { key: 'corrections', title: '纠错审核', desc: '审核用户提交的纠错内容', icon: '📝', to: { name: 'admin-corrections' } },
  { key: 'stories', title: '故事审核', desc: '审核用户提交的故事内容', icon: '📜', to: { name: 'admin-stories' } },
  { key: 'projects', title: '项目维护', desc: '创建/更新非遗项目基础信息', icon: '🏗️', to: { name: 'admin-projects' } },
  { key: 'timeline', title: '时间轴维护', desc: '查看与更新项目历史流变时间轴', icon: '⏳', to: { name: 'admin-timeline' } },
]
</script>

<template>
  <div class="tab-content active max-w-6xl mx-auto px-5 py-5 font-sans">
    <header class="page-header">
      <div class="header-left">
        <h1 class="main-title">管理端</h1>
        <p class="main-subtitle">当前角色：{{ userStore.role === 1 ? '管理员' : '普通用户' }}</p>
      </div>
    </header>

    <main class="grid">
      <div
        v-for="c in cards"
        :key="c.key"
        class="card"
        role="button"
        tabindex="0"
        @click="router.push(c.to)"
        @keydown.enter="router.push(c.to)"
      >
        <div class="card-top">
          <div class="icon">{{ c.icon }}</div>
          <div class="text">
            <div class="title">{{ c.title }}</div>
            <div class="desc">{{ c.desc }}</div>
          </div>
        </div>
        <div class="go">进入 →</div>
      </div>
    </main>
  </div>
</template>

<style scoped>
.tab-content { animation: fadeIn 0.4s ease-in-out; }
@keyframes fadeIn { from { opacity: 0; transform: translateY(10px);} to { opacity: 1; transform: translateY(0);} }

.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.25rem; padding-bottom: 0.75rem; border-bottom: 1px solid #e7e5e4; }
.main-title { font-size: 1.5rem; font-weight: 800; font-family: ui-serif, Georgia, serif; color: #1c1917; }
.main-subtitle { font-size: 0.85rem; color: #78716c; margin-top: 0.15rem; }

.grid { display: grid; gap: 12px; grid-template-columns: repeat(1, 1fr); }
@media (min-width: 768px) { .grid { grid-template-columns: repeat(2, 1fr); } }
@media (min-width: 1100px) { .grid { grid-template-columns: repeat(4, 1fr); } }
.card { background: white; border: 1px solid #e7e5e4; border-radius: 16px; padding: 14px; cursor: pointer; transition: all .2s ease; }
.card:hover { transform: translateY(-3px); border-color: #991b1b; box-shadow: 0 10px 25px rgba(0,0,0,.06); }
.card-top { display: flex; gap: 10px; align-items: center; }
.icon { font-size: 1.6rem; }
.title { font-weight: 900; color: #1c1917; }
.desc { font-size: 13px; color: #78716c; margin-top: 2px; }
.go { margin-top: 10px; color: #991b1b; font-weight: 800; font-size: 13px; }
</style>

