<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { http } from '@/api/http'
import { useUserStore } from '@/stores/user'
import PageBackLink from '@/components/PageBackLink.vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const projectId = computed(() => Number(route.params.projectId || 1))

const loading = ref(true)
const detail = ref(null)
const associations = ref([])
const stories = ref([])
const timeline = ref([])
const errorText = ref('')
const ugcModalOpen = ref(false)
const ugcMode = ref('correction')
const ugcText = ref('')
const ugcIsPublic = ref(0) // 0 匿名；1 公开
const submittingUgc = ref(false)
const aiOpen = ref(false)
const aiInput = ref('')
const aiLoading = ref(false)
const aiMessages = ref([])
const aiSources = ref([])

async function sendAiChat() {
  const content = String(aiInput.value || '').trim()
  if (!content || aiLoading.value) return

  aiMessages.value.push({ role: 'user', content })
  aiInput.value = ''
  aiLoading.value = true
  try {
    const { data: res } = await http.post('/ai/chat', {
      messages: aiMessages.value.map((m) => ({ role: m.role, content: m.content })),
      project_id: projectId.value,
      use_rag: true,
      top_k: 3,
      use_web_search: true,
      web_search_top_k: 3,
    })
    const reply = res?.data?.reply || '（无回复）'
    aiMessages.value.push({ role: 'assistant', content: reply })
    aiSources.value = Array.isArray(res?.data?.sources) ? res.data.sources : []
  } catch (e) {
    console.error(e)
    aiMessages.value.push({ role: 'assistant', content: '抱歉，AI 助手开小差了，请稍后重试。' })
    aiSources.value = []
  } finally {
    aiLoading.value = false
  }
}

function openUgc(mode) {
  ugcMode.value = mode
  ugcModalOpen.value = true
}

function closeUgc() {
  ugcModalOpen.value = false
  ugcText.value = ''
  ugcIsPublic.value = 0
  submittingUgc.value = false
}

async function loadAll() {
  loading.value = true
  errorText.value = ''
  try {
    await http.post(`/explore/${projectId.value}/view`, { user_id: userStore.userId })

    const [{ data: d }, { data: a }, { data: s }, { data: t }] = await Promise.all([
      http.get(`/explore/${projectId.value}`, { params: { user_id: userStore.userId } }),
      http.get(`/explore/${projectId.value}/associations`),
      http.get(`/explore/${projectId.value}/stories`),
      http.get(`/explore/${projectId.value}/timeline`),
    ])
    detail.value = d?.data ?? null
    associations.value = a?.data ?? []
    stories.value = s?.data ?? []
    timeline.value = t?.data?.timeline ?? []
  } catch (e) {
    errorText.value = '加载失败：请确认后端已启动，且该项目存在'
    console.error(e)
  } finally {
    loading.value = false
  }
}

function goAi() {
  router.push({ name: 'ai', query: { projectId: projectId.value } })
}

async function toggleFavorite() {
  if (!detail.value) return
  try {
    await http.post(`/user/favorites/${projectId.value}`, null, {
      params: { user_id: userStore.userId },
    })
    detail.value.is_favorited = !detail.value.is_favorited
  } catch (e) {
    console.error(e)
    window.alert('操作失败，请稍后重试')
  }
}

async function submitUgc() {
  const text = String(ugcText.value || '').trim()
  if (!text) {
    window.alert('请输入内容后再提交')
    return
  }
  submittingUgc.value = true
  try {
    if (ugcMode.value === 'correction') {
      const { data: res } = await http.post(
          '/user/contributions/correction',
          { project_id: projectId.value, content: text },
          { params: { user_id: userStore.userId } }
      )
      if (res?.code !== 200) {
        window.alert(res?.message || '提交失败，请稍后重试')
      } else {
        window.alert('提交成功，待审核')
      }
    } else {
      const { data: res } = await http.post(
          `/user/${projectId.value}/stories`,
          { content: text, is_public: Number(ugcIsPublic.value) || 0 },
          { params: { user_id: userStore.userId } }
      )
      if (res?.code !== 200) {
        window.alert(res?.message || '提交失败，请稍后重试')
      } else {
        window.alert('提交成功，待审核')
      }
    }
    closeUgc()
  } catch (e) {
    console.error(e)
    window.alert(e?.response?.data?.detail || '提交失败，请稍后重试')
  } finally {
    submittingUgc.value = false
  }
}

onMounted(loadAll)
watch(projectId, loadAll)
watch(projectId, () => {
  aiMessages.value = []
  aiSources.value = []
  aiInput.value = ''
})
</script>

<template>
  <div class="tab-content active max-w-6xl mx-auto px-5 pb-6 pt-0 font-sans">
    <PageBackLink :to="{ name: 'home' }" />
    <div v-if="loading" class="text-lg text-stone-500 animate-pulse text-center py-12">正在加载详情...</div>
    <div v-else-if="errorText" class="text-lg text-red-700 text-center py-12 bg-red-50 rounded-xl border border-red-100">{{ errorText }}</div>

    <template v-else>
      <div class="mb-8 flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div class="space-y-1">
          <div class="flex items-center gap-3">
            <h1 class="text-3xl font-bold font-serif text-stone-900 tracking-tight">{{ detail?.name || '—' }}</h1>
            <span class="bg-red-800 text-white text-[10px] font-bold px-2 py-0.5 rounded shadow-sm">国家级非遗</span>
          </div>
          <p class="text-stone-500 text-lg font-light leading-snug">{{ detail?.title || '非物质文化遗产核心名录' }}</p>
        </div>
        <div class="flex items-center gap-2 w-full md:w-auto">
          <button
              class="flex-1 md:flex-none bg-white text-red-800 px-4 py-2 rounded-lg border border-red-800 hover:bg-red-50 font-bold text-sm transition shadow-sm active:scale-95"
              @click="toggleFavorite"
          >
            {{ detail?.is_favorited ? '★ 已收藏' : '☆ 收藏' }}
          </button>
          <button
              class="flex-1 md:flex-none bg-white text-stone-600 px-4 py-2 rounded-lg border border-stone-200 hover:bg-stone-50 font-medium text-sm transition shadow-sm active:scale-95"
              @click="openUgc('correction')"
          >
            ✍️ 纠错
          </button>
          <button
              class="flex-1 md:flex-none bg-white text-stone-600 px-4 py-2 rounded-lg border border-stone-200 hover:bg-stone-50 font-medium text-sm transition shadow-sm active:scale-95"
              @click="openUgc('story')"
          >
            📜 讲故事
          </button>
          <button
              class="w-full md:w-auto bg-red-800 text-white px-5 py-2 rounded-lg hover:bg-red-900 transition shadow font-bold text-sm active:scale-95"
              @click="goAi"
          >
            ✨ AI 重构中心
          </button>
        </div>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div class="lg:col-span-8 space-y-6">
          <section class="bg-white p-5 rounded-2xl border border-stone-200 shadow-sm">
            <h3 class="text-lg font-bold font-serif mb-4 flex items-center gap-2 text-stone-800">
              <span class="p-1.5 bg-red-50 rounded text-red-800">📖</span> 基础认知
            </h3>
            <div class="grid sm:grid-cols-2 gap-x-6 gap-y-3 text-sm text-stone-700">
              <div class="flex flex-col border-b border-stone-50 pb-1">
                <span class="text-stone-400 text-[10px] mb-0.5 uppercase tracking-wider">类别</span>
                <span class="font-medium">{{ detail?.category || '—' }}</span>
              </div>
              <div class="flex flex-col border-b border-stone-50 pb-1">
                <span class="text-stone-400 text-[10px] mb-0.5 uppercase tracking-wider">公布时间</span>
                <span class="font-medium">{{ detail?.publish_time || '—' }}</span>
              </div>
              <div class="flex flex-col border-b border-stone-50 pb-1">
                <span class="text-stone-400 text-[10px] mb-0.5 uppercase tracking-wider">类型</span>
                <span class="font-medium">{{ detail?.type || '—' }}</span>
              </div>
              <div class="flex flex-col border-b border-stone-50 pb-1">
                <span class="text-stone-400 text-[10px] mb-0.5 uppercase tracking-wider">地区</span>
                <span class="font-medium">{{ detail?.region || '—' }}</span>
              </div>
              <div class="sm:col-span-2 flex flex-col border-b border-stone-50 pb-1">
                <span class="text-stone-400 text-[10px] mb-0.5 uppercase tracking-wider">申报地区或单位</span>
                <span class="font-medium">{{ detail?.declare_area || '—' }}</span>
              </div>
              <div class="sm:col-span-2 flex flex-col border-b border-stone-50 pb-1">
                <span class="text-stone-400 text-[10px] mb-0.5 uppercase tracking-wider">保护单位</span>
                <span class="font-medium">{{ detail?.protect_unit || '—' }}</span>
              </div>
            </div>
          </section>

          <section class="bg-white p-5 rounded-2xl border border-stone-200 shadow-sm">
            <h3 class="text-lg font-bold font-serif mb-3 flex items-center gap-2 text-stone-800">
              <span class="p-1.5 bg-amber-50 rounded text-amber-600">🧩</span> 深入理解
            </h3>
            <div class="text-base text-stone-700 leading-relaxed mb-4 whitespace-pre-wrap font-light">
              {{ detail?.content || '（暂无内容）' }}
            </div>
          </section>

          <section class="bg-white p-5 rounded-2xl border border-stone-200 shadow-sm">
            <h3 class="text-lg font-bold font-serif mb-3 flex items-center gap-2 text-stone-800">
              <span class="p-1.5 bg-indigo-50 rounded text-indigo-600">📰</span> 相关新闻
            </h3>
            <div v-if="(detail?.related_news || []).length > 0" class="space-y-2">
              <div v-for="n in detail?.related_news" :key="n.title" class="group flex items-center gap-3">
                <span class="text-indigo-300 group-hover:text-indigo-600 text-[8px]">●</span>
                <a :href="n.url" target="_blank" rel="noopener" class="text-sm text-stone-600 group-hover:text-red-800 transition">
                  {{ n.title }}
                </a>
              </div>
            </div>
            <div v-else class="text-stone-400 text-sm italic">暂无相关动态</div>
          </section>

          <section class="bg-white p-5 rounded-2xl border border-stone-200 shadow-sm">
            <h3 class="text-lg font-bold font-serif mb-3 flex items-center gap-2 text-stone-800">
              <span class="p-1.5 bg-blue-50 rounded text-blue-600">🕸️</span> 文化联想
            </h3>
            <div class="flex flex-wrap gap-2">
              <button
                  v-for="p in associations"
                  :key="p.id"
                  class="px-3 py-1 bg-stone-100 text-stone-600 rounded-lg text-xs font-medium border border-transparent hover:border-red-200 hover:bg-white hover:text-red-800 transition shadow-sm"
                  @click="$router.push({ name: 'detail', params: { projectId: p.id } })"
              >
                {{ p.name }} <span class="text-stone-400 font-normal ml-0.5">/ {{ p.category }}</span>
              </button>
            </div>
          </section>

          <section class="bg-white p-5 rounded-2xl border border-stone-200 shadow-sm">
            <h3 class="text-lg font-bold font-serif mb-5 flex items-center gap-2 text-stone-800">
              <span class="p-1.5 bg-amber-50 rounded text-amber-600">💬</span> 用户故事
            </h3>
            <div class="space-y-3">
              <div v-for="s in stories" :key="s.id" class="bg-stone-50 rounded-xl p-4 border border-stone-100 shadow-inner">
                <div class="flex justify-between items-center mb-2">
                  <span class="font-bold text-stone-800 text-sm">{{ s.publisher_name }}</span>
                  <span class="text-[10px] text-stone-400 font-mono">{{ s.created_at }}</span>
                </div>
                <div class="text-sm text-stone-600 leading-relaxed whitespace-pre-wrap">{{ s.content }}</div>
              </div>
              <div v-if="stories.length === 0" class="text-stone-400 text-sm italic py-2">分享你与非遗的故事...</div>
            </div>
          </section>
        </div>

        <div class="lg:col-span-4 space-y-6">
          <div class="bg-white rounded-2xl border border-stone-200 shadow-sm overflow-hidden flex flex-col transition-all duration-300" :class="aiOpen ? 'h-[640px]' : 'h-auto'">
            <button class="w-full p-5 flex items-center justify-between hover:bg-stone-50 transition" @click="aiOpen = !aiOpen">
              <div class="flex items-center gap-2">
                <span class="text-xl">🤖</span>
                <div class="text-left">
                  <h3 class="text-lg font-bold font-serif text-stone-800 leading-tight">AI 非遗对话助手</h3>
                  <span class="text-[10px] text-stone-400 uppercase tracking-widest font-bold">Smart Assistant</span>
                </div>
              </div>
              <span class="text-xs font-medium px-2 py-1 bg-stone-100 rounded text-stone-500">{{ aiOpen ? '收起' : '展开问答' }}</span>
            </button>

            <div v-if="aiOpen" class="flex-1 flex flex-col min-h-0 bg-stone-50/50">
              <div class="flex-1 overflow-y-auto p-4 space-y-4 custom-scrollbar">
                <div v-if="aiMessages.length === 0 && !aiLoading" class="text-center py-8">
                  <div class="text-3xl mb-2 opacity-20">💬</div>
                  <p class="text-xs text-stone-400 px-6">支持联网搜索最新动态及深度文化解析</p>
                </div>

                <div
                    v-for="(m, idx) in aiMessages"
                    :key="idx"
                    class="flex flex-col animate-fade"
                    :class="m.role === 'user' ? 'items-end' : 'items-start'"
                >
                  <div
                      class="max-w-[95%] px-4 py-3 rounded-2xl text-sm leading-relaxed"
                      :class="m.role === 'user' ? 'bg-red-800 text-white rounded-tr-none shadow-md' : 'bg-white text-stone-700 border border-stone-200 rounded-tl-none shadow-sm'"
                  >
                    {{ m.content }}
                  </div>
                </div>

                <div v-if="aiLoading" class="flex justify-start">
                  <div class="bg-white border border-stone-200 px-4 py-3 rounded-2xl rounded-tl-none flex items-center gap-2">
                    <span class="w-1.5 h-1.5 bg-stone-300 rounded-full animate-bounce"></span>
                    <span class="w-1.5 h-1.5 bg-stone-300 rounded-full animate-bounce" style="animation-delay: 0.2s"></span>
                    <span class="w-1.5 h-1.5 bg-stone-300 rounded-full animate-bounce" style="animation-delay: 0.4s"></span>
                  </div>
                </div>

                <div v-if="aiSources.length > 0 && !aiLoading" class="mt-2 space-y-2 animate-fade">
                  <div class="flex items-center gap-2">
                    <span class="text-[10px] font-black text-blue-600 uppercase tracking-tighter">联网检索依据</span>
                    <div class="h-[1px] flex-1 bg-blue-100"></div>
                  </div>
                  <div class="space-y-2 w-full">
                    <div v-for="(s, i) in aiSources" :key="i" class="w-full bg-white border border-blue-50 rounded-xl p-2.5 hover:shadow-md transition group">
                      <div class="flex items-start gap-2">
                        <span class="text-sm mt-0.5">{{ s.url ? '🌐' : '📂' }}</span>
                        <div class="flex-1 min-w-0">
                          <div class="font-bold text-[11px] text-stone-800 truncate mb-0.5 group-hover:text-blue-700 transition">
                            {{ s.title || s.project_name || '参考来源' }}
                          </div>
                          <p v-if="s.snippet" class="text-[10px] text-stone-500 leading-normal mb-1">
                            {{ s.snippet.length > 20 ? s.snippet.slice(0, 20) + '...' : s.snippet }}
                          </p>
                          <a
                              v-if="s.url"
                              :href="s.url"
                              target="_blank"
                              rel="noopener noreferrer"
                              class="inline-flex items-center text-[10px] font-bold text-blue-600 hover:text-blue-800 transition gap-1"
                          >
                            证据链接 <span class="text-[8px]">↗</span>
                          </a>
                          <span v-else class="text-[10px] text-indigo-500 font-medium bg-indigo-50 px-1.5 py-0.5 rounded">
                            内部知识库
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <div class="p-4 bg-white border-t border-stone-200">
                <div class="flex gap-2">
                  <input
                      v-model="aiInput"
                      type="text"
                      placeholder="输入问题，支持联网搜索..."
                      class="flex-1 bg-stone-100 border border-transparent rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:bg-white focus:border-red-800 transition"
                      @keyup.enter="sendAiChat"
                  />
                  <button
                      class="bg-red-800 text-white w-10 h-10 rounded-xl flex items-center justify-center hover:bg-red-900 transition disabled:opacity-40"
                      :disabled="aiLoading || !aiInput.trim()"
                      @click="sendAiChat"
                  >
                    <span class="text-lg">➔</span>
                  </button>
                </div>
              </div>
            </div>
          </div>

          <div class="bg-stone-50 p-5 rounded-2xl border border-stone-200 sticky top-6">
            <h3 class="text-lg font-bold font-serif mb-6 flex items-center gap-2 text-stone-800">
              <span class="text-amber-600">⏳</span> 历史流变
            </h3>
            <div v-if="timeline.length === 0" class="text-stone-400 text-sm italic pl-1">暂无时间轴记录</div>
            <div v-else class="relative border-l border-stone-200 ml-2 space-y-6">
              <div v-for="(item, idx) in timeline" :key="item.id" class="relative pl-5">
                <div class="absolute w-2.5 h-2.5 rounded-full -left-[5px] top-1 border-2" :class="idx === timeline.length - 1 ? 'bg-red-600 border-red-50' : 'bg-stone-300 border-stone-50'"/>
                <h4 class="font-bold text-sm" :class="idx === timeline.length - 1 ? 'text-red-800' : 'text-stone-800'">{{ item.event_time }}</h4>
                <p class="text-xs mt-1 leading-snug whitespace-pre-wrap" :class="idx === timeline.length - 1 ? 'text-stone-700 font-medium' : 'text-stone-500'">{{ item.event_content }}</p>
                <a v-if="item.source_url" :href="item.source_url" target="_blank" rel="noopener noreferrer" class="text-[10px] text-red-800 hover:underline mt-1.5 inline-block font-medium">参考来源 →</a>
              </div>
            </div>
            <div class="mt-8 pt-5 border-t border-stone-200">
              <span class="block mb-2 text-[10px] uppercase tracking-widest font-bold text-stone-400">纠错贡献榜</span>
              <div class="flex flex-wrap gap-1 text-stone-600 text-xs">{{ (detail?.approved_corrector_names || []).join('、') || '虚位以待' }}</div>
            </div>
          </div>
        </div>
      </div>

      <div v-if="ugcModalOpen" class="fixed inset-0 bg-stone-900/60 backdrop-blur-sm flex items-center justify-center z-50 px-4">
        <div class="bg-white rounded-2xl border border-stone-200 shadow-2xl w-full max-w-lg p-6">
          <div class="flex items-start justify-between mb-4">
            <h2 class="text-xl font-bold font-serif text-stone-900">{{ ugcMode === 'correction' ? '提供反馈' : '提交故事' }}</h2>
            <button class="text-stone-400 hover:text-stone-900 transition text-xl" @click="closeUgc">✕</button>
          </div>
          <div v-if="ugcMode === 'story'" class="mb-3 flex items-center gap-3">
            <label class="text-xs text-stone-500">发布方式</label>
            <select v-model="ugcIsPublic" class="text-xs border border-stone-200 rounded-lg px-2 py-1 bg-white">
              <option :value="0">匿名发布</option>
              <option :value="1">公开发布</option>
            </select>
          </div>
          <textarea v-model="ugcText" class="w-full h-32 bg-stone-50 border border-stone-100 rounded-xl p-3 text-sm focus:border-red-800 focus:outline-none placeholder:text-stone-300" :placeholder="ugcMode === 'correction' ? '请描述发现的问题或建议改进点' : '分享你与该非遗项目的故事…'"></textarea>
          <div class="mt-6 flex justify-end gap-2">
            <button class="px-4 py-2 rounded-lg border border-stone-200 text-stone-600 text-xs font-medium" :disabled="submittingUgc" @click="closeUgc">取消</button>
            <button class="px-6 py-2 rounded-lg bg-red-800 text-white text-xs font-bold hover:bg-red-900 shadow active:scale-95" :disabled="submittingUgc" @click="submitUgc">{{ submittingUgc ? '提交中…' : '确认提交' }}</button>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
.tab-content { display: none; animation: fadeIn 0.4s ease-out; }
.tab-content.active { display: block; }
.animate-fade { animation: fadeIn 0.3s ease-out forwards; }
.custom-scrollbar::-webkit-scrollbar { width: 4px; }
.custom-scrollbar::-webkit-scrollbar-track { background: transparent; }
.custom-scrollbar::-webkit-scrollbar-thumb { background: #e7e5e4; border-radius: 10px; }
</style>
