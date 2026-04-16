<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { http } from '@/api/http'
import PageBackLink from '@/components/PageBackLink.vue'

const router = useRouter()

const phone = ref('')
const password = ref('')
const username = ref('')
const gender = ref(2)
const loading = ref(false)
const errorMsg = ref('')
const successMsg = ref('')

async function submit() {
  errorMsg.value = ''
  successMsg.value = ''

  const p = String(phone.value || '').trim()
  const pw = String(password.value || '').trim()
  const un = String(username.value || '').trim()
  if (!p || !pw || !un) {
    errorMsg.value = '请输入手机号、密码、昵称'
    return
  }

  loading.value = true
  try {
    const { data: res } = await http.post('/auth/register', {
      phone: p,
      password: pw,
      username: un,
      gender: Number(gender.value) || 0,
    })
    if (res?.code !== 200) {
      errorMsg.value = res?.message || '注册失败'
      return
    }
    successMsg.value = '注册成功，请登录'
    setTimeout(() => router.replace({ name: 'login' }), 400)
  } catch (e) {
    errorMsg.value = e?.response?.data?.detail || '注册失败'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="auth-page">
    <div class="auth-stack">
      <PageBackLink :to="{ name: 'login' }" />
      <div class="card">
      <h2 class="title">注册</h2>

      <div class="form">
        <input v-model="phone" class="input" placeholder="手机号" autocomplete="tel" />
        <input v-model="password" class="input" placeholder="密码" autocomplete="new-password" type="password" />
        <input v-model="username" class="input" placeholder="昵称" autocomplete="nickname" />

        <div class="gender-row">
          <span class="label">性别</span>
          <select v-model="gender" class="select">
            <option :value="2">女</option>
            <option :value="1">男</option>

            <option :value="0">未知</option>
          </select>
        </div>

        <div v-if="errorMsg" class="error">{{ errorMsg }}</div>
        <div v-if="successMsg" class="success">{{ successMsg }}</div>

        <button class="btn" :disabled="loading" @click="submit">
          {{ loading ? '注册中...' : '注册' }}
        </button>

        <div class="footer">
          <span>已有账号？</span>
          <a class="link" @click.prevent="router.push({ name: 'login' })">去登录</a>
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
.gender-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}
.label { font-size: 13px; color: #57534e; }
.select {
  flex: 1;
  height: 44px;
  border-radius: 12px;
  border: 1px solid #d6d3d1;
  padding: 0 10px;
  outline: none;
  background: white;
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
.success { color: #15803d; font-size: 13px; }
.footer { font-size: 13px; color: #57534e; }
.link { color: #991b1b; font-weight: 800; cursor: pointer; margin-left: 6px; }
</style>

