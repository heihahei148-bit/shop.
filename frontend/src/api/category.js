/**
 * 商品分类相关 API
 * 
 * 提供商品分类的增删改查接口调用。
 */
import request from './request'

/**
 * 获取分类列表
 * 
 * @returns {Promise}
 */
export function listCategoriesApi() {
  return request.get('/categories')
}

/**
 * 创建分类
 * 
 * @param {Object} data - 分类数据
 * @param {string} data.name - 分类名称
 * @param {number} [data.sort=0] - 排序值
 * @returns {Promise}
 */
export function createCategoryApi(data) {
  return request.post('/categories', data)
}

/**
 * 更新分类
 * 
 * @param {number} categoryId - 分类ID
 * @param {Object} data - 更新数据
 * @param {string} [data.name] - 分类名称
 * @param {number} [data.sort] - 排序值
 * @param {boolean} [data.is_active] - 是否启用
 * @returns {Promise}
 */
export function updateCategoryApi(categoryId, data) {
  return request.put(`/categories/${categoryId}`, data)
}
