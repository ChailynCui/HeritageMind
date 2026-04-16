<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { http } from '@/api/http'
import { useUserStore } from '@/stores/user'
import PageBackLink from '@/components/PageBackLink.vue'

const router = useRouter()
const userStore = useUserStore()

const loading = ref(false)
const errorText = ref('')

const page = ref(1)
const pageSize = ref(10)
const projectName = ref('')
const generationType = ref('')

const styleConfigs = {
  '种草笔记风': { scene: '朋友圈 / 社交媒体分享', icon: '📸' },
  '治愈暖心风': { scene: '心情分享 / 极简海报', icon: '🌱' },
  '幽默段子风': { scene: '年轻化短视频 / 创意科普', icon: '🤣' },
  '深夜电台风': { scene: '播客文案 / 短视频配音', icon: '🌙' },
  '平行时空风': { scene: '沉浸式互动 / 角色扮演脚本', icon: '⏳' },
  '纪录片解说风': { scene: '高品质短片 / 正式汇报展示', icon: '🎥' },
  '科普百科风': { scene: '知识科普 / 教育推文', icon: '🧐' },
  '童话冒险风': { scene: '儿童绘本 / 睡前故事', icon: '🦄' }
}
const styleOptions = Object.keys(styleConfigs)

const total = ref(0)
const list = ref([])

async function fetchHistory() {
  loading.value = true
  errorText.value = ''
  try {
    const { data: res } = await http.get('/ai/generated-contents', {
      params: {
        user_id: userStore.userId,
        page: page.value,
        pageSize: pageSize.value,
        projectName: projectName.value || undefined,
        generationType: generationType.value || undefined,
      },
    })
    total.value = res?.data?.total ?? 0
    // 为每个条目初始化一个展开状态
    const rawList = res?.data?.list ?? []
    list.value = rawList.map(item => ({ ...item, _expanded: false }))
  } catch (e) {
    console.error(e)
    errorText.value = '加载生成历史失败，请稍后重试'
  } finally {
    loading.value = false
  }
}

function toggleExpand(item) {
  item._expanded = !item._expanded
}

function gotoDetail(projectId) {
  router.push({ name: 'detail', params: { projectId } })
}

function handleFilter() {
  page.value = 1
  fetchHistory()
}

onMounted(fetchHistory)
</script>

<template>
  <div class="page-root max-w-6xl mx-auto px-5 pb-5 pt-0 font-sans">
    <PageBackLink :to="{ name: 'ai' }" />
    <header class="page-header">
      <div class="header-info">
        <h1 class="main-title">生成历史</h1>
        <p class="main-subtitle">回顾与管理您的非遗创作档案</p>
      </div>

      <div class="filter-bar">
        <div class="filter-inputs">
          <input
              v-model="projectName"
              type="text"
              placeholder="项目名称..."
              class="input-small"
              @keyup.enter="handleFilter"
          />
          <select
              v-model="generationType"
              class="input-small select-custom"
              @change="handleFilter"
          >
            <option value="">全部风格</option>
            <option v-for="s in styleOptions" :key="s" :value="s">
              {{ s }}
            </option>
          </select>
          <button class="btn-dark-sm" @click="handleFilter">筛选</button>
        </div>
      </div>
    </header>

    <main class="history-main">
      <section class="island">
        <div class="island-header">
          <div class="flex items-center gap-2">
            <span class="accent-line"></span>
            <h3 class="island-title">馆藏记录 <span class="count-tag">{{ total }}</span></h3>
          </div>
        </div>

        <div class="island-body">
          <div v-if="loading" class="status-box">
            <div class="dot-spinner"></div>
            <p>正在翻阅卷轴...</p>
          </div>

          <div v-else-if="errorText" class="error-msg">{{ errorText }}</div>

          <div v-else class="list-container">
            <div v-if="list.length === 0" class="empty-box">
              <div class="empty-icon">📂</div>
              <p>暂无生成记录</p>
            </div>

            <div v-else class="history-list">
              <div v-for="item in list" :key="item.content_id" class="history-card animate-fade">
                <div class="card-top">
                  <div class="card-title-group">
                    <h4 class="card-project-name">{{ item.project_name }}</h4>
                    <span class="card-style-badge">
                      {{ styleConfigs[item.generation_type]?.icon || '📝' }}
                      {{ item.generation_type || '默认风格' }}
                    </span>
                  </div>
                  <time class="card-time">{{ item.created_at }}</time>
                </div>

                <div class="content-wrapper">
                  <article :class="['card-preview', { 'is-expanded': item._expanded }]">
                    {{ item.content }}
                  </article>
                  <button v-if="item.content?.length > 120" @click="toggleExpand(item)" class="btn-text-toggle">
                    {{ item._expanded ? '收起全文 ↑' : '展开全文 ↓' }}
                  </button>
                </div>

                <div class="card-footer">
                  <button class="btn-outline-xs" @click="navigator.clipboard?.writeText(item.content)">
                    复制文案
                  </button>
                  <button class="btn-outline-xs" @click="gotoDetail(item.project_id)">
                    项目详情
                  </button>
                </div>
              </div>
            </div>

            <footer class="pagination">
              <button
                  class="btn-page-nav"
                  :disabled="page <= 1 || loading"
                  @click="() => { page--; fetchHistory() }"
              >
                上一页
              </button>
              <div class="page-info">
                第 <span>{{ page }}</span> 页 / 共 {{ Math.ceil(total / pageSize) }} 页
              </div>
              <button
                  class="btn-page-nav"
                  :disabled="list.length === 0 || loading || (list.length < pageSize)"
                  @click="() => { page++; fetchHistory() }"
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

.filter-inputs { display: flex; gap: 0.5rem; }

.input-small {
  padding: 0.4rem 0.75rem;
  border-radius: 0.5rem;
  border: 1px solid #e7e5e4;
  background: #f5f5f4;
  font-size: 0.85rem;
  outline: none;
  width: 140px;
  transition: all 0.2s;
}
.input-small:focus { background: white; border-color: #991b1b; }

.select-custom {
  cursor: pointer;
  appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2378716c'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' stroke-width='2' d='M19 9l-7 7-7-7'%3E%3C/path%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 0.5rem center;
  background-size: 1rem;
  padding-right: 2rem;
}

.btn-dark-sm {
  background: #1c1917;
  color: white;
  padding: 0.4rem 1rem;
  border-radius: 0.5rem;
  font-size: 0.85rem;
  font-weight: 700;
}

.island {
  background: white;
  border: 1px solid #e7e5e4;
  border-radius: 1rem;
  padding: 1.25rem;
  min-height: 500px;
}

.island-header { margin-bottom: 1.25rem; }
.accent-line { width: 3px; height: 1rem; background: #991b1b; border-radius: 2px; }
.island-title { font-size: 1rem; font-weight: 700; display: flex; align-items: center; gap: 0.5rem; }
.count-tag { font-size: 0.75rem; background: #f5f5f4; padding: 0.15rem 0.5rem; border-radius: 1rem; color: #78716c; }

.history-list { display: flex; flex-direction: column; gap: 0.75rem; }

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

.card-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.75rem; }
.card-title-group { display: flex; align-items: center; gap: 0.5rem; }
.card-project-name { font-size: 1rem; font-weight: 800; }
.card-style-badge { font-size: 0.7rem; font-weight: 700; background: #fee2e2; color: #991b1b; padding: 0.15rem 0.4rem; border-radius: 0.3rem; }
.card-time { font-size: 0.75rem; color: #a8a29e; font-family: monospace; }

/* 内容折叠逻辑 */
.content-wrapper { margin-bottom: 1rem; }
.card-preview {
  font-size: 0.95rem;
  color: #44403c;
  line-height: 1.6;
  font-style: italic;
  white-space: pre-wrap; /* 保持换行 */
  display: -webkit-box;
  -webkit-line-clamp: 2; /* 默认收起状态只显两行 */
  -webkit-box-orient: vertical;
  overflow: hidden;
  transition: all 0.3s ease-in-out;
}
.card-preview.is-expanded {
  -webkit-line-clamp: initial; /* 展开后不限制行数 */
  display: block;
}

.btn-text-toggle {
  background: none;
  border: none;
  color: #991b1b;
  font-size: 0.75rem;
  font-weight: 700;
  padding: 0;
  margin-top: 0.5rem;
  cursor: pointer;
  opacity: 0.8;
}
.btn-text-toggle:hover { opacity: 1; text-decoration: underline; }

.card-footer { display: flex; gap: 0.5rem; }
.btn-outline-xs {
  font-size: 0.75rem; font-weight: 700; padding: 0.3rem 0.75rem;
  background: #fff; border: 1px solid #e7e5e4; border-radius: 0.4rem; color: #57534e;
}
.btn-outline-xs:hover { background: #1c1917; color: white; border-color: #1c1917; }

.status-box, .empty-box { text-align: center; padding: 4rem 0; color: #a8a29e; }
.dot-spinner { width: 1.5rem; height: 1.5rem; border: 2px solid #f5f5f4; border-top-color: #991b1b; border-radius: 50%; animation: spin 0.8s linear infinite; margin: 0 auto 1rem; }
.empty-icon { font-size: 2rem; opacity: 0.2; margin-bottom: 0.5rem; }

.pagination {
  margin-top: 1.5rem; padding-top: 1.25rem; border-top: 1px solid #f5f5f4;
  display: flex; justify-content: center; align-items: center; gap: 1.5rem;
}
.btn-page-nav { padding: 0.4rem 1rem; border-radius: 0.5rem; border: 1px solid #e7e5e4; font-size: 0.85rem; font-weight: 700; background: #fff; }
.btn-page-nav:disabled { opacity: 0.3; }
.page-info { font-size: 0.85rem; color: #78716c; }
.page-info span { color: #1c1917; font-weight: 700; }

@keyframes spin { to { transform: rotate(360deg); } }
@keyframes fadeIn { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: translateY(0); } }
.animate-fade { animation: fadeIn 0.4s ease-out; }
</style>
