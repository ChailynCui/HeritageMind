<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { http } from '@/api/http'
import PageBackLink from '@/components/PageBackLink.vue'

const loading = ref(false)
const errorMsg = ref('')

const status = ref('') // '' | 0 | 1 | 2
const keyword = ref('')
const page = ref(1)
const size = ref(10)
const total = ref(0)
const items = ref([])

const reviewModalOpen = ref(false)
const current = ref(null)
const reviewAction = ref(1) // 1 通过；2 拒绝
const rejectReason = ref('')
const reviewing = ref(false)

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
      page: page.value,
      size: size.value,
      status: status.value === '' ? undefined : Number(status.value),
      keyword: String(keyword.value || '').trim() || undefined,
    }
    const { data: res } = await http.get('/admin/stories', { params })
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

function openReview(it) {
  current.value = it
  reviewAction.value = 1
  rejectReason.value = ''
  reviewModalOpen.value = true
}

function closeReview() {
  reviewModalOpen.value = false
  current.value = null
}

async function submitReview() {
  if (!current.value) return
  if (Number(reviewAction.value) === 2 && !String(rejectReason.value || '').trim()) {
    window.alert('拒绝原因不能为空')
    return
  }

  reviewing.value = true
  try {
    const { data: res } = await http.post(`/admin/stories/${current.value.id}/review`, {
      action: Number(reviewAction.value),
      reject_reason: String(rejectReason.value || '').trim() || null,
    })
    if (res?.code !== 200) {
      window.alert(res?.message || '审核失败')
      return
    }
    closeReview()
    await fetchList()
  } catch (e) {
    window.alert(e?.response?.data?.detail || '审核失败，请稍后重试')
    console.error(e)
  } finally {
    reviewing.value = false
  }
}

watch([status, size], () => {
  page.value = 1
  fetchList()
})

let _kwTimer = null
watch(keyword, () => {
  if (_kwTimer) clearTimeout(_kwTimer)
  _kwTimer = setTimeout(() => {
    page.value = 1
    fetchList()
  }, 350)
})

onMounted(fetchList)
</script>

<template>
  <div class="page-root max-w-6xl mx-auto px-5 pb-5 pt-0 font-sans tab-content active">
    <PageBackLink :to="{ name: 'admin' }" />
    <header class="page-header">
      <div class="header-info">
        <h1 class="main-title">故事审核中心</h1>
        <p class="main-subtitle">管理用户提交的故事感悟，维护社区文化氛围</p>
      </div>

      <div class="filter-bar">
        <div class="filter-inputs">
          <div class="search-wrapper">
            <input v-model="keyword" class="input-small pl-8" placeholder="关键词搜索..." />
<!--            <span class="search-icon">🔍</span>-->
          </div>
          <select v-model="status" class="input-small select-custom">
            <option value="">所有状态</option>
            <option value="0">待审核</option>
            <option value="1">已通过</option>
            <option value="2">已拒绝</option>
          </select>
          <select v-model="size" class="input-small select-custom w-24">
            <option :value="10">10/页</option>
            <option :value="20">20/页</option>
            <option :value="50">50/页</option>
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
            <div v-if="errorMsg" class="text-xs text-red-600 bg-red-50 px-3 py-1 rounded-full border border-red-100">
              {{ errorMsg }}
            </div>
          </div>
        </div>

        <div class="island-body">
          <div v-if="loading" class="status-box">
            <div class="dot-spinner"></div>
            <p>正在检索故事卷轴...</p>
          </div>

          <div v-else-if="items.length === 0" class="empty-box">
            <div class="empty-icon">📖</div>
            <p>暂无故事记录</p>
            <p class="text-xs mt-1 opacity-60">当前状态：{{ statusLabel }}</p>
          </div>

          <div v-else class="list-container">
            <div class="history-list">
              <div v-for="it in items" :key="it.id" class="history-card animate-fade">
                <div class="card-top">
                  <div class="card-identity">
                    <div class="flex items-center gap-3">
<!--                      <span class="id-tag">#{{ it.id }}</span>-->
                      <h4 class="card-project-name">{{ it.project_name }}</h4>
                      <span class="card-style-badge" :class="{
                        'status-ok': it.status === 1,
                        'status-warn': it.status === 0,
                        'status-bad': it.status === 2
                      }">
                        {{ it.status === 0 ? '🕒 待审核' : it.status === 1 ? '✅ 已通过' : '❌ 已拒绝' }}
                      </span>
                      <span class="privacy-tag" v-if="it.is_public === 0">🔒 匿名</span>
                    </div>
                    <div class="card-author">
                      <span class="author-label">提交人：</span>
                      <span class="author-name">{{ it.user_name }}</span>
                    </div>
                  </div>
                </div>

                <article class="card-preview-full">
                  {{ it.content }}
                </article>

                <div v-if="it.status === 2 && it.reject_reason" class="reject-reason-box">
                  <span class="text-xs font-bold opacity-50 block mb-1">驳回反馈</span>
                  <p class="text-sm">{{ it.reject_reason }}</p>
                </div>

                <div class="card-footer-actions">
                  <time class="card-time-dim">{{ it.created_at }}</time>
                  <button
                      class="btn-action"
                      :class="it.status === 0 ? 'btn-primary' : 'btn-disabled'"
                      :disabled="it.status !== 0"
                      @click="openReview(it)"
                  >
                    {{ it.status === 0 ? '开始审核' : '已归档' }}
                  </button>
                </div>
              </div>
            </div>

            <footer class="pagination">
              <button class="btn-page-nav" :disabled="page <= 1 || loading" @click="page--; fetchList()">
                上一页
              </button>
              <div class="page-info">
                第 <span>{{ page }}</span> 页 / {{ Math.ceil(total / size) || 1 }} 页
              </div>
              <button class="btn-page-nav" :disabled="items.length < size || loading" @click="page++; fetchList()">
                下一页
              </button>
            </footer>
          </div>
        </div>
      </section>
    </main>

    <Transition name="modal-fade">
      <div v-if="reviewModalOpen" class="modal-overlay" @click.self="closeReview">
        <div class="modal-card">
          <header class="modal-header">
            <div class="modal-title-group">
              <span class="modal-accent"></span>
              <h3 class="modal-title">故事裁定审阅</h3>
            </div>
            <button @click="closeReview" class="modal-close-icon">✕</button>
          </header>

          <main class="modal-body">
            <div class="modal-info-island">
              <div class="info-row">
                <span class="info-label">关联项目：</span>
                <span class="info-value">{{ current?.project_name }}</span>
              </div>
              <div class="info-row">
                <span class="info-label">提交作者：</span>
                <span class="info-value user-highlight"> {{ current?.user_name }}</span>
              </div>
              <div class="info-row">
                <span class="info-label">发布设置：</span>
                <span class="info-value">{{ current?.is_public === 0 ? '🔒 匿名提交' : '🌍 公开显示' }}</span>
              </div>
            </div>

            <div class="modal-content-section">
              <label class="section-label">故事正文内容：</label>
              <div class="modal-content-viewport">
                {{ current?.content }}
              </div>
            </div>

            <div class="modal-decision-section">
              <label class="section-label">处理裁定</label>
              <div class="decision-toggle">
                <button
                    @click="reviewAction = 1"
                    class="toggle-btn"
                    :class="{ 'active-pass': reviewAction === 1 }"
                >
                  <span class="icon">✓</span> 通过发布
                </button>
                <button
                    @click="reviewAction = 2"
                    class="toggle-btn"
                    :class="{ 'active-reject': reviewAction === 2 }"
                >
                  <span class="icon">✕</span> 驳回申请
                </button>
              </div>

              <Transition name="slide-up">
                <div v-if="reviewAction === 2" class="reject-input-area">
                  <textarea
                      v-model="rejectReason"
                      class="modal-textarea"
                      placeholder="请输入驳回反馈..."
                  ></textarea>
                  <span class="input-tip">用户将在故事记录中查看到此驳回原因</span>
                </div>
              </Transition>
            </div>
          </main>

          <footer class="modal-footer">
            <button class="modal-btn-cancel" :disabled="reviewing" @click="closeReview">取消</button>
            <button class="modal-btn-submit" :disabled="reviewing" @click="submitReview">
              {{ reviewing ? '正在提交...' : '确认发布裁定' }}
            </button>
          </footer>
        </div>
      </div>
    </Transition>
  </div>
</template>

<style scoped>
/* 1. 基础样式与布局 */
.page-root { color: #292524; }
.page-header {
  display: flex; justify-content: space-between; align-items: center;
  margin-bottom: 1.5rem; padding-bottom: 1rem; border-bottom: 1px solid #e7e5e4;
}
.main-title { font-size: 1.5rem; font-weight: 800; font-family: ui-serif, Georgia, serif; }
.main-subtitle { font-size: 0.85rem; color: #78716c; margin-top: 0.15rem; }

/* 2. 筛选控制 */
.filter-inputs { display: flex; gap: 0.5rem; }
.search-wrapper { position: relative; }
.search-icon { position: absolute; left: 0.6rem; top: 50%; transform: translateY(-50%); font-size: 0.8rem; opacity: 0.4; }
.input-small {
  padding: 0.4rem 0.75rem; border-radius: 0.5rem; border: 1px solid #e7e5e4;
  background: #f5f5f4; font-size: 0.85rem; outline: none; width: 160px; transition: all 0.2s;
}
.input-small:focus { background: white; border-color: #991b1b; }
.select-custom {
  cursor: pointer; appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2378716c'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' stroke-width='2' d='M19 9l-7 7-7-7'%3E%3C/path%3E%3C/svg%3E");
  background-repeat: no-repeat; background-position: right 0.5rem center; background-size: 1rem; padding-right: 2rem;
}

/* 3. 岛屿与卡片 */
.island { background: white; border: 1px solid #e7e5e4; border-radius: 1rem; padding: 1.25rem; min-height: 550px; }

/* 增加了“故事档案”标题下方的空白 */
.island-header {
  padding-bottom: 1.5rem;
  margin-bottom: 0.5rem;
}

.accent-line { width: 3px; height: 1rem; background: #991b1b; border-radius: 2px; }
.island-title { font-size: 1rem; font-weight: 700; display: flex; align-items: center; gap: 0.5rem; }
.count-tag { font-size: 0.75rem; background: #f5f5f4; padding: 0.15rem 0.5rem; border-radius: 1rem; color: #78716c; }

.history-list { display: flex; flex-direction: column; gap: 1rem; }
.history-card { padding: 1.25rem; border: 1px solid #f5f5f4; background: #fff; border-radius: 0.75rem; transition: 0.2s; }
.history-card:hover { border-color: #991b1b; box-shadow: 0 4px 12px rgba(0,0,0,0.03); }

.card-top { margin-bottom: 1rem; }
.card-identity { display: flex; flex-direction: column; gap: 0.4rem; }
.id-tag { font-size: 0.7rem; font-family: monospace; color: #a8a29e; background: #f5f5f4; padding: 0.1rem 0.4rem; border-radius: 4px; }
.card-project-name { font-size: 1.05rem; font-weight: 800; color: #1c1917; }
.privacy-tag { font-size: 0.7rem; color: #78716c; background: #fafaf9; border: 1px solid #e7e5e4; padding: 0 0.4rem; border-radius: 4px; }

/* 提交人显著化 */
.card-author { font-size: 0.8rem; color: #78716c; }
.author-label { font-weight: 500; opacity: 0.7; }
.author-name { color: #44403c; font-weight: 700; }

.card-style-badge { font-size: 0.7rem; font-weight: 700; padding: 0.15rem 0.5rem; border-radius: 0.3rem; }
.status-warn { background: #fffbeb; color: #92400e; border: 1px solid #fde68a; }
.status-ok { background: #f0fdf4; color: #166534; border: 1px solid #bbf7d0; }
.status-bad { background: #fef2f2; color: #991b1b; border: 1px solid #fecaca; }

.card-preview-full { font-size: 0.95rem; color: #44403c; line-height: 1.7; white-space: pre-wrap; margin-bottom: 1rem; }
.reject-reason-box { background: #fff5f5; border-radius: 0.5rem; padding: 0.75rem; color: #991b1b; margin-bottom: 1rem; border-left: 3px solid #f87171; }

.card-footer-actions {
  display: flex; justify-content: space-between; align-items: flex-end;
  border-top: 1px solid #f5f5f4; padding-top: 0.8rem;
}
/* 时间显示：灰色小字 */
.card-time-dim { font-size: 0.7rem; color: #a8a29e; font-family: ui-monospace, monospace; }

.btn-action { font-size: 0.8rem; font-weight: 800; padding: 0.4rem 1.2rem; border-radius: 0.5rem; cursor: pointer; transition: 0.2s; }
.btn-primary { background: #991b1b; color: white; border: none; }
.btn-disabled { background: #f5f5f4; color: #a8a29e; cursor: not-allowed; border: 1px solid #e7e5e4; }

/* 4. 弹窗 UI */
.modal-overlay {
  position: fixed; inset: 0; background: rgba(28, 25, 23, 0.45);
  backdrop-filter: blur(8px); display: flex; justify-content: center; align-items: center; z-index: 1000; padding: 1rem;
}
.modal-card {
  width: 100%; max-width: 580px; background: white; border-radius: 1.5rem;
  box-shadow: 0 20px 25px -5px rgba(0,0,0,0.1); overflow: hidden; border: 1px solid #e7e5e4;
  animation: modal-in 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.modal-header { padding: 1.25rem 1.5rem; display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #f5f5f4; }
.modal-accent { width: 4px; height: 1.25rem; background: #991b1b; border-radius: 2px; }
.modal-title-group { display: flex; align-items: center; gap: 0.75rem; }
.modal-title { font-family: ui-serif, serif; font-weight: 900; font-size: 1.25rem; color: #1c1917; }
.modal-close-icon { color: #a8a29e; font-size: 1.2rem; cursor: pointer; }

.modal-body { padding: 1.5rem; }
.modal-info-island { background: #fafaf9; border: 1px solid #e7e5e4; border-radius: 1rem; padding: 1rem; display: flex; flex-direction: column; gap: 0.5rem; margin-bottom: 1.5rem; }
.info-row { display: flex; align-items: center; font-size: 0.85rem; }
.info-label { color: #78716c; font-weight: 500; min-width: 85px; }
.info-value { color: #1c1917; font-weight: 800; }
.user-highlight { color: #991b1b; }

.section-label { display: block; font-size: 0.75rem; font-weight: 800; color: #a8a29e; margin-bottom: 0.6rem; text-transform: uppercase; letter-spacing: 0.05em; }
.modal-content-viewport { max-height: 180px; overflow-y: auto; background: #fff; border: 1px dashed #d6d3d1; border-radius: 0.75rem; padding: 1rem; font-size: 0.95rem; line-height: 1.6; color: #44403c; margin-bottom: 1.5rem; }

.decision-toggle { display: flex; background: #f5f5f4; padding: 0.3rem; border-radius: 0.75rem; gap: 0.3rem; margin-bottom: 1rem; }
.toggle-btn { flex: 1; padding: 0.6rem; border-radius: 0.5rem; font-size: 0.85rem; font-weight: 800; transition: all 0.25s ease; color: #78716c; display: flex; align-items: center; justify-content: center; gap: 0.5rem; background: transparent; cursor: pointer; border: none; }
.active-pass { background: white; color: #166534; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); }
.active-reject { background: white; color: #991b1b; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); }

.modal-textarea { width: 100%; height: 80px; padding: 0.75rem; border-radius: 0.75rem; border: 1px solid #e7e5e4; background: #fff; font-size: 0.9rem; outline: none; resize: none; }
.input-tip { font-size: 0.7rem; color: #a8a29e; margin-top: 0.4rem; display: block; }

.modal-footer { padding: 1.25rem 1.5rem; background: #fafaf9; display: flex; justify-content: flex-end; gap: 1rem; border-top: 1px solid #f5f5f4; }
.modal-btn-cancel { padding: 0.6rem 1.5rem; border-radius: 0.75rem; font-weight: 700; color: #78716c; cursor: pointer; }
.modal-btn-submit { padding: 0.6rem 1.5rem; border-radius: 0.75rem; background: #991b1b; color: white; font-weight: 800; cursor: pointer; }

/* 5. 分页与动画 */
.pagination { margin-top: 2rem; padding-top: 1.25rem; border-top: 1px solid #f5f5f4; display: flex; justify-content: center; align-items: center; gap: 1.5rem; }
.btn-page-nav { padding: 0.4rem 1.25rem; border-radius: 0.5rem; border: 1px solid #e7e5e4; font-size: 0.85rem; font-weight: 700; background: #fff; cursor: pointer; }
.btn-page-nav:disabled { opacity: 0.5; cursor: not-allowed; }
.page-info { font-size: 0.85rem; color: #78716c; }

.status-box, .empty-box { text-align: center; padding: 5rem 0; color: #a8a29e; }
.dot-spinner { width: 1.5rem; height: 1.5rem; border: 2px solid #f5f5f4; border-top-color: #991b1b; border-radius: 50%; animation: spin 0.8s linear infinite; margin: 0 auto 1rem; }
@keyframes spin { to { transform: rotate(360deg); } }
@keyframes fadeIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }
@keyframes modal-in { from { opacity: 0; transform: scale(0.9) translateY(20px); } to { opacity: 1; transform: scale(1) translateY(0); } }
.animate-fade { animation: fadeIn 0.4s ease-out; }

.modal-fade-enter-active, .modal-fade-leave-active { transition: opacity 0.3s; }
.modal-fade-enter-from, .modal-fade-leave-to { opacity: 0; }
.slide-up-enter-active { transition: all 0.3s ease-out; }
.slide-up-enter-from { opacity: 0; transform: translateY(10px); }
</style>
