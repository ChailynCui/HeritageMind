<script setup>
import { nextTick, onMounted, ref } from 'vue'
import { http } from '@/api/http'
import PageBackLink from '@/components/PageBackLink.vue'

const input = ref('')
const messages = ref([
  // 初始可为空；保留结构示例
  // { role: 'assistant', content: '你好，我是非遗 AI 助手，有什么想聊的？' },
])

const loading = ref(false)
const listEl = ref(null)

async function send() {
  const content = (input.value || '').trim()
  if (!content || loading.value) return

  messages.value.push({ role: 'user', content })
  input.value = ''
  await nextTick()
  listEl.value?.scrollTo?.({ top: listEl.value.scrollHeight, behavior: 'smooth' })

  loading.value = true
  try {
    const { data: res } = await http.post('/ai/chat', {
      messages: messages.value.map(m => ({ role: m.role, content: m.content })),
    })
    const reply = res?.data?.reply ?? '（无回复）'
    messages.value.push({ role: 'assistant', content: reply })
    await nextTick()
    listEl.value?.scrollTo?.({ top: listEl.value.scrollHeight, behavior: 'smooth' })
  } catch (e) {
    // eslint-disable-next-line no-console
    console.error(e)
    messages.value.push({ role: 'assistant', content: '抱歉，出现了一点问题，请稍后再试。' })
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  await nextTick()
  listEl.value?.scrollTo?.({ top: listEl.value.scrollHeight })
})
</script>

<template>
  <div class="tab-content active">
    <PageBackLink :to="{ name: 'ai' }" />
    <div class="mb-6">
      <h1 class="text-3xl font-bold font-serif text-stone-800 mb-2">AI 对话</h1>
      <p class="text-stone-500">围绕非遗主题进行多轮对话与创作协助。</p>
    </div>

    <div ref="listEl" class="bg-stone-50 border border-stone-200 rounded-2xl p-4 h-[520px] overflow-y-auto">
      <div v-for="(m, idx) in messages" :key="idx" class="mb-3 flex" :class="m.role === 'user' ? 'justify-end' : 'justify-start'">
        <div
          class="max-w-[70%] px-3 py-2 rounded-xl text-sm whitespace-pre-wrap"
          :class="m.role === 'user' ? 'bg-red-800 text-white rounded-br-none' : 'bg-white text-stone-800 border border-stone-200 rounded-bl-none'"
        >
          {{ m.content }}
        </div>
      </div>

      <div v-if="loading" class="text-stone-500 text-sm">助手正在思考...</div>
      <div v-if="messages.length === 0 && !loading" class="text-stone-400 text-sm">开始对话吧～</div>
    </div>

    <div class="mt-4 flex gap-2">
      <input
        v-model="input"
        type="text"
        placeholder="请输入你的问题或指令..."
        class="flex-1 py-3 px-4 outline-none bg-white border border-stone-300 rounded-xl"
        @keyup.enter="send"
      />
      <button class="bg-red-800 text-white px-6 rounded-xl hover:bg-red-900 transition disabled:opacity-60" :disabled="loading" @click="send">
        发送
      </button>
    </div>
  </div>
</template>

<style scoped>
@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
.tab-content {
  display: none;
  animation: fadeIn 0.4s ease-in-out;
}
.tab-content.active {
  display: block;
}
</style>

