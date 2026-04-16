<script setup>
import TheNavigation from '@/components/TheNavigation.vue'
</script>

<template>
  <div class="bg-[#fafaf9] text-stone-800 font-sans min-h-screen">
    <TheNavigation />

    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-0 pb-8">
      <RouterView v-slot="{ Component, route }">
        <Transition name="route-fade" mode="out-in">
          <component :is="Component" :key="route.fullPath" />
        </Transition>
      </RouterView>
    </main>
  </div>
</template>

<style>
html,
body {
  height: 100%;
}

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

.route-fade-enter-active {
  animation: fadeIn 0.4s ease-in-out;
}
.route-fade-leave-active {
  opacity: 0;
  transition: opacity 0.15s ease-out;
}
</style>
