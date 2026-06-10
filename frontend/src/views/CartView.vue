<script setup>
import { Delete, Plus, Refresh } from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'

import { useShopAdmin } from '../composables/useShopAdmin'

const router = useRouter()
const {
  cartAddForm,
  cartAddLoading,
  cartItems,
  cartStats,
  cartSubmitLoading,
  handleAddCartItem,
  handleCartQuantityChange,
  handleCreateOrder,
  handleDeleteCartItem,
  isAdmin,
  loadCartItems,
  onSaleProducts,
  orderCreateLoading,
  orderForm,
} = useShopAdmin()

async function submitOrder() {
  const success = await handleCreateOrder()

  if (success) {
    router.push(isAdmin.value ? '/orders' : '/dashboard')
  }
}
</script>

<template>
  <section class="page-section">
    <div class="manage-grid cart-grid">
      <section class="panel-block">
        <div class="panel-head">
          <div>
            <h3>购物车管理</h3>
            <p>管理当前用户购物车，并验证加入购物车、修改数量、删除和创建订单链路。</p>
          </div>
          <el-button :icon="Refresh" @click="loadCartItems">刷新</el-button>
        </div>

        <div class="filter-row">
          <el-select v-model="cartAddForm.product_id" class="filter-control wide" placeholder="选择上架商品">
            <el-option
              v-for="item in onSaleProducts"
              :key="item.id"
              :label="`${item.name} / 库存 ${item.stock}`"
              :value="item.id"
            />
          </el-select>

          <el-input-number v-model="cartAddForm.quantity" :min="1" :step="1" />
          <el-button type="primary" :icon="Plus" :loading="cartAddLoading" @click="handleAddCartItem">
            加入购物车
          </el-button>
        </div>

        <el-table v-loading="cartSubmitLoading" :data="cartItems" empty-text="购物车为空">
          <el-table-column prop="product_name" label="商品名" min-width="180" />
          <el-table-column prop="price" label="单价" width="100" />
          <el-table-column label="数量" width="160">
            <template #default="{ row }">
              <el-input-number
                :model-value="row.quantity"
                :min="1"
                :max="row.stock"
                size="small"
                @change="(value) => handleCartQuantityChange(row, value)"
              />
            </template>
          </el-table-column>
          <el-table-column prop="stock" label="库存" width="90" />
          <el-table-column prop="subtotal" label="小计" width="110" />
          <el-table-column label="操作" width="90" fixed="right">
            <template #default="{ row }">
              <el-button size="small" type="danger" :icon="Delete" @click="handleDeleteCartItem(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </section>

      <section class="panel-block">
        <div class="panel-head">
          <div>
            <h3>创建订单</h3>
            <p>下单成功后会扣减库存并清空购物车。</p>
          </div>
        </div>

        <div class="cart-total">
          <span>购物车合计</span>
          <strong>{{ cartStats.amount }}</strong>
          <small>{{ cartStats.total }} 种商品 / {{ cartStats.quantity }} 件</small>
        </div>

        <el-form label-position="top">
          <el-form-item label="收货人">
            <el-input v-model="orderForm.receiver_name" maxlength="30" show-word-limit />
          </el-form-item>

          <el-form-item label="手机号">
            <el-input v-model="orderForm.receiver_phone" maxlength="11" />
          </el-form-item>

          <el-form-item label="收货地址">
            <el-input v-model="orderForm.receiver_address" type="textarea" :rows="3" maxlength="255" show-word-limit />
          </el-form-item>

          <el-button type="primary" :loading="orderCreateLoading" @click="submitOrder">
            创建订单
          </el-button>
        </el-form>
      </section>
    </div>
  </section>
</template>
