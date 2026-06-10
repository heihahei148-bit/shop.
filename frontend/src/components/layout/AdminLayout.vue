<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Box, Goods, House, List, ShoppingCart, SwitchButton, Tickets, User } from '@element-plus/icons-vue'

import { useShopAdmin } from '../../composables/useShopAdmin'

const route = useRoute()
const router = useRouter()
const { handleLogout, isAdmin, pageLoading, userInfo } = useShopAdmin()

const menuItems = computed(() => {
  const items = [
    { path: '/dashboard', label: '工作台', icon: House },
    { path: '/categories', label: '分类管理', icon: List, adminOnly: true },
    { path: '/products', label: '商品管理', icon: Goods, adminOnly: true },
    { path: '/orders', label: '订单管理', icon: Tickets, adminOnly: true },
    { path: '/users', label: '用户管理', icon: User, adminOnly: true },
    { path: '/cart', label: '购物车管理', icon: ShoppingCart },
  ]

  return items.filter((item) => !item.adminOnly || isAdmin.value)
})

const currentPageTitle = computed(() => route.meta.title || '工作台')

function handleMenuSelect(path) {
  router.push(path)
}

async function logout() {
  await handleLogout()
  router.push('/dashboard')
}
</script>

<template>
  <el-container class="admin-shell">
    <el-aside class="sidebar" width="232px">
      <div class="sidebar-brand">
        <div class="brand-mark small">
          <Box />
        </div>
        <div>
          <strong>Shop Admin</strong>
          <span>商城管理台</span>
        </div>
      </div>

      <el-menu
        class="side-menu"
        :default-active="route.path"
        background-color="#111827"
        text-color="#a7b0c0"
        active-text-color="#ffffff"
        @select="handleMenuSelect"
      >
        <el-menu-item v-for="item in menuItems" :key="item.path" :index="item.path">
          <el-icon>
            <component :is="item.icon" />
          </el-icon>
          <span>{{ item.label }}</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="topbar">
        <div>
          <p class="eyebrow">当前页面</p>
          <h2>{{ currentPageTitle }}</h2>
        </div>

        <div class="topbar-actions">
          <el-tag :type="isAdmin ? 'success' : 'info'">{{ userInfo.role }}</el-tag>
          <el-avatar :size="36" :icon="User" />
          <span class="username">{{ userInfo.username }}</span>
          <el-button :icon="SwitchButton" @click="logout">退出</el-button>
        </div>
      </el-header>

      <el-main v-loading="pageLoading" class="content">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>
