<script setup>
import { onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { http } from '@/api/http'
import ProjectSearchPicker from '@/components/ProjectSearchPicker.vue'
import PageBackLink from '@/components/PageBackLink.vue'

const router = useRouter()

/** 从详情页返回后仍保留当前项目；与「一轴一项目」的锁定交互配合 */
const TIMELINE_PROJECT_STORAGE_KEY = 'fy_admin_timeline_selected_project'

const selectedProject = ref(null)
const rows = ref([])
const loading = ref(false)
const saving = ref(false)
const dialogOpen = ref(false)
const dialogKind = ref('success')
const dialogText = ref('')

function openTimelineDialog(kind, text) {
  dialogKind.value = kind
  dialogText.value = text
  dialogOpen.value = true
}

function closeTimelineDialog() {
  dialogOpen.value = false
}

function cleanStr(v) {
  const s = String(v ?? '').trim()
  return s || undefined
}

function addRow() {
  rows.value.push({ event_time: '', event_content: '', source_url: '' })
}

function removeRow(i) {
  rows.value.splice(i, 1)
}

async function loadTimelineForProject(pid) {
  closeTimelineDialog()
  loading.value = true
  try {
    const { data: res } = await http.get(`/admin/projects/${pid}/timeline`)
    if (res?.code !== 200) {
      openTimelineDialog('error', res?.message || '加载时间轴失败')
      return
    }
    const list = res?.data?.timeline ?? []
    rows.value = list.map((r) => ({
      event_time: r.event_time ?? '',
      event_content: r.event_content ?? '',
      source_url: r.source_url ?? '',
    }))
  } catch (e) {
    openTimelineDialog(
      'error',
      e?.response?.data?.detail || '加载失败，请确认项目存在且已登录管理员账号'
    )
    console.error(e)
  } finally {
    loading.value = false
  }
}

watch(
  () => selectedProject.value?.id,
  (id) => {
    if (!id) {
      rows.value = []
      closeTimelineDialog()
      return
    }
    loadTimelineForProject(id)
  }
)

watch(
  selectedProject,
  (p) => {
    try {
      if (p?.id != null) {
        sessionStorage.setItem(
          TIMELINE_PROJECT_STORAGE_KEY,
          JSON.stringify({
            id: p.id,
            name: p.name ?? '',
            category: p.category ?? '',
            region: p.region ?? '',
            projectCode: p.projectCode,
          })
        )
      } else {
        sessionStorage.removeItem(TIMELINE_PROJECT_STORAGE_KEY)
      }
    } catch {
      /* ignore */
    }
  },
  { deep: true }
)

onMounted(() => {
  try {
    const raw = sessionStorage.getItem(TIMELINE_PROJECT_STORAGE_KEY)
    if (!raw) return
    const parsed = JSON.parse(raw)
    if (parsed == null || parsed.id == null) return
    selectedProject.value = {
      id: parsed.id,
      name: parsed.name ?? '',
      category: parsed.category ?? '',
      region: parsed.region ?? '',
      projectCode: parsed.projectCode,
    }
  } catch {
    /* ignore */
  }
})

async function saveTimeline() {
  closeTimelineDialog()
  const pid = selectedProject.value?.id
  if (!pid) {
    openTimelineDialog('error', '请先搜索并选择要维护的项目')
    return
  }

  const timeline = []
  for (let i = 0; i < rows.value.length; i++) {
    const r = rows.value[i]
    const et = String(r.event_time ?? '').trim()
    const ec = String(r.event_content ?? '').trim()
    if (!et || !ec) {
      openTimelineDialog('error', `第 ${i + 1} 条：时间与内容均不能为空`)
      return
    }
    const su = cleanStr(r.source_url)
    timeline.push({
      event_time: et,
      event_content: ec,
      source_url: su ?? null,
    })
  }

  saving.value = true
  try {
    const { data: res } = await http.put(`/admin/projects/${pid}/timeline`, { timeline })
    if (res?.code !== 200) {
      openTimelineDialog('error', res?.message || '保存失败')
      return
    }
    const list = res?.data?.timeline ?? []
    rows.value = list.map((r) => ({
      event_time: r.event_time ?? '',
      event_content: r.event_content ?? '',
      source_url: r.source_url ?? '',
    }))
    openTimelineDialog('success', '保存成功，时间轴已更新。')
  } catch (e) {
    openTimelineDialog(
      'error',
      e?.response?.data?.detail || '保存失败，请检查字段长度与网络'
    )
    console.error(e)
  } finally {
    saving.value = false
  }
}

function goPreview() {
  const pid = selectedProject.value?.id
  if (!pid) return
  router.push({ name: 'detail', params: { projectId: pid } })
}
</script>

<template>
  <div class="page-root max-w-6xl mx-auto px-5 pb-5 pt-0 font-sans tab-content active">
    <PageBackLink :to="{ name: 'admin' }" />
    <header class="page-header">
      <div class="header-info">
        <h1 class="main-title">非遗时间轴维护</h1>
        <p class="main-subtitle">搜索并选择项目后编辑时间轴；保存将覆盖该项目既有记录。</p>
      </div>
    </header>

    <main class="content-grid">
      <section class="island main-panel">
        <div class="island-header">
          <span class="accent-line" />
          <h3 class="island-title">时间轴节点</h3>
        </div>

        <div class="project-bar">
          <label class="section-label mb-0">选择项目</label>
          <div class="mt-2">
            <ProjectSearchPicker v-model="selectedProject" lock-when-selected />
          </div>
          <div v-if="loading" class="text-xs text-amber-800 font-bold mt-2">正在同步时间轴…</div>
          <div class="flex flex-wrap gap-2 mt-3">
            <button type="button" class="btn-secondary" :disabled="!selectedProject" @click="goPreview">预览详情页</button>
          </div>
        </div>

        <p v-if="selectedProject && rows.length === 0 && !loading" class="empty-hint">当前项目尚无时间轴节点；可「新增节点」后保存，或直接保存空列表以清空。</p>

        <div class="nodes">
          <div v-for="(r, idx) in rows" :key="idx" class="node-card">
            <div class="node-head">
              <span class="node-index">#{{ idx + 1 }}</span>
              <button type="button" class="btn-remove" @click="removeRow(idx)">删除</button>
            </div>
            <div class="fields-grid">
              <div class="field-item">
                <span class="field-label">时间 / 时期 *</span>
                <input v-model="r.event_time" class="input-primary" placeholder="如：清代、2006 年" maxlength="100" />
              </div>
              <div class="field-item full">
                <span class="field-label">事件描述 *</span>
                <textarea v-model="r.event_content" class="textarea-primary" rows="3" placeholder="该节点史实或传承节点说明" maxlength="500" />
              </div>
              <div class="field-item full">
                <span class="field-label">来源链接（选填）</span>
                <input v-model="r.source_url" class="input-primary" placeholder="https://…" maxlength="500" />
              </div>
            </div>
          </div>
        </div>

        <button type="button" class="btn-add" @click="addRow">＋ 新增节点</button>
      </section>

      <aside class="side-panel">
        <div class="island">
          <div class="island-header">
            <span class="accent-line" />
            <h3 class="island-title">说明</h3>
          </div>
          <ul class="hint-list">
            <li>用户端在项目详情页「历史流变」展示公开时间轴。</li>
            <li>保存采用全量覆盖：以当前列表替换数据库中该项目的全部节点。</li>
            <li>时间与描述各 1–500 字；来源链接最长 500 字，可留空。</li>
          </ul>
        </div>

        <div class="submit-card">
          <button type="button" class="btn-submit-main" :disabled="saving" @click="saveTimeline">
            <span v-if="saving" class="loader" />
            {{ saving ? '保存中…' : '保存时间轴' }}
          </button>
        </div>
      </aside>
    </main>

    <Teleport to="body">
      <div
        v-if="dialogOpen"
        class="timeline-dialog-root"
        role="alertdialog"
        aria-modal="true"
        aria-labelledby="timeline-dialog-title"
      >
        <button type="button" class="timeline-dialog-backdrop" aria-label="关闭" @click="closeTimelineDialog" />
        <div class="timeline-dialog-panel">
          <h4 id="timeline-dialog-title" class="timeline-dialog-title" :class="dialogKind">
            {{ dialogKind === 'success' ? '保存成功' : '提示' }}
          </h4>
          <p class="timeline-dialog-body">{{ dialogText }}</p>
          <button type="button" class="timeline-dialog-btn" @click="closeTimelineDialog">知道了</button>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<style scoped>
.page-root { color: #292524; }
.tab-content { animation: fadeIn 0.4s ease-out; }
@keyframes fadeIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }

.page-header {
  display: flex; justify-content: space-between; align-items: flex-start; gap: 1rem;
  margin-bottom: 2rem; padding-bottom: 1rem; border-bottom: 1px solid #e7e5e4;
}
.main-title { font-size: 1.5rem; font-weight: 800; font-family: ui-serif, Georgia, serif; }
.main-subtitle { font-size: 0.85rem; color: #78716c; margin-top: 0.15rem; max-width: 36rem; }

.btn-ghost {
  flex-shrink: 0; padding: 0.5rem 0.9rem; border-radius: 0.75rem; border: 1px solid #e7e5e4;
  background: white; font-size: 0.8rem; font-weight: 700; color: #57534e; cursor: pointer; transition: 0.2s;
}
.btn-ghost:hover { border-color: #991b1b; color: #991b1b; }

.content-grid { display: grid; grid-template-columns: 1fr 300px; gap: 1.5rem; align-items: start; }

.island { background: white; border: 1px solid #e7e5e4; border-radius: 1.25rem; padding: 1.5rem; margin-bottom: 1.25rem;}
.island-header { display: flex; align-items: center; gap: 0.75rem; margin-bottom: 1.25rem; }
.accent-line { width: 4px; height: 1.25rem; background: #991b1b; border-radius: 2px; }
.island-title { font-size: 1.1rem; font-weight: 900; color: #1c1917; font-family: ui-serif, serif; }

.section-label { font-size: 0.7rem; font-weight: 800; color: #a8a29e; text-transform: uppercase; letter-spacing: 0.05em; display: block; }

.project-bar { background: #fffbeb; border: 1px solid #fde68a; border-radius: 0.75rem; padding: 1rem; margin-bottom: 1.25rem; }
.project-bar-row { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-top: 0.5rem; align-items: center; }

.input-primary, .textarea-primary {
  background: #fdfdfc; border: 1px solid #e7e5e4; border-radius: 0.75rem;
  padding: 0.6rem 0.8rem; font-size: 0.9rem; outline: none; transition: 0.2s;
}
.input-primary:focus, .textarea-primary:focus { border-color: #991b1b; background: white; box-shadow: 0 0 0 3px rgba(153, 27, 27, 0.05); }
.textarea-primary { resize: vertical; line-height: 1.5; width: 100%; }

.btn-secondary {
  padding: 0.55rem 1rem; border-radius: 0.75rem; border: 1px solid #e7e5e4; background: white;
  font-size: 0.8rem; font-weight: 800; color: #44403c; cursor: pointer; transition: 0.2s;
}
.btn-secondary:hover:not(:disabled) { border-color: #991b1b; color: #991b1b; }
.btn-secondary:disabled { opacity: 0.5; cursor: not-allowed; }

.empty-hint { font-size: 0.85rem; color: #78716c; margin-bottom: 1rem; line-height: 1.5; }

.nodes { display: flex; flex-direction: column; gap: 1rem; }
.node-card { border: 1px solid #e7e5e4; border-radius: 1rem; padding: 1rem; background: #fafaf9; }
.node-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.75rem; }
.node-index { font-size: 0.75rem; font-weight: 800; color: #991b1b; }
.btn-remove {
  font-size: 0.75rem; font-weight: 700; color: #b91c1c; background: transparent; border: none; cursor: pointer;
}
.btn-remove:hover { text-decoration: underline; }

.fields-grid { display: flex; flex-direction: column; gap: 0.75rem; }
.field-item { display: flex; flex-direction: column; gap: 0.35rem; }
.field-item.full { grid-column: 1 / -1; }
.field-label { font-size: 0.75rem; font-weight: 700; color: #44403c; }

.btn-add {
  margin-top: 1.25rem; width: 100%; padding: 0.75rem; border-radius: 0.75rem; border: 1px dashed #d6d3d1;
  background: white; font-weight: 800; font-size: 0.9rem; color: #57534e; cursor: pointer; transition: 0.2s;
}
.btn-add:hover { border-color: #991b1b; color: #991b1b; background: #fffbeb; }

.hint-list { margin: 0; padding-left: 1.1rem; font-size: 0.8rem; color: #57534e; line-height: 1.6; }
.hint-list li { margin-bottom: 0.5rem; }

.submit-card { position: sticky; top: 1.5rem; }
.btn-submit-main {
  width: 100%; padding: 1rem; background: #991b1b; color: white; border-radius: 0.75rem;
  font-weight: 800; font-size: 1rem; display: flex; align-items: center; justify-content: center; gap: 0.75rem;
  transition: 0.2s; box-shadow: 0 4px 15px rgba(153, 27, 27, 0.25); cursor: pointer; border: none;
}
.btn-submit-main:hover:not(:disabled) { background: #7f1d1d; transform: translateY(-1px); }
.btn-submit-main:disabled { background: #d6d3d1; color: #a8a29e; box-shadow: none; cursor: not-allowed;margin-top: 1rem }

.timeline-dialog-root {
  position: fixed; inset: 0; z-index: 10050;
  display: flex; align-items: center; justify-content: center; padding: 1rem;
  animation: fadeIn 0.2s ease-out;
}
.timeline-dialog-backdrop {
  position: absolute; inset: 0; border: none; padding: 0; margin: 0; cursor: pointer;
  background: rgba(28, 25, 23, 0.45);
}
.timeline-dialog-panel {
  position: relative; z-index: 1; width: 100%; max-width: 18rem;
  background: white; border-radius: 1rem; padding: 1.25rem 1.35rem;
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.18); border: 1px solid #e7e5e4;
  text-align: center;
}
.timeline-dialog-title {
  margin: 0 0 0.65rem; font-size: 1rem; font-weight: 800; font-family: ui-serif, Georgia, serif;
}
.timeline-dialog-title.success { color: #166534; }
.timeline-dialog-title.error { color: #991b1b; }
.timeline-dialog-body {
  margin: 0 0 1.1rem; font-size: 0.875rem; line-height: 1.55; color: #44403c; text-align: left;
}
.timeline-dialog-btn {
  width: 100%; padding: 0.55rem 1rem; border-radius: 0.65rem; border: none; cursor: pointer;
  background: #991b1b; color: white; font-weight: 800; font-size: 0.875rem; transition: 0.2s;
}
.timeline-dialog-btn:hover { background: #7f1d1d; }

.loader { width: 1rem; height: 1rem; border: 2px solid rgba(255,255,255,0.3); border-top-color: white; border-radius: 50%; animation: spin 0.8s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

@media (max-width: 900px) {
  .content-grid { grid-template-columns: 1fr; }
  .page-header { flex-direction: column; align-items: stretch; }
}
</style>
