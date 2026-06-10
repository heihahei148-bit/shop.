<script setup>
import { Delete, Edit, Plus, Refresh, Search } from '@element-plus/icons-vue'

import { useShopAdmin } from '../composables/useShopAdmin'

const {
  categories,
  getCategoryName,
  handleDeleteProduct,
  handleResetProductQuery,
  handleSearchProducts,
  handleSubmitProduct,
  handleToggleProductStatus,
  handleUploadProductImage,
  imageUploadLoading,
  openCreateProductDialog,
  openEditProductDialog,
  productDialogTitle,
  productDialogVisible,
  productForm,
  productQuery,
  productSubmitLoading,
  products,
  statusText,
  statusType,
} = useShopAdmin()
</script>

<template>
  <section class="page-section">
    <section class="panel-block">
      <div class="panel-head">
        <div>
          <h3>商品管理</h3>
          <p>支持搜索、筛选、新增、编辑、上下架和软删除。</p>
        </div>
        <el-button type="primary" :icon="Plus" @click="openCreateProductDialog">新增商品</el-button>
      </div>

      <div class="filter-row">
        <el-input v-model="productQuery.keyword" class="filter-control" placeholder="商品名称" clearable :prefix-icon="Search" />

        <el-select v-model="productQuery.category_id" class="filter-control" placeholder="全部分类" clearable>
          <el-option v-for="item in categories" :key="item.id" :label="item.name" :value="item.id" />
        </el-select>

        <el-select v-model="productQuery.status" class="filter-control" placeholder="全部状态" clearable>
          <el-option label="上架" value="on" />
          <el-option label="下架" value="off" />
        </el-select>

        <el-button type="primary" :icon="Search" @click="handleSearchProducts">查询</el-button>
        <el-button :icon="Refresh" @click="handleResetProductQuery">重置</el-button>
      </div>

      <el-table :data="products" empty-text="暂无商品">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column label="分类" width="130">
          <template #default="{ row }">
            {{ getCategoryName(row.category_id) }}
          </template>
        </el-table-column>
        <el-table-column prop="name" label="商品名" min-width="180" />
        <el-table-column prop="price" label="价格" width="100" />
        <el-table-column prop="stock" label="库存" width="100" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusType[row.status] || 'info'">
              {{ statusText[row.status] || row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="260" fixed="right">
          <template #default="{ row }">
            <div class="table-actions">
              <el-button size="small" :icon="Edit" @click="openEditProductDialog(row)">编辑</el-button>
              <el-button size="small" :type="row.status === 'on' ? 'warning' : 'success'" @click="handleToggleProductStatus(row)">
                {{ row.status === 'on' ? '下架' : '上架' }}
              </el-button>
              <el-button size="small" type="danger" :icon="Delete" @click="handleDeleteProduct(row)">删除</el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </section>

    <el-dialog v-model="productDialogVisible" :title="productDialogTitle" width="620px">
      <el-form label-position="top">
        <div class="form-grid">
          <el-form-item label="商品分类">
            <el-select v-model="productForm.category_id" placeholder="请选择分类">
              <el-option v-for="item in categories" :key="item.id" :label="item.name" :value="item.id" />
            </el-select>
          </el-form-item>

          <el-form-item label="商品状态">
            <el-radio-group v-model="productForm.status">
              <el-radio-button label="off">下架</el-radio-button>
              <el-radio-button label="on">上架</el-radio-button>
            </el-radio-group>
          </el-form-item>

          <el-form-item class="form-wide" label="商品名称">
            <el-input v-model="productForm.name" maxlength="100" show-word-limit />
          </el-form-item>

          <el-form-item label="商品价格">
            <el-input-number v-model="productForm.price" :min="0" :precision="2" :step="10" />
          </el-form-item>

          <el-form-item label="商品库存">
            <el-input-number v-model="productForm.stock" :min="0" :step="1" />
          </el-form-item>

          <el-form-item class="form-wide" label="封面 URL">
            <el-input v-model="productForm.cover_url" maxlength="255" />
          </el-form-item>

          <el-form-item class="form-wide" label="商品图片">
            <el-upload
              :auto-upload="false"
              :on-change="(uploadFile) => handleUploadProductImage(uploadFile.raw)"
              :show-file-list="false"
              accept="image/jpeg,image/png,image/webp,image/gif"
            >
              <el-button :loading="imageUploadLoading">上传到 OSS</el-button>
            </el-upload>
          </el-form-item>

          <el-form-item class="form-wide" label="商品描述">
            <el-input v-model="productForm.description" type="textarea" :rows="4" maxlength="1000" show-word-limit />
          </el-form-item>
        </div>
      </el-form>

      <template #footer>
        <el-button @click="productDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="productSubmitLoading" @click="handleSubmitProduct">保存</el-button>
      </template>
    </el-dialog>
  </section>
</template>
