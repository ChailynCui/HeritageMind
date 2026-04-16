<script setup>
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { http } from '@/api/http'
import { useUserStore } from '@/stores/user'
import PageBackLink from '@/components/PageBackLink.vue'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const phone = ref('')
const password = ref('')
const loading = ref(false)
const errorMsg = ref('')

async function submit() {
  errorMsg.value = ''
  const p = String(phone.value || '').trim()
  const pw = String(password.value || '').trim()
  if (!p || !pw) {
    errorMsg.value = '请输入手机号与密码'
    return
  }

  loading.value = true
  try {
    const { data: res } = await http.post('/auth/login', { phone: p, password: pw })
    if (res?.code !== 200) {
      errorMsg.value = res?.message || '登录失败'
      return
    }

    const token = res?.data?.token || ''
    const userInfo = res?.data?.user_info || res?.data?.userInfo || null
    userStore.setAuth({ token, userInfo })

    const redirect = route.query.redirect
    const isAdmin = Number(userStore.role) === 1
    if (typeof redirect === 'string' && redirect && !(isAdmin && !redirect.startsWith('/admin'))) {
      router.replace(redirect)
    } else if (isAdmin) {
      router.replace({ name: 'admin' })
    } else {
      router.replace({ name: 'home' })
    }
  } catch (e) {
    errorMsg.value = e?.response?.data?.detail || '登录失败'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="auth-page">
    <div class="auth-stack">
      <PageBackLink :to="{ name: 'home' }" />
      <div class="card">
      <h2 class="title">登录</h2>

      <div class="form">
        <input v-model="phone" class="input" placeholder="手机号" autocomplete="tel" />
        <input v-model="password" class="input" placeholder="密码" autocomplete="current-password" type="password" />

        <div v-if="errorMsg" class="error">{{ errorMsg }}</div>

        <button class="btn" :disabled="loading" @click="submit">
          {{ loading ? '登录中...' : '登录' }}
        </button>

        <div class="footer">
          <span>还没有账号？</span>
          <a class="link" @click.prevent="router.push({ name: 'register' })">去注册</a>
        </div>
      </div>
    </div>
    </div>
  </div>
</template>

<style scoped>
.auth-page {
  min-height: calc(100vh - 120px);
  display: flex;
  justify-content: center;
  align-items: center;
}
.auth-stack {
  width: min(420px, 92vw);
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}
.card {
  width: 100%;
  background: white;
  border: 1px solid #e7e5e4;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 10px 30px rgba(0,0,0,0.08);
}
.title {
  margin: 0 0 14px 0;
  font-size: 20px;
  font-weight: 800;
  color: #1c1917;
}
.form { display: grid; gap: 12px; }
.input {
  height: 44px;
  border-radius: 12px;
  border: 1px solid #d6d3d1;
  padding: 0 12px;
  outline: none;
}
.btn {
  height: 44px;
  border-radius: 12px;
  border: none;
  background: #991b1b;
  color: white;
  font-weight: 800;
  cursor: pointer;
}
.btn:disabled { opacity: 0.6; cursor: not-allowed; }
.error { color: #b91c1c; font-size: 13px; }
.footer { font-size: 13px; color: #57534e; }
.link { color: #991b1b; font-weight: 800; cursor: pointer; margin-left: 6px; }
</style>

