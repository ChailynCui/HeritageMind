<script setup>
import { computed, ref, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { http } from '@/api/http'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const projectId = computed(() => Number(route.query.projectId || 0))

const styleConfigs = {
  '种草笔记风': { scene: '朋友圈 / 社交媒体分享', desc: '善用表情符号、惊叹号，极具感染力。', icon: '📸', bg: 'bg-pink-50', badge: 'text-pink-700' },
  '治愈暖心风': { scene: '心情分享 / 极简海报', desc: '文字细腻柔和，散文诗般的叙述感。', icon: '🌱', bg: 'bg-green-50', badge: 'text-green-700' },
  '幽默段子风': { scene: '年轻化短视频 / 创意科普', desc: '用现代梗解释传统非遗，消解沉重感。', icon: '🤣', bg: 'bg-yellow-50', badge: 'text-yellow-700' },
  '深夜电台风': { scene: '播客文案 / 短视频配音', desc: '注重环境描写与情感共鸣，画面感极强。', icon: '🌙', bg: 'bg-indigo-50', badge: 'text-indigo-700' },
  '平行时空风': { scene: '沉浸式互动 / 角色扮演脚本', desc: '以第一人称视角带入，开启时空穿梭。', icon: '⏳', bg: 'bg-purple-50', badge: 'text-purple-700' },
  '纪录片解说风': { scene: '高品质短片 / 正式汇报展示', desc: '庄重而不失深情，措辞严谨宏大。', icon: '🎥', bg: 'bg-stone-100', badge: 'text-stone-700' },
  '科普百科风': { scene: '知识科普 / 教育推文', desc: '降低认知门槛，理解背后的原理与逻辑。', icon: '🧐', bg: 'bg-blue-50', badge: 'text-blue-700' },
  '童话冒险风': { scene: '儿童绘本 / 睡前故事', desc: '将非遗元素赋予生命，开启童趣冒险。', icon: '🦄', bg: 'bg-orange-50', badge: 'text-orange-700' }
}

const styleOptions = Object.keys(styleConfigs)
const selectedStyle = ref(styleOptions[0])
const currentStyleInfo = computed(() => styleConfigs[selectedStyle.value])

const projectLoading = ref(false)
const projectDetail = ref(null)

// --- 多轮生成核心状态 ---
const drafts = ref([]) // 存放 { content, style, prompt }
const currentDraftIndex = ref(-1)
const promptInput = ref('')
// ----------------------

async function fetchProjectDetail() {
  if (!projectId.value) return
  projectLoading.value = true
  try {
    const { data } = await http.get(`/explore/${projectId.value}`, { params: { user_id: userStore.userId } })
    projectDetail.value = data?.data ?? null
  } catch (e) {
    console.error(e)
  } finally {
    projectLoading.value = false
  }
}

const loading = ref(false)
const errorText = ref('')
const saveOk = ref(false)
const tone = ref(70)

const generated = computed(() => drafts.value[currentDraftIndex.value]?.content || '')

watch(projectId, () => {
  drafts.value = []
  currentDraftIndex.value = -1
  saveOk.value = false
  promptInput.value = ''
  if (projectId.value) fetchProjectDetail()
}, { immediate: true })

async function generate() {
  loading.value = true
  errorText.value = ''; saveOk.value = false

  // 如果当前已有内容，则作为 source_content 传入进行“改写”
  const sourceContent = drafts.value[currentDraftIndex.value]?.content || undefined

  try {
    const { data: res } = await http.post('/ai/generate', {
      user_id: userStore.userId,
      project_id: projectId.value,
      generation_style: selectedStyle.value,
      prompt: promptInput.value || undefined,
      source_content: sourceContent,
      max_chars: 700,
    })

    const newContent = res?.data?.generated_content ?? ''
    if (newContent) {
      drafts.value.push({
        content: newContent,
        style: selectedStyle.value,
        prompt: promptInput.value
      })
      currentDraftIndex.value = drafts.value.length - 1
      promptInput.value = '' // 清空当前指令
    }
  } catch (e) {
    errorText.value = '生成失败'
  } finally {
    loading.value = false
  }
}

async function saveGenerated() {
  if (!generated.value) return
  try {
    await http.post('/ai/generated-contents', {
      user_id: userStore.userId,
      project_id: projectId.value,
      generation_type: selectedStyle.value,
      content: generated.value,
    })
    saveOk.value = true
  } catch (e) {
    window.alert('保存失败')
  }
}

const picking = computed(() => !projectId.value)
const searchKeyword = ref('')
const projectItems = ref([])

async function fetchProjects() {
  try {
    const { data } = await http.get('/explore/projects', {
      params: { keyword: searchKeyword.value, page: 1, pageSize: 9 },
    })
    projectItems.value = data?.data?.list || []
  } catch (e) {}
}

function chooseProject(id) {
  router.push({ query: { ...route.query, projectId: String(id) } })
}

function clearProject() {
  const q = { ...route.query }; delete q.projectId
  router.push({ query: q })
}

onMounted(() => { if (picking.value) fetchProjects() })
</script>

<template>
  <div class="max-w-6xl mx-auto px-5 py-6 font-sans">
    <header class="mb-8 flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
      <div class="space-y-1">
        <div class="flex items-center gap-3">
          <h1 class="text-3xl font-bold font-serif text-stone-900 tracking-tight">AI 重构中心</h1>
          <span class="bg-red-800 text-white text-[10px] font-bold px-2 py-0.5 rounded shadow-sm">INTELLIGENT</span>
        </div>
        <p class="text-stone-500 text-lg font-light leading-snug">基于专业非遗语料的智能文案创作</p>
      </div>

      <div class="flex items-center gap-2 w-full md:w-auto">
        <div v-if="!picking && projectDetail" class="flex-1 md:flex-none bg-white px-4 py-2 rounded-lg border border-red-800 flex items-center gap-2 shadow-sm">
          <span class="text-[10px] font-bold text-red-800 uppercase">正在重构:</span>
          <span class="text-sm font-bold text-stone-900 font-serif">{{ projectDetail.name }}</span>
          <button @click="clearProject" class="text-stone-300 hover:text-red-800 ml-1 transition">✕</button>
        </div>
        <button
            class="flex-1 md:flex-none bg-white text-stone-600 px-4 py-2 rounded-lg border border-stone-200 hover:bg-stone-50 font-medium text-sm transition shadow-sm active:scale-95"
            @click="router.push({ name: 'ai-history' })"
        >
          📜 创作历史
        </button>
      </div>
    </header>

    <div v-if="picking" class="space-y-6 animate-fade">
      <div class="bg-white p-6 rounded-2xl border border-stone-200 shadow-sm">
        <div class="flex flex-col md:flex-row gap-4">
          <input
              v-model="searchKeyword"
              type="text"
              placeholder="输入非遗项目名称..."
              class="flex-1 bg-stone-50 border border-stone-100 rounded-xl px-4 py-3 text-sm focus:border-red-800 focus:outline-none placeholder:text-stone-300 transition shadow-inner"
              @keyup.enter="fetchProjects"
          />
          <button @click="fetchProjects" class="bg-red-800 text-white px-8 py-3 rounded-xl font-bold text-sm hover:bg-red-900 transition shadow-md active:scale-95">
            检索项目
          </button>
        </div>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div v-for="p in projectItems" :key="p.id"
             class="bg-white p-5 rounded-2xl border border-stone-200 shadow-sm hover:shadow-md transition-all group"
        >
          <div class="flex justify-between items-start mb-4">
            <span class="bg-stone-100 text-stone-500 text-[10px] font-bold px-2 py-0.5 rounded tracking-widest">{{ p.category }}</span>
            <span class="text-stone-400 text-xs font-light italic">📍 {{ p.region }}</span>
          </div>
          <h4 class="text-lg font-bold font-serif text-stone-900 mb-6 tracking-tight">{{ p.name }}</h4>
          <button
              @click="chooseProject(p.id)"
              class="w-full bg-stone-50 text-stone-600 py-2 rounded-lg text-xs font-bold border border-transparent group-hover:border-red-800 group-hover:bg-white group-hover:text-red-800 transition shadow-sm"
          >
            开始创作
          </button>
        </div>
      </div>
    </div>

    <div v-else class="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start animate-fade">
      <aside class="lg:col-span-4 space-y-6">
        <section class="bg-white p-5 rounded-2xl border border-stone-200 shadow-sm">
          <h3 class="text-lg font-bold font-serif mb-5 flex items-center gap-2 text-stone-800">
            <span class="p-1.5 bg-red-50 rounded text-red-800 text-sm">⚙️</span> 风格设定
          </h3>

          <div class="space-y-5">
            <div class="flex flex-col border-b border-stone-50 pb-2">
              <span class="text-stone-400 text-[12px] mb-1 uppercase tracking-widest font-bold">文字风格</span>
              <select v-model="selectedStyle" class="font-medium text-sm bg-transparent focus:outline-none cursor-pointer">
                <option v-for="s in styleOptions" :key="s">{{ s }}</option>
              </select>
            </div>

            <div :class="['p-4 rounded-xl border border-stone-50 transition-colors', currentStyleInfo.bg]">
              <div class="flex items-center gap-2 mb-2">
                <span class="text-xl">{{ currentStyleInfo.icon }}</span>
                <span :class="['text-[12px] font-bold uppercase tracking-widest', currentStyleInfo.badge]">场景：{{ currentStyleInfo.scene }}</span>
              </div>
              <p class="text-xs text-stone-600 leading-relaxed font-light">{{ currentStyleInfo.desc }}</p>
            </div>

            <div class="space-y-2">
              <span class="text-stone-400 text-[12px] uppercase tracking-widest font-bold">补充要求 (可选)</span>
              <textarea
                  v-model="promptInput"
                  placeholder="例如：开头更有画面感 / 再凝练一点..."
                  class="w-full bg-stone-50 border border-stone-100 rounded-xl px-3 py-2 text-xs focus:border-red-800 focus:outline-none resize-none h-20"
              ></textarea>
            </div>

            <button
                class="w-full bg-red-800 text-white py-3 rounded-xl font-bold text-sm shadow hover:bg-red-900 transition active:scale-95 disabled:opacity-50"
                :disabled="loading"
                @click="generate"
            >
              <span v-if="loading">{{ currentDraftIndex === -1 ? '正在重塑非遗语料...' : '正在迭代文案...' }}</span>
              <span v-else>{{ currentDraftIndex === -1 ? '✨ 开启创作' : '🔄 继续迭代改写' }}</span>
            </button>
          </div>
        </section>

        <section v-if="drafts.length > 0" class="bg-white p-5 rounded-2xl border border-stone-200 shadow-sm animate-fade">
          <h3 class="text-xs font-bold uppercase tracking-widest text-stone-400 mb-4 flex justify-between">
            <span>创作历程</span>
            <span>{{ drafts.length }} 个版本</span>
          </h3>
          <div class="space-y-2 max-h-48 overflow-y-auto pr-2 custom-scrollbar">
            <button
                v-for="(draft, idx) in drafts" :key="idx"
                @click="currentDraftIndex = idx"
                :class="['w-full text-left p-3 rounded-lg text-xs transition border',
                currentDraftIndex === idx ? 'bg-red-50 border-red-200 text-red-900 font-bold' : 'bg-stone-50 border-transparent text-stone-500 hover:bg-stone-100']"
            >
              <div class="flex justify-between mb-1">
                <span>版本 {{ idx + 1 }}</span>
                <span>{{ draft.style }}</span>
              </div>
              <p class="truncate opacity-60 font-normal">{{ draft.prompt || '初始生成' }}</p>
            </button>
          </div>
        </section>

        <section class="bg-stone-900 p-5 rounded-2xl text-white shadow-lg">
          <h3 class="text-xs font-bold font-serif mb-3 flex items-center gap-2 text-amber-500">
            🛡️ 文化可信度保障
          </h3>
          <p class="text-[10px] text-stone-400 leading-relaxed font-light">
            系统已优先保护核心技艺描述与史实数据，确保创作内容在符合审美风格的同时，不偏离文化本源。
          </p>
        </section>
      </aside>

      <main class="lg:col-span-8">
        <section class="bg-white min-h-[580px] rounded-2xl border border-stone-200 shadow-sm flex flex-col relative overflow-hidden">
          <div class="p-5 border-b border-stone-50 flex justify-between items-center">
            <h3 class="text-lg font-bold font-serif flex items-center gap-2 text-stone-800">
              <span class="p-1.5 bg-amber-50 rounded text-amber-600 text-sm">✍️</span>
              生成结果 <span v-if="currentDraftIndex !== -1" class="text-sm font-normal text-stone-400 ml-2">v{{ currentDraftIndex + 1 }}</span>
            </h3>
            <div v-if="generated" class="flex items-center gap-2">
              <button @click="navigator.clipboard.writeText(generated)" class="text-xs text-stone-500 hover:text-stone-800 font-medium px-2 py-1 transition">复制</button>
              <button
                  @click="saveGenerated"
                  class="bg-stone-900 text-white px-4 py-1.5 rounded-lg text-xs font-bold hover:bg-stone-800 shadow transition active:scale-95"
              >
                保存此版馆藏
              </button>
            </div>
          </div>

          <div class="flex-1 p-8 md:p-12">
            <div v-if="loading" class="absolute inset-0 bg-white/80 backdrop-blur-[2px] z-10 flex flex-col items-center justify-center space-y-4">
              <div class="w-10 h-10 border-2 border-stone-100 border-t-red-800 rounded-full animate-spin"></div>
              <p class="text-stone-400 text-sm font-serif italic">正在将非遗记忆编织成文...</p>
            </div>

            <div v-if="!loading && !generated" class="h-full flex flex-col items-center justify-center text-center opacity-30 space-y-4">
              <div class="text-5xl">✍️</div>
              <p class="font-serif text-stone-500">请在左侧配置参数以启动 AI</p>
            </div>

            <div v-if="generated" class="animate-fade-in">
              <article class="generated-content-text">
                {{ generated }}
              </article>

              <div v-if="saveOk" class="mt-8 flex items-center gap-2 text-green-700 bg-green-50 px-4 py-2 rounded-lg border border-green-100 w-fit animate-bounce">
                <span class="text-xs font-bold">✓ 已存入创作档案</span>
              </div>
            </div>
          </div>
        </section>
      </main>
    </div>
  </div>
</template>

<style scoped>
.font-serif { font-family: ui-serif, Georgia, serif; }
.font-sans { font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; }

/* 针对 AI 生成内容的特定样式优化 */
.generated-content-text {
  font-family: ui-serif, Georgia, serif;
  font-size: 1.15rem; /* 调小字号，原为 2xl */
  line-height: 1.8;   /* 舒适的行高 */
  color: #1c1917;    /* stone-900 */
  white-space: pre-wrap;
  letter-spacing: 0.01em;
  /* 取消原有的 italic，改为更沉稳的视觉表现 */
  font-style: normal;
}

/* 如果需要保留一点点的“引用感”，可以使用轻微的左侧边框或淡色字，但这里按要求主要处理字体大小和倾斜 */
.generated-content-text::before {
  content: "“";
  font-size: 2rem;
  color: #e7e5e4;
  line-height: 0;
  vertical-align: sub;
  margin-right: 0.2rem;
}
.generated-content-text::after {
  content: "”";
  font-size: 2rem;
  color: #e7e5e4;
  line-height: 0;
  vertical-align: sub;
  margin-left: 0.2rem;
}

@keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
@keyframes fadeInSimple { from { opacity: 0; } to { opacity: 1; } }
.animate-fade { animation: fadeIn 0.4s ease-out; }
.animate-fade-in { animation: fadeInSimple 0.8s ease-in; }

.custom-scrollbar::-webkit-scrollbar { width: 4px; }
.custom-scrollbar::-webkit-scrollbar-track { background: transparent; }
.custom-scrollbar::-webkit-scrollbar-thumb { background: #e7e5e4; border-radius: 10px; }
</style>
