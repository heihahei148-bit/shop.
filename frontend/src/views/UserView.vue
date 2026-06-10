<script setup>
import { Refresh } from '@element-plus/icons-vue'

import { useShopAdmin } from '../composables/useShopAdmin'

const { loadUsers, roleText, roleType, userStats, users } = useShopAdmin()
</script>

<template>
  <section class="page-section">
    <section class="panel-block">
      <div class="panel-head">
        <div>
          <h3>用户管理</h3>
          <p>当前接入管理员用户列表接口，只展示安全字段。</p>
        </div>
        <el-button :icon="Refresh" @click="loadUsers">刷新</el-button>
      </div>

      <div class="order-summary user-summary">
        <div>
          <span>用户总数</span>
          <strong>{{ userStats.total }}</strong>
        </div>
        <div>
          <span>管理员</span>
          <strong>{{ userStats.admin }}</strong>
        </div>
        <div>
          <span>普通用户</span>
          <strong>{{ userStats.user }}</strong>
        </div>
      </div>

      <el-table :data="users" empty-text="暂无用户">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="username" label="用户名" min-width="180" />
        <el-table-column label="角色" width="130">
          <template #default="{ row }">
            <el-tag :type="roleType[row.role] || 'info'">
              {{ roleText[row.role] || row.role }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" min-width="170" />
      </el-table>
    </section>
  </section>
</template>
