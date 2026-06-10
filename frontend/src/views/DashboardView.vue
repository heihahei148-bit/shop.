<script setup>
import { Goods, Tickets } from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'

import { useShopAdmin } from '../composables/useShopAdmin'

const router = useRouter()
const {
  activeCategoryCount,
  cartStats,
  isAdmin,
  orderStats,
  productStats,
  products,
  statusText,
  statusType,
  userStats,
} = useShopAdmin()

function go(path) {
  router.push(path)
}
</script>

<template>
  <section class="page-section">
    <div class="stats-grid">
      <article class="stat-card">
        <span>商品总数</span>
        <strong>{{ productStats.total }}</strong>
        <small>来自商品列表接口</small>
      </article>

      <article class="stat-card">
        <span>上架商品</span>
        <strong>{{ productStats.onSale }}</strong>
        <small>status = on</small>
      </article>

      <article class="stat-card">
        <span>启用分类</span>
        <strong>{{ activeCategoryCount }}</strong>
        <small>分类列表接口</small>
      </article>

      <article class="stat-card">
        <span>订单总额</span>
        <strong>{{ orderStats.amount }}</strong>
        <small>{{ isAdmin ? '管理员可查看' : '仅管理员可查看' }}</small>
      </article>

      <article class="stat-card">
        <span>用户总数</span>
        <strong>{{ userStats.total }}</strong>
        <small>管理员 {{ userStats.admin }} 人</small>
      </article>

      <article class="stat-card">
        <span>购物车件数</span>
        <strong>{{ cartStats.quantity }}</strong>
        <small>合计 {{ cartStats.amount }}</small>
      </article>
    </div>

    <div class="data-grid">
      <section class="panel-block">
        <div class="panel-head">
          <div>
            <h3>最近商品</h3>
            <p>商品列表已经支持新增、编辑、上下架和删除。</p>
          </div>
          <el-button v-if="isAdmin" :icon="Goods" @click="go('/products')">查看商品</el-button>
        </div>

        <el-table :data="products.slice(0, 5)" empty-text="暂无商品">
          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column prop="name" label="商品名" min-width="160" />
          <el-table-column prop="price" label="价格" width="100" />
          <el-table-column prop="stock" label="库存" width="90" />
          <el-table-column label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="statusType[row.status] || 'info'">
                {{ statusText[row.status] || row.status }}
              </el-tag>
            </template>
          </el-table-column>
        </el-table>
      </section>

      <section class="panel-block">
        <div class="panel-head">
          <div>
            <h3>订单概览</h3>
            <p>后台订单接口需要管理员权限。</p>
          </div>
          <el-button v-if="isAdmin" :icon="Tickets" @click="go('/orders')">查看订单</el-button>
        </div>

        <div class="order-summary">
          <div>
            <span>订单数</span>
            <strong>{{ orderStats.total }}</strong>
          </div>
          <div>
            <span>待付款</span>
            <strong>{{ orderStats.pending }}</strong>
          </div>
          <div>
            <span>已取消</span>
            <strong>{{ orderStats.cancelled }}</strong>
          </div>
        </div>
      </section>
    </div>
  </section>
</template>
