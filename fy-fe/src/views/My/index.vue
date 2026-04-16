<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()

const cards = [
  { key: 'favorites', title: '我的收藏', desc: '您珍藏的非遗项目与技艺档案', icon: '🏺', to: { name: 'favorites' } },
  { key: 'ai-history', title: 'AI 生成历史', desc: '回顾并复用您重构的文化内容', icon: '✨', to: { name: 'ai-history' } },
  { key: 'corrections', title: '重构纠错', desc: '查看语料纠错的反馈进度状态', icon: '📝', to: { name: 'my-corrections' } },
  { key: 'stories', title: '我的故事', desc: '查看并编辑您的非遗个人叙事', icon: '📜', to: { name: 'my-stories' } },
  { key: 'admin', title: '管理端', desc: '审核纠错/故事，维护项目内容', icon: '🛡️', to: { name: 'admin' } },
  // { key: 'curation', title: '数字策展板', desc: '将收藏组织成专题文化展', icon: '🖼️', to: { name: 'curation' } },
]

const visibleCards = computed(() => {
  // 只有管理员展示管理端入口
  if (Number(userStore.role) === 1) return cards
  return cards.filter((c) => c.key !== 'admin')
})
</script>

<template>
  <div class="tab-content active max-w-6xl mx-auto px-5 py-5 font-sans">
    <header class="page-header">
      <div class="header-left">
        <h1 class="main-title">数字展厅</h1>
        <p class="main-subtitle">管理个人馆藏，回溯您的文化共建之旅</p>
      </div>
    </header>

    <main class="gallery-grid">
      <div
          v-for="c in visibleCards"
          :key="c.key"
          class="gallery-card animate-fade"
          role="button"
          tabindex="0"
          @click="router.push(c.to)"
          @keydown.enter="router.push(c.to)"
      >
        <div class="card-inner">
          <div class="card-main">
            <div class="card-top">
              <div class="icon-box">{{ c.icon }}</div>
              <span class="key-tag">{{ c.key.replace('-', ' ') }}</span>
            </div>

            <div class="card-text">
              <h2 class="card-title">{{ c.title }}</h2>
              <p class="card-desc">{{ c.desc }}</p>
            </div>
          </div>

          <div class="card-footer">
            <span class="enter-text">点击进入</span>
            <span class="enter-arrow">→</span>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<style scoped>
/* --- 1. 基础动画 --- */
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
.animate-fade { animation: fadeIn 0.4s ease-out; }

.tab-content {
  display: none;
  width: 100%;
}
.tab-content.active {
  display: block;
}

/* --- 2. 页面头部 (紧凑化) --- */
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  padding-bottom: 0.75rem;
  border-bottom: 1px solid #e7e5e4;
}

.main-title {
  font-size: 1.5rem;
  font-weight: 800;
  font-family: ui-serif, Georgia, serif;
  color: #1c1917;
  line-height: 1.2;
}

.main-subtitle {
  font-size: 0.85rem;
  color: #78716c;
  font-weight: 400;
  margin-top: 0.15rem;
}

/* --- 3. 展厅网格 (由2列增加为3列) --- */
.gallery-grid {
  display: grid;
  grid-template-cols: 1fr;
  gap: 1rem;
  width: 100%;
}

@media (min-width: 640px) {
  .gallery-grid {
    grid-template-cols: repeat(2, 1fr);
  }
}

@media (min-width: 1024px) {
  .gallery-grid {
    grid-template-cols: repeat(3, 1fr); /* 宽屏三列 */
  }
}

.gallery-card {
  background: white;
  border: 1px solid #e7e5e4;
  border-radius: 1rem; /* 圆角变小 */
  cursor: pointer;
  transition: all 0.2s ease;
  position: relative;
  overflow: hidden;
  height: 100%;
}

.gallery-card:hover {
  transform: translateY(-3px);
  border-color: #991b1b;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.05);
}

.card-inner {
  padding: 1.25rem; /* padding 减小 */
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  background: #fff;
}

.card-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.icon-box {
  font-size: 1.5rem; /* 图标缩小 */
}

.key-tag {
  font-size: 10px;
  font-weight: 700;
  color: #a8a29e;
  text-transform: uppercase;
  background: #f5f5f4;
  padding: 0.15rem 0.4rem;
  border-radius: 0.35rem;
}

.card-title {
  font-size: 1.15rem; /* 标题缩小 */
  font-weight: 800;
  font-family: ui-serif, Georgia, serif;
  color: #1c1917;
  margin-bottom: 0.25rem;
}

.card-desc {
  font-size: 0.85rem; /* 描述缩小 */
  color: #78716c;
  line-height: 1.4;
}

/* --- 4. 互动效果 --- */
.card-footer {
  display: flex;
  align-items: center;
  gap: 0.3rem;
  margin-top: 1rem;
  opacity: 0;
  transform: translateX(-5px);
  transition: all 0.2s ease;
}

.gallery-card:hover .card-footer {
  opacity: 1;
  transform: translateX(0);
}

.enter-text {
  font-size: 0.75rem;
  font-weight: 800;
  color: #991b1b;
}

.enter-arrow {
  color: #991b1b;
  font-size: 0.75rem;
}
</style>
