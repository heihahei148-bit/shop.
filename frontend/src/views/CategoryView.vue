<script setup>
import { Edit, Plus, Refresh } from '@element-plus/icons-vue'

import { useShopAdmin } from '../composables/useShopAdmin'

const {
  categories,
  categoryEditForm,
  categoryEditLoading,
  categoryEditVisible,
  categoryForm,
  categorySubmitLoading,
  handleCreateCategory,
  handleSubmitCategoryEdit,
  handleToggleCategoryActive,
  loadCategories,
  openEditCategoryDialog,
} = useShopAdmin()
</script>

<template>
  <section class="page-section">
    <div class="manage-grid">
      <section class="panel-block">
        <div class="panel-head">
          <div>
            <h3>分类列表</h3>
            <p>商品新增时会使用这里的分类。</p>
          </div>
          <el-button :icon="Refresh" @click="loadCategories">刷新</el-button>
        </div>

        <el-table :data="categories" empty-text="暂无分类">
          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column prop="name" label="分类名称" min-width="150" />
          <el-table-column prop="sort" label="排序" width="90" />
          <el-table-column label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="row.is_active ? 'success' : 'info'">
                {{ row.is_active ? '启用' : '禁用' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="创建时间" min-width="170" />
          <el-table-column label="操作" width="180" fixed="right">
            <template #default="{ row }">
              <div class="table-actions">
                <el-button size="small" :icon="Edit" @click="openEditCategoryDialog(row)">编辑</el-button>
                <el-button size="small" :type="row.is_active ? 'warning' : 'success'" @click="handleToggleCategoryActive(row)">
                  {{ row.is_active ? '禁用' : '启用' }}
                </el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>
      </section>

      <section class="panel-block">
        <div class="panel-head">
          <div>
            <h3>新增分类</h3>
            <p>分类名称不能重复，排序值越小越靠前。</p>
          </div>
        </div>

        <el-form label-position="top">
          <el-form-item label="分类名称">
            <el-input v-model="categoryForm.name" maxlength="50" show-word-limit />
          </el-form-item>

          <el-form-item label="排序值">
            <el-input-number v-model="categoryForm.sort" :min="0" :step="1" />
          </el-form-item>

          <el-button type="primary" :icon="Plus" :loading="categorySubmitLoading" @click="handleCreateCategory">
            新增分类
          </el-button>
        </el-form>
      </section>
    </div>

    <el-dialog v-model="categoryEditVisible" title="编辑分类" width="460px">
      <el-form label-position="top">
        <el-form-item label="分类名称">
          <el-input v-model="categoryEditForm.name" maxlength="50" show-word-limit />
        </el-form-item>

        <el-form-item label="排序值">
          <el-input-number v-model="categoryEditForm.sort" :min="0" :step="1" />
        </el-form-item>

        <el-form-item label="是否启用">
          <el-switch v-model="categoryEditForm.is_active" active-text="启用" inactive-text="禁用" />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="categoryEditVisible = false">取消</el-button>
        <el-button type="primary" :loading="categoryEditLoading" @click="handleSubmitCategoryEdit">保存</el-button>
      </template>
    </el-dialog>
  </section>
</template>
