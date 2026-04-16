<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { http } from '@/api/http'

const props = defineProps({
  /** admin：紧凑表单风；ai：与 AI 中心一致的留白与圆角 */
  variant: { type: String, default: 'admin' },
  placeholder: { type: String, default: '搜索项目名称…' },
  /** 每次请求条数 */
  pageSize: { type: Number, default: 24 },
  /** 为 false 时仅触发 select 事件，不写入 v-model（适合选择后立即路由跳转的场景） */
  commitModelOnSelect: { type: Boolean, default: true },
  /** 选中后锁定：仅展示已选项目，隐藏搜索与列表（仍可通过「更换」清空后重选） */
  lockWhenSelected: { type: Boolean, default: false },
})

const project = defineModel({ type: Object, default: null })

const emit = defineEmits(['select'])

const keyword = ref('')
const results = ref([])
const searching = ref(false)
const hasFetched = ref(false)

let debounceTimer = null

const inputClass = computed(() => {
  if (props.variant === 'ai') {
    return 'flex-1 min-w-0 bg-stone-50 border border-stone-100 rounded-xl px-4 py-3 text-sm focus:border-red-800 focus:outline-none placeholder:text-stone-300 transition shadow-inner'
  }
  return 'flex-1 min-w-0 rounded-lg border border-stone-200 bg-[#fdfdfc] px-3 py-2.5 text-sm outline-none transition focus:border-red-800 focus:bg-white focus:ring-[3px] focus:ring-red-800/5'
})

const showEmpty = computed(() => hasFetched.value && !searching.value && results.value.length === 0)

async function runSearch() {
  searching.value = true
  try {
    const kw = String(keyword.value || '').trim()
    const { data } = await http.get('/explore/projects', {
      params: {
        keyword: kw || undefined,
        page: 1,
        pageSize: props.pageSize,
      },
    })
    results.value = data?.data?.list ?? []
    hasFetched.value = true
  } catch {
    results.value = []
    hasFetched.value = true
  } finally {
    searching.value = false
  }
}

watch(keyword, () => {
  if (debounceTimer) clearTimeout(debounceTimer)
  debounceTimer = setTimeout(runSearch, 320)
})

function pick(p) {
  const item = {
    id: p.id,
    name: p.name,
    category: p.category,
    region: p.region || '',
    projectCode: p.projectCode,
  }
  if (props.commitModelOnSelect) project.value = item
  emit('select', item)
  keyword.value = ''
  results.value = []
  hasFetched.value = false
}

function clear() {
  project.value = null
  results.value = []
  hasFetched.value = false
  runSearch()
}

onMounted(() => {
  runSearch()
})
</script>

<template>
  <div class="project-search-picker space-y-2">
    <div
      v-if="project"
      class="flex items-center justify-between gap-2 rounded-xl border border-red-200 bg-red-50/90 px-3 py-2.5 text-sm"
    >
      <div class="min-w-0 flex-1">
        <span class="text-[10px] font-bold uppercase tracking-wide text-red-800">已选项目</span>
        <div class="font-serif font-bold text-stone-900 truncate">{{ project.name }}</div>
        <div class="text-xs text-stone-500 truncate">
          {{ project.projectCode }} · {{ project.category }} · {{ project.region || '—' }}
        </div>
      </div>
      <button type="button" class="shrink-0 text-xs font-bold text-red-800 hover:underline px-1" @click="clear">
        更换
      </button>
    </div>

    <div
      v-if="!project || !lockWhenSelected"
      :class="variant === 'ai' ? 'flex flex-col md:flex-row gap-3' : 'flex flex-col sm:flex-row gap-2 items-stretch'"
    >
      <input
        v-model="keyword"
        type="search"
        autocomplete="off"
        :class="inputClass"
        :placeholder="placeholder"
        @keydown.enter.prevent="runSearch"
      />
      <button
        v-if="variant === 'ai'"
        type="button"
        class="shrink-0 bg-red-800 text-white px-6 py-3 rounded-xl font-bold text-sm hover:bg-red-900 transition shadow-md active:scale-95 md:px-8"
        @click="runSearch"
      >
        检索
      </button>
      <button
        v-else
        type="button"
        class="shrink-0 rounded-lg border border-stone-200 bg-white px-3 py-2 text-xs font-bold text-stone-600 hover:border-red-800 hover:text-red-800 transition sm:self-start"
        @click="runSearch"
      >
        刷新列表
      </button>
    </div>

    <p
      v-if="variant === 'admin' && (!project || !lockWhenSelected)"
      class="text-[11px] text-stone-400 leading-snug"
    >
      输入关键词将自动筛选；未输入时显示列表前若干项。
    </p>

    <div v-if="(!project || !lockWhenSelected) && searching" class="text-xs text-stone-400 py-1">搜索中…</div>

    <ul
      v-else-if="(!project || !lockWhenSelected) && results.length"
      class="max-h-52 overflow-y-auto rounded-xl border border-stone-200 bg-white shadow-sm divide-y divide-stone-100"
    >
      <li
        v-for="p in results"
        :key="p.id"
        class="px-3 py-2.5 cursor-pointer transition hover:bg-red-50/60"
        role="button"
        tabindex="0"
        @click="pick(p)"
        @keydown.enter.prevent="pick(p)"
      >
        <div class="font-bold text-stone-900 text-sm leading-snug">{{ p.name }}</div>
        <div class="text-[11px] text-stone-500 mt-0.5 font-mono">{{ p.projectCode }} · {{ p.category }} · {{ p.region || '—' }}</div>
      </li>
    </ul>

    <p
      v-else-if="showEmpty && (!project || !lockWhenSelected)"
      class="text-sm text-stone-400 py-2"
    >
      未找到匹配项目，请尝试其它关键词。
    </p>
  </div>
</template>
