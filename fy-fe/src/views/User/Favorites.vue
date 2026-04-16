<script setup>
import { onMounted, ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { http } from '@/api/http'
import { useUserStore } from '@/stores/user'
import PageBackLink from '@/components/PageBackLink.vue'

const router = useRouter()
const userStore = useUserStore()

const loading = ref(false)
const errorText = ref('')

const page = ref(1)
const size = ref(12)
const name = ref('')

const total = ref(0)
const projects = ref([])

// 计算总页数
const totalPages = computed(() => Math.ceil(total.value / size.value))

async function fetchFavorites() {
  loading.value = true
  errorText.value = ''
  try {
    const { data: res } = await http.get('/user/favorites', {
      params: {
        user_id: userStore.userId,
        page: page.value,
        size: size.value,
        name: name.value || undefined,
      },
    })
    total.value = res?.data?.total ?? 0
    projects.value = res?.data?.projects ?? []
  } catch (e) {
    console.error(e)
    errorText.value = '加载收藏失败，请稍后重试'
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  page.value = 1
  fetchFavorites()
}

function gotoDetail(id) {
  router.push({ name: 'detail', params: { projectId: id } })
}

onMounted(fetchFavorites)
</script>

<template>
  <div class="tab-content active">
    <PageBackLink :to="{ name: 'my' }" />
    <div class="header-section mb-8 flex flex-col md:flex-row md:items-end justify-between gap-4">
      <div>
        <h1 class="text-3xl font-bold font-serif text-stone-800 mb-2">我的收藏</h1>
        <p class="text-stone-500 text-sm">标记珍藏的非物质文化遗产项目</p>
      </div>

      <div class="search-box">
        <div class="search-input-wrapper">
          <span class="search-icon">🔍</span>
          <input
              v-model="name"
              type="text"
              placeholder="按名称检索收藏内容..."
              class="filter-input"
              @keyup.enter="handleSearch"
          />
        </div>
        <button class="search-action-btn font-serif" @click="handleSearch">检索</button>
      </div>
    </div>

    <div v-if="loading && projects.length === 0" class="state-placeholder">
      <div class="loading-spinner"></div>
      <p class="font-serif text-stone-400">正在翻阅您的典藏...</p>
    </div>

    <div v-else-if="errorText" class="error-toast">
      {{ errorText }}
    </div>

    <div v-else>
      <div class="projects-grid">
        <div
            v-for="p in projects"
            :key="p.id"
            class="fav-card group"
            @click="gotoDetail(p.id)"
        >
          <div class="card-body">
            <div class="item-status-row">
              <span class="category-tag-static">{{ p.category }}</span>
              <span class="proj-code font-mono">{{ p.project_code }}</span>
            </div>

            <div class="body-main">
              <h4 class="proj-name font-serif">{{ p.name }}</h4>
              <p class="proj-desc">
                {{ p.title || p.declare_area }}
              </p>
            </div>

            <div class="proj-meta">
              <span class="meta-item">📍 {{ p.region }}</span>
              <span class="meta-item">📅 {{ p.publish_time }}</span>
            </div>
          </div>

          <div class="card-footer">
            <span class="view-detail">查看档案 →</span>
          </div>
        </div>
      </div>

      <div v-if="projects.length === 0" class="state-placeholder">
        <div class="empty-icon">📂</div>
        <p class="font-serif text-stone-400">您的收藏夹空空如也</p>
      </div>

      <div class="pagination-section" v-if="total > size">
        <button
            class="nav-btn"
            :disabled="page <= 1 || loading"
            @click="() => { page--; fetchFavorites() }"
        >
          上一页
        </button>

        <div class="page-indicator">
          <span class="current">{{ page }}</span>
          <span class="sep">/</span>
          <span class="total">{{ totalPages }}</span>
        </div>

        <button
            class="nav-btn"
            :disabled="page >= totalPages || loading"
            @click="() => { page++; fetchFavorites() }"
        >
          下一页
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.tab-content {
  animation: fadeIn 0.5s ease-out;
}

/* 搜索框 */
.search-box {
  display: flex;
  gap: 0.5rem;
  background: #f5f5f4;
  padding: 4px;
  border-radius: 12px;
  border: 1px solid #e7e5e4;
}

.search-input-wrapper {
  display: flex;
  align-items: center;
  padding-left: 0.75rem;
  min-width: 200px;
}

.search-icon { font-size: 0.9rem; color: #a8a29e; }

.filter-input {
  background: transparent;
  border: none;
  height: 36px;
  padding: 0 0.75rem;
  font-size: 0.875rem;
  outline: none;
  width: 100%;
}

.search-action-btn {
  background: #1c1917;
  color: white;
  padding: 0 1.25rem;
  border-radius: 8px;
  font-size: 0.875rem;
  transition: all 0.2s;
}

.search-action-btn:hover { background: #000; }

/* 网格与卡片 */
.projects-grid {
  display: grid;
  grid-template-columns: repeat(1, 1fr);
  gap: 1.5rem;
}

@media (min-width: 768px) {
  .projects-grid { grid-template-columns: repeat(2, 1fr); }
}
@media (min-width: 1280px) {
  .projects-grid { grid-template-columns: repeat(3, 1fr); }
}

.fav-card {
  background: white;
  border: 1px solid #e7e5e4;
  border-radius: 20px;
  overflow: hidden;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.fav-card:hover {
  transform: translateY(-5px);
  border-color: #991b1b;
  box-shadow: 0 12px 24px -8px rgba(0, 0, 0, 0.08);
}

.card-body {
  padding: 1.5rem;
  flex: 1;
  position: relative; /* 确保内部定位正确 */
}

/* 状态栏布局 */
.item-status-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.category-tag-static {
  background: #fef2f2;
  border: 1px solid #fecaca;
  color: #991b1b;
  font-size: 11px;
  font-weight: 800;
  padding: 2px 8px;
  border-radius: 6px;
}

.proj-code {
  font-size: 11px;
  color: #a8a29e;
  letter-spacing: 0.05em;
}

.proj-name {
  font-size: 1.25rem;
  color: #1c1917;
  font-weight: 700;
  margin-bottom: 0.5rem;
}

.proj-desc {
  font-size: 0.9rem;
  color: #78716c;
  line-height: 1.6;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  margin-bottom: 1.25rem;
  min-height: 2.8em;
}

.proj-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  margin-top: auto;
}

.meta-item {
  font-size: 12px;
  color: #a8a29e;
  background: #f5f5f4;
  padding: 2px 8px;
  border-radius: 4px;
}

.card-footer {
  padding: 1rem 1.5rem;
  background: #fafaf9;
  border-top: 1px solid #f5f5f4;
}

.view-detail {
  font-size: 13px;
  font-weight: 700;
  color: #991b1b;
  opacity: 0.7;
}

.fav-card:hover .view-detail { opacity: 1; }

/* 分页 */
.pagination-section {
  margin-top: 3rem;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1.5rem;
}

.nav-btn {
  height: 38px;
  padding: 0 1.25rem;
  border-radius: 99px;
  border: 1px solid #e7e5e4;
  background: white;
  font-size: 13px;
  font-weight: 600;
  color: #57534e;
  cursor: pointer;
}

.nav-btn:hover:not(:disabled) { border-color: #991b1b; color: #991b1b; }
.nav-btn:disabled { opacity: 0.4; cursor: not-allowed; }

.page-indicator {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  font-family: ui-monospace, monospace;
  font-weight: 700;
}

.page-indicator .current { color: #991b1b; }
.page-indicator .sep { color: #d6d3d1; font-weight: 300; }

/* 辅助样式 */
.state-placeholder { text-align: center; padding: 5rem 0; }
.empty-icon { font-size: 3rem; margin-bottom: 1rem; opacity: 0.3; }

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.loading-spinner {
  width: 30px;
  height: 30px;
  border: 3px solid #f3f3f3;
  border-top: 3px solid #991b1b;
  border-radius: 50%;
  margin: 0 auto 1rem;
  animation: spin 1s linear infinite;
}

@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }

.error-toast {
  padding: 1rem;
  background: #fef2f2;
  border: 1px solid #fecaca;
  color: #991b1b;
  border-radius: 12px;
  text-align: center;
  margin-top: 2rem;
}
</style>
