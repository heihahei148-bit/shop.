<script setup>
import { onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Box } from '@element-plus/icons-vue'

import AdminLayout from './components/layout/AdminLayout.vue'
import { useShopAdmin } from './composables/useShopAdmin'

const route = useRoute()
const router = useRouter()
const {
  handleAuthExpired,
  handleLogin,
  isLoggedIn,
  loadRouteData,
  loading,
  loginForm,
  restoreSession,
  userInfo,
} = useShopAdmin()

async function login() {
  const success = await handleLogin()

  if (success) {
    await router.push(route.fullPath === '/' ? '/dashboard' : route.fullPath)
    if (route.meta.requiresAdmin && userInfo.value?.role !== 'admin') {
      await router.replace('/dashboard')
    }
    await loadRouteData(route.name)
  }
}

onMounted(async () => {
  const restored = await restoreSession()

  if (restored && route.name) {
    if (route.meta.requiresAdmin && userInfo.value?.role !== 'admin') {
      await router.replace('/dashboard')
    }
    await loadRouteData(route.name)
  }

  window.addEventListener('auth-expired', () => {
    handleAuthExpired()
    router.push('/dashboard')
  })
})

watch(
  () => route.name,
  async (routeName) => {
    if (!isLoggedIn.value || !routeName) {
      return
    }

    await loadRouteData(routeName)
  },
)
</script>

<template>
  <main v-if="!isLoggedIn" class="login-page">
    <section class="login-panel">
      <div class="login-brand">
        <div class="brand-mark">
          <Box />
        </div>
        <div>
          <p class="eyebrow">Shop Admin</p>
          <h1>商城后台管理系统</h1>
        </div>
      </div>

      <el-form class="login-form" label-position="top" @submit.prevent>
        <el-form-item label="用户名">
          <el-input v-model="loginForm.username" size="large" />
        </el-form-item>

        <el-form-item label="密码">
          <el-input v-model="loginForm.password" type="password" size="large" show-password @keyup.enter="login" />
        </el-form-item>

        <el-button class="login-button" type="primary" size="large" :loading="loading" @click="login">
          登录
        </el-button>
      </el-form>
    </section>
  </main>

  <AdminLayout v-else-if="userInfo" />
</template>
