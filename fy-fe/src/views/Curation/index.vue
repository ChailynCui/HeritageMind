<script setup>
import { ref } from 'vue'
import PageBackLink from '@/components/PageBackLink.vue'

const note = ref('后端当前未提供策展板（boards）相关接口，本页仅展示占位 UI。')
</script>

<template>
  <div class="tab-content active">
    <PageBackLink :to="{ name: 'my' }" />
    <div class="mb-6">
      <h1 class="text-3xl font-bold font-serif text-stone-800 mb-2">个人策展板（占位）</h1>
      <p class="text-stone-500">将收藏的非遗项目组织成专题展，并生成可分享内容。</p>
    </div>

    <div class="bg-white border-2 border-dashed border-stone-300 rounded-2xl p-8 min-h-[420px] flex flex-col justify-center">
      <p class="text-stone-600 whitespace-pre-wrap">{{ note }}</p>
      <div class="mt-6 text-xs text-stone-500">
        说明：当前 `fy-be` 未实现策展板（`/user/boards` 等）接口，因此本页不做数据请求与保存操作。
      </div>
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

