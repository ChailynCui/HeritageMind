import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [
    vue(),
    tailwindcss(),
    vueDevTools(),
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    },
  },
  server: {
    proxy: {
      // 1. 这里的 '/api' 是前端请求的“虚拟暗号”
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
        // 2. 关键：转发时把 '/api' 删掉，匹配你没有前缀的后端
        // 效果：前端请求 /api/login -> 后端实际收到 /login
        rewrite: (path) => path.replace(/^\/api/, ''),
      },
    },
  },
})
