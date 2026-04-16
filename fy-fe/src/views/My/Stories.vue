<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { http } from '@/api/http'
import { useUserStore } from '@/stores/user'
import PageBackLink from '@/components/PageBackLink.vue'

const userStore = useUserStore()

const loading = ref(false)
const errorMsg = ref('')

const status = ref('') // '', 0, 1, 2
const page = ref(1)
const size = ref(10)
const total = ref(0)
const items = ref([])

const statusLabel = computed(() => {
  const s = Number(status.value)
  if (!Number.isFinite(s)) return '全部'
  return s === 0 ? '待审' : s === 1 ? '通过' : s === 2 ? '拒绝' : '全部'
})

async function fetchList() {
  loading.value = true
  errorMsg.value = ''
  try {
    const params = {
      user_id: userStore.userId,
      page: page.value,
      size: size.value,
      status: status.value === '' ? undefined : Number(status.value),
    }
    const { data: res } = await http.get('/user/stories', { params })
    if (res?.code !== 200) {
      errorMsg.value = res?.message || '加载失败'
      return
    }
    total.value = res?.data?.total ?? 0
    items.value = res?.data?.items ?? []
  } catch (e) {
    errorMsg.value = '加载失败，请稍后重试'
    console.error(e)
  } finally {
    loading.value = false
  }
}

watch([status, size], () => {
  page.value = 1
  fetchList()
})

onMounted(fetchList)
</script>

<template>
  <div class="page-root max-w-6xl mx-auto px-5 pb-5 pt-0 font-sans">
    <PageBackLink :to="{ name: 'my' }" />
    <header class="page-header">
      <div class="header-info">
        <h1 class="main-title">我的故事</h1>
        <p class="main-subtitle">记录您与非遗的温情瞬间，传递文化薪火</p>
      </div>

      <div class="filter-bar">
        <div class="filter-inputs">
          <select v-model="status" class="input-small select-custom">
            <option value="">全部状态</option>
            <option value="0">待审核</option>
            <option value="1">已通过</option>
            <option value="2">已拒绝</option>
          </select>
          <select v-model="size" class="input-small select-custom">
            <option :value="10">10条/页</option>
            <option :value="20">20条/页</option>
            <option :value="50">50条/页</option>
          </select>
        </div>
      </div>
    </header>

    <main class="history-main">
      <section class="island">
        <div class="island-header">
          <div class="flex items-center justify-between w-full">
            <div class="flex items-center gap-2">
              <span class="accent-line"></span>
              <h3 class="island-title">故事档案 <span class="count-tag">{{ total }}</span></h3>
            </div>
            <span v-if="errorMsg" class="text-xs text-red-600">{{ errorMsg }}</span>
          </div>
        </div>

        <div class="island-body">
          <div v-if="loading" class="status-box">
            <div class="dot-spinner"></div>
            <p>正在查阅故事集...</p>
          </div>

          <div v-else-if="items.length === 0" class="empty-box">
            <div class="empty-icon">📖</div>
            <p>暂无相关故事记录</p>
            <p class="text-xs mt-1 opacity-60">当前筛选：{{ statusLabel }}</p>
          </div>

          <div v-else class="list-container">
            <div class="history-list">
              <div v-for="it in items" :key="it.id" class="history-card animate-fade">
                <div class="card-top">
                  <div class="card-title-group">
                    <h4 class="card-project-name">{{ it.project_name || '未命名项目' }}</h4>
                    <span class="card-style-badge" :class="{
                      'status-ok': it.status === 1,
                      'status-warn': it.status === 0,
                      'status-bad': it.status === 2
                    }">
                      {{ it.status === 0 ? '🕒 审核中' : it.status === 1 ? '✅ 已发布' : '❌ 未通过' }}
                    </span>
                    <span class="card-meta-badge">{{ it.is_public === 0 ? '🔒 匿名' : '🌍 公开' }}</span>
                  </div>
                  <time class="card-time">{{ it.created_at }}</time>
                </div>

                <article class="card-preview-full">
                  {{ it.content }}
                </article>

                <div v-if="it.status === 2 && it.reject_reason" class="reject-reason">
                  <strong>拒绝原因：</strong>{{ it.reject_reason }}
                </div>

              </div>
            </div>

            <footer class="pagination">
              <button
                  class="btn-page-nav"
                  :disabled="page <= 1 || loading"
                  @click="page--; fetchList()"
              >
                上一页
              </button>
              <div class="page-info">
                第 <span>{{ page }}</span> 页 / {{ Math.ceil(total / size) }} 页
              </div>
              <button
                  class="btn-page-nav"
                  :disabled="items.length < size || loading"
                  @click="page++; fetchList()"
              >
                下一页
              </button>
            </footer>
          </div>
        </div>
      </section>
    </main>
  </div>
</template>

<style scoped>
/* 1. 基础布局 */
.page-root { color: #292524; }

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid #e7e5e4;
}

.main-title {
  font-size: 1.5rem;
  font-weight: 800;
  font-family: ui-serif, Georgia, serif;
}

.main-subtitle {
  font-size: 0.85rem;
  color: #78716c;
  margin-top: 0.15rem;
}

/* 2. 筛选栏 */
.filter-inputs { display: flex; gap: 0.5rem; }
.input-small {
  padding: 0.4rem 0.75rem;
  border-radius: 0.5rem;
  border: 1px solid #e7e5e4;
  background: #f5f5f4;
  font-size: 0.85rem;
  outline: none;
  width: 120px;
  transition: all 0.2s;
}
.select-custom {
  cursor: pointer;
  appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2378716c'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' stroke-width='2' d='M19 9l-7 7-7-7'%3E%3C/path%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 0.5rem center;
  background-size: 1rem;
  padding-right: 2rem;
}
.input-small:focus { background: white; border-color: #991b1b; }

/* 3. 岛屿容器 */
.island {
  background: white;
  border: 1px solid #e7e5e4;
  border-radius: 1rem;
  padding: 1.25rem;
  min-height: 500px;
}
.island-header { margin-bottom: 1.25rem; display: flex; }
.accent-line { width: 3px; height: 1rem; background: #991b1b; border-radius: 2px; }
.island-title { font-size: 1rem; font-weight: 700; display: flex; align-items: center; gap: 0.5rem; }
.count-tag { font-size: 0.75rem; background: #f5f5f4; padding: 0.15rem 0.5rem; border-radius: 1rem; color: #78716c; }

/* 4. 列表与卡片 */
.history-list { display: flex; flex-direction: column; gap: 1rem; }
.history-card {
  padding: 1.25rem;
  border: 1px solid #f5f5f4;
  background: #fff;
  border-radius: 0.75rem;
  transition: 0.2s;
}
.history-card:hover {
  border-color: #991b1b;
  box-shadow: 0 4px 12px rgba(0,0,0,0.03);
}

.card-top { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.75rem; }
.card-title-group { display: flex; align-items: center; flex-wrap: wrap; gap: 0.5rem; }
.card-project-name { font-size: 1rem; font-weight: 800; color: #1c1917; }

/* 状态标签样式 */
.card-style-badge {
  font-size: 0.7rem; font-weight: 700; padding: 0.15rem 0.5rem; border-radius: 0.3rem;
}
.status-warn { background: #fef3c7; color: #92400e; } /* 待审 */
.status-ok { background: #dcfce7; color: #166534; }   /* 通过 */
.status-bad { background: #fee2e2; color: #991b1b; }  /* 拒绝 */

.card-meta-badge {
  font-size: 0.7rem; background: #f5f5f4; color: #78716c; padding: 0.15rem 0.5rem; border-radius: 0.3rem;
}
.card-time { font-size: 0.75rem; color: #a8a29e; font-family: monospace; }

/* 故事内容 */
.card-preview-full {
  font-size: 0.95rem;
  color: #44403c;
  line-height: 1.7;
  white-space: pre-wrap;
  margin-bottom: 1rem;
}

.reject-reason {
  margin-top: 0.5rem;
  padding: 0.75rem;
  background: #fff5f5;
  border-left: 3px solid #f87171;
  border-radius: 0.25rem;
  font-size: 0.85rem;
  color: #991b1b;
}

.card-footer { border-top: 1px solid #f5f5f4; margin-top: 0.5rem; padding-top: 0.5rem; }

/* 5. 状态与分页控制 */
.status-box, .empty-box { text-align: center; padding: 5rem 0; color: #a8a29e; }
.dot-spinner { width: 1.5rem; height: 1.5rem; border: 2px solid #f5f5f4; border-top-color: #991b1b; border-radius: 50%; animation: spin 0.8s linear infinite; margin: 0 auto 1rem; }
.empty-icon { font-size: 2.5rem; opacity: 0.2; margin-bottom: 1rem; }

.pagination {
  margin-top: 2rem; padding-top: 1.25rem; border-top: 1px solid #f5f5f4;
  display: flex; justify-content: center; align-items: center; gap: 1.5rem;
}
.btn-page-nav { padding: 0.4rem 1.25rem; border-radius: 0.5rem; border: 1px solid #e7e5e4; font-size: 0.85rem; font-weight: 700; background: #fff; transition: 0.2s; }
.btn-page-nav:not(:disabled):hover { border-color: #991b1b; color: #991b1b; }
.btn-page-nav:disabled { opacity: 0.3; cursor: not-allowed; }
.page-info { font-size: 0.85rem; color: #78716c; }
.page-info span { color: #1c1917; font-weight: 700; }

@keyframes spin { to { transform: rotate(360deg); } }
@keyframes fadeIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }
.animate-fade { animation: fadeIn 0.4s ease-out; }
</style>
