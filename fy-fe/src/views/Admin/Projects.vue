<script setup>
import { ref, watch } from 'vue'
import { http } from '@/api/http'
import { useUserStore } from '@/stores/user'
import ProjectSearchPicker from '@/components/ProjectSearchPicker.vue'
import PageBackLink from '@/components/PageBackLink.vue'

const userStore = useUserStore()

const mode = ref('create') // create | update
const submitting = ref(false)
const loadingForm = ref(false)
const errorMsg = ref('')
const successMsg = ref('')

const selectedProject = ref(null)

// 表单字段
const projectSeq = ref('')
const projectCode = ref('')
const name = ref('')
const title = ref('')
const category = ref('')
const publishTime = ref('')
const type = ref('')
const region = ref('')
const declareArea = ref('')
const protectUnit = ref('')
const image = ref('')
const content = ref('')

// 可视化动态列表
const newsList = ref([])

function addNewsItem() {
  newsList.value.push({ title: '', url: '' })
}

function removeNewsItem(index) {
  newsList.value.splice(index, 1)
}

function cleanStr(v) {
  const s = String(v ?? '').trim()
  return s || undefined
}

function resetForm() {
  projectSeq.value = ''; projectCode.value = ''; name.value = ''; title.value = '';
  category.value = ''; publishTime.value = ''; type.value = ''; region.value = '';
  declareArea.value = ''; protectUnit.value = ''; image.value = ''; content.value = '';
  newsList.value = []
}

watch(mode, (m) => {
  if (m === 'create') {
    selectedProject.value = null
    resetForm()
  }
})

async function loadProjectIntoForm() {
  const id = selectedProject.value?.id
  if (!id) {
    errorMsg.value = '请先搜索并选择要更新的项目'
    return
  }
  errorMsg.value = ''; successMsg.value = ''; loadingForm.value = true
  try {
    const { data } = await http.get(`/explore/${id}`, { params: { user_id: userStore.userId } })
    const d = data?.data
    if (!d) {
      errorMsg.value = '无法读取该项目'
      return
    }
    // 将详情写回到对应的框里
    projectSeq.value = d.project_seq != null ? String(d.project_seq) : ''
    projectCode.value = d.project_code ?? ''
    name.value = d.name ?? ''
    title.value = d.title ?? ''
    category.value = d.category ?? ''
    publishTime.value = d.publish_time ?? ''
    type.value = d.type ?? ''
    region.value = d.region ?? ''
    declareArea.value = d.declare_area ?? ''
    protectUnit.value = d.protect_unit ?? ''
    image.value = d.image ?? ''
    content.value = d.content ?? ''
    newsList.value = Array.isArray(d.related_news) ? JSON.parse(JSON.stringify(d.related_news)) : []

    successMsg.value = '资料已载入，请在下方修改'
  } catch (e) {
    errorMsg.value = '载入失败'
  } finally {
    loadingForm.value = false
  }
}

async function handleAction() {
  if (mode.value === 'create') await submitCreate()
  else await submitUpdate()
}

async function submitCreate() {
  errorMsg.value = ''; successMsg.value = ''
  const payload = getPayload()

  if (!payload.project_code || !payload.name || !payload.category || !payload.content) {
    errorMsg.value = '请填写带 * 的必填项'
    window.scrollTo({ top: 0, behavior: 'smooth' })
    return
  }

  submitting.value = true
  try {
    const { data: res } = await http.post('/admin/projects', payload)
    if (res?.code === 200) {
      successMsg.value = '创建成功'
      resetForm()
    } else {
      errorMsg.value = res?.message || '创建失败'
    }
  } catch (e) {
    errorMsg.value = '网络请求失败'
  } finally {
    submitting.value = false
  }
}

async function submitUpdate() {
  const pid = selectedProject.value?.id
  if (!pid) return
  submitting.value = true
  try {
    const { data: res } = await http.put(`/admin/projects/${pid}`, getPayload())
    if (res?.code === 200) successMsg.value = '更新成功'
    else errorMsg.value = res?.message || '更新失败'
  } catch (e) {
    errorMsg.value = '更新失败'
  } finally {
    submitting.value = false
  }
}

function getPayload() {
  return {
    project_seq: projectSeq.value ? Number(projectSeq.value) : undefined,
    project_code: cleanStr(projectCode.value),
    name: cleanStr(name.value),
    title: cleanStr(title.value),
    category: cleanStr(category.value),
    publish_time: cleanStr(publishTime.value),
    type: cleanStr(type.value),
    region: cleanStr(region.value),
    declare_area: cleanStr(declareArea.value),
    protect_unit: cleanStr(protectUnit.value),
    image: cleanStr(image.value),
    content: cleanStr(content.value),
    related_news_count: newsList.value.length,
    related_news: newsList.value.filter(n => n.title || n.url),
  }
}
</script>

<template>
  <div class="page-root max-w-4xl mx-auto px-5 pb-12 pt-0">
    <PageBackLink :to="{ name: 'admin' }" />
    <header class="flex justify-between items-end mb-8 border-b border-stone-200 pb-6">
      <div>
        <h1 class="text-2xl font-black text-stone-900 font-serif">非遗档案管理</h1>
        <p class="text-stone-500 text-sm mt-1">录入或编辑项目档案，请确保关键信息准确无误。</p>
      </div>
      <div class="mode-toggle bg-stone-100 p-1 rounded-xl flex">
        <button @click="mode = 'create'" class="mode-btn" :class="{ active: mode === 'create' }">新增</button>
        <button @click="mode = 'update'" class="mode-btn" :class="{ active: mode === 'update' }">编辑</button>
      </div>
    </header>

    <main class="flex flex-col gap-8">
      <section v-if="mode === 'update'" class="island update-search-box animate-fade">
        <label class="section-label">第一步：定位项目</label>
        <div class="flex gap-3 items-start">
          <ProjectSearchPicker v-model="selectedProject" class="flex-1" lock-when-selected />
          <button @click="loadProjectIntoForm" :disabled="!selectedProject || loadingForm" class="btn-load">
            {{ loadingForm ? '读取中...' : '载入数据' }}
          </button>
        </div>
      </section>

      <section class="island">
        <div class="island-header">
          <span class="accent-line"></span>
          <h3 class="island-title">基础与分类信息</h3>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div class="field-item">
            <span class="field-label">项目代码 *</span>
            <input v-model="projectCode" class="input-primary" placeholder="如: I-1" />
          </div>
          <div class="field-item">
            <span class="field-label">项目名称 *</span>
            <input v-model="name" class="input-primary" placeholder="完整名称" />
          </div>
          <div class="field-item">
            <span class="field-label">项目序号</span>
            <input v-model="projectSeq" class="input-primary" placeholder="数字序号" />
          </div>
          <div class="field-item">
            <span class="field-label">项目类别 *</span>
            <input v-model="category" class="input-primary" placeholder="如：传统技艺" />
          </div>
          <div class="field-item">
            <span class="field-label">申报地区</span>
            <input v-model="declareArea" class="input-primary" placeholder="如：陕西省" />
          </div>
          <div class="field-item">
            <span class="field-label">所属地域</span>
            <input v-model="region" class="input-primary" placeholder="具体行政规划" />
          </div>
        </div>
      </section>

      <section class="island">
        <div class="island-header">
          <span class="accent-line"></span>
          <h3 class="island-title">内容详情</h3>
        </div>
        <div class="flex flex-col gap-6">
          <div class="field-item">
            <span class="field-label">展示标题</span>
            <input v-model="title" class="input-primary" placeholder="用于档案展示的简短标题" />
          </div>
          <div class="field-item">
            <span class="field-label">核心内容描述 *</span>
            <textarea v-model="content" class="textarea-primary" rows="8" placeholder="详细背景、历史与文化价值..."></textarea>
          </div>
        </div>
      </section>

      <section class="island">
        <div class="island-header">
          <span class="accent-line"></span>
          <h3 class="island-title">管理信息</h3>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div class="field-item">
            <span class="field-label">保护单位</span>
            <input v-model="protectUnit" class="input-primary" placeholder="负责机构名称" />
          </div>
          <div class="field-item">
            <span class="field-label">项目级别</span>
            <input v-model="type" class="input-primary" placeholder="国家级 / 省级 / 市级" />
          </div>
          <div class="field-item">
            <span class="field-label">公布时间</span>
            <input v-model="publishTime" class="input-primary" placeholder="YYYY-MM-DD" />
          </div>
          <div class="field-item">
            <span class="field-label">封面图片 URL</span>
            <input v-model="image" class="input-primary" placeholder="https://..." />
            <div v-if="image" class="mt-2 text-xs text-stone-400">预览：<img :src="image" class="h-20 rounded-lg mt-1 border" /></div>
          </div>
        </div>
      </section>

      <section class="island">
        <div class="island-header">
          <span class="accent-line"></span>
          <h3 class="island-title">相关新闻动态</h3>
        </div>
        <div class="news-container">
          <div v-for="(item, index) in newsList" :key="index" class="news-row animate-fade">
            <div class="news-inputs">
              <input v-model="item.title" class="input-mini" placeholder="新闻标题" />
              <input v-model="item.url" class="input-mini" placeholder="链接地址" />
            </div>
            <button @click="removeNewsItem(index)" class="btn-del-row">删除</button>
          </div>
          <button @click="addNewsItem" class="btn-add-row">+ 添加一条相关动态</button>
          <div v-if="newsList.length === 0" class="empty-news">暂无动态，点击上方按钮添加</div>
        </div>
      </section>

      <section class="action-footer mt-4">
        <div class="flex items-center justify-between p-6 island border-stone-200">
          <div class="status-tips">
            <span v-if="errorMsg" class="text-red-600 font-bold animate-pulse">⚠️ {{ errorMsg }}</span>
            <span v-else-if="successMsg" class="text-green-600 font-bold">✅ {{ successMsg }}</span>
            <span v-else class="text-stone-400 text-sm">请检查信息填写完整后提交</span>
          </div>
          <button
              @click="handleAction"
              :disabled="submitting"
              class="btn-submit-final"
          >
            <span v-if="submitting" class="loader-white"></span>
            {{ mode === 'create' ? '创建非遗档案' : '保存修改内容' }}
          </button>
        </div>
      </section>
    </main>
  </div>
</template>

<style scoped>
.page-root { background-color: #fafaf9; min-height: 100vh; }
.mode-btn { padding: 0.4rem 1.5rem; border-radius: 0.6rem; font-size: 0.85rem; font-weight: 800; color: #78716c; transition: 0.2s; border: none; cursor: pointer; }
.mode-btn.active { background: white; color: #991b1b; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }

.island { background: white; border: 1px solid #e7e5e4; border-radius: 1.25rem; padding: 2rem; box-shadow: 0 1px 3px rgba(0,0,0,0.02); }
.island-header { display: flex; align-items: center; gap: 0.75rem; margin-bottom: 2rem; }
.accent-line { width: 4px; height: 1.4rem; background: #991b1b; border-radius: 2px; }
.island-title { font-size: 1.15rem; font-weight: 900; color: #1c1917; font-family: ui-serif, serif; }

.section-label { font-size: 0.75rem; font-weight: 800; color: #a8a29e; margin-bottom: 0.75rem; display: block; }
.field-label { font-size: 0.85rem; font-weight: 700; color: #44403c; margin-bottom: 0.5rem; display: block; }
.input-primary, .textarea-primary { width: 100%; background: #fdfdfc; border: 1px solid #e7e5e4; border-radius: 0.75rem; padding: 0.75rem 1rem; font-size: 0.95rem; transition: 0.2s; outline: none; }
.input-primary:focus, .textarea-primary:focus { border-color: #991b1b; box-shadow: 0 0 0 4px rgba(153, 27, 27, 0.05); background: white; }

.news-row { display: flex; gap: 1rem; margin-bottom: 1rem; align-items: flex-start; }
.news-inputs { flex: 1; display: grid; grid-template-columns: 1fr 1fr; gap: 0.75rem; }
.input-mini { background: #f9f8f7; border: 1px solid #e7e5e4; padding: 0.6rem 0.8rem; border-radius: 0.6rem; font-size: 0.9rem; outline: none; }
.btn-del-row { color: #ef4444; font-size: 0.8rem; font-weight: 700; margin-top: 0.6rem; cursor: pointer; background: none; border: none; }
.btn-add-row { width: 100%; padding: 0.75rem; border: 2px dashed #e7e5e4; color: #78716c; border-radius: 0.75rem; font-weight: 700; font-size: 0.9rem; cursor: pointer; transition: 0.2s; }
.btn-add-row:hover { border-color: #991b1b; color: #991b1b; background: #fff1f2; }
.empty-news { text-align: center; color: #a8a29e; padding: 2rem; font-size: 0.9rem; }

.btn-submit-final { background: #991b1b; color: white; padding: 0.8rem 2.5rem; border-radius: 0.75rem; font-weight: 800; font-size: 1.05rem; transition: 0.2s; cursor: pointer; border: none; display: flex; align-items: center; gap: 0.5rem; }
.btn-submit-final:hover { background: #7f1d1d; transform: translateY(-2px); box-shadow: 0 4px 12px rgba(153, 27, 27, 0.2); }
.btn-submit-final:disabled { background: #d6d3d1; transform: none; box-shadow: none; cursor: not-allowed; }

.btn-load { background: #fffbeb; border: 1px solid #fde68a; color: #92400e; padding: 0.75rem 1.5rem; border-radius: 0.75rem; font-weight: 800; cursor: pointer; }
.loader-white { width: 1rem; height: 1rem; border: 2px solid rgba(255,255,255,0.3); border-top-color: white; border-radius: 50%; animation: spin 0.8s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
@keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
.animate-fade { animation: fadeIn 0.3s ease-out; }
</style>
