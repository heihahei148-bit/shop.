<script setup>
import { View } from '@element-plus/icons-vue'

import { useShopAdmin } from '../composables/useShopAdmin'

const {
  handleUpdateOrderStatus,
  openOrderDetailDialog,
  orderDetail,
  orderDetailLoading,
  orderDetailVisible,
  orderStats,
  orders,
  statusText,
  statusType,
} = useShopAdmin()
</script>

<template>
  <section class="page-section">
    <section class="panel-block">
      <div class="panel-head">
        <div>
          <h3>订单管理</h3>
          <p>当前已经接入管理员订单列表接口。</p>
        </div>
        <el-tag type="warning">待付款 {{ orderStats.pending }}</el-tag>
      </div>

      <el-table :data="orders" empty-text="暂无订单">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="order_no" label="订单号" min-width="210" />
        <el-table-column prop="user_id" label="用户ID" width="100" />
        <el-table-column prop="total_amount" label="金额" width="110" />
        <el-table-column label="状态" width="110">
          <template #default="{ row }">
            <el-tag :type="statusType[row.status] || 'info'">
              {{ statusText[row.status] || row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" min-width="170" />
        <el-table-column label="操作" width="280" fixed="right">
          <template #default="{ row }">
            <div class="table-actions">
              <el-button size="small" :icon="View" @click="openOrderDetailDialog(row)">详情</el-button>
              <el-dropdown trigger="click" @command="(status) => handleUpdateOrderStatus(row, status)">
                <el-button size="small">改状态</el-button>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="paid">已支付</el-dropdown-item>
                    <el-dropdown-item command="shipped">已发货</el-dropdown-item>
                    <el-dropdown-item command="completed">已完成</el-dropdown-item>
                    <el-dropdown-item command="cancelled">已取消</el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </section>

    <el-dialog v-model="orderDetailVisible" title="订单详情" width="760px">
      <div v-loading="orderDetailLoading">
        <el-descriptions v-if="orderDetail" :column="2" border>
          <el-descriptions-item label="订单号">{{ orderDetail.order_no }}</el-descriptions-item>
          <el-descriptions-item label="订单状态">
            <el-tag :type="statusType[orderDetail.status] || 'info'">
              {{ statusText[orderDetail.status] || orderDetail.status }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="订单金额">{{ orderDetail.total_amount }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ orderDetail.created_at }}</el-descriptions-item>
          <el-descriptions-item label="收货人">{{ orderDetail.receiver_name }}</el-descriptions-item>
          <el-descriptions-item label="手机号">{{ orderDetail.receiver_phone }}</el-descriptions-item>
          <el-descriptions-item label="收货地址" :span="2">{{ orderDetail.receiver_address }}</el-descriptions-item>
        </el-descriptions>

        <el-table class="detail-table" :data="orderDetail?.items || []" empty-text="暂无明细">
          <el-table-column prop="product_name" label="商品名" min-width="180" />
          <el-table-column prop="product_price" label="单价" width="100" />
          <el-table-column prop="quantity" label="数量" width="90" />
          <el-table-column prop="subtotal" label="小计" width="110" />
        </el-table>
      </div>
    </el-dialog>
  </section>
</template>
