/**
 * 商品相关 API
 * 
 * 提供商品的增删改查接口调用。
 */
import request from './request'

/**
 * 获取商品列表
 * 
 * @param {Object} [params] - 查询参数
 * @param {number} [params.category_id] - 分类ID
 * @param {string} [params.keyword] - 关键词
 * @returns {Promise}
 */
export function listProductsApi(params) {
  return request.get('/products', { params })
}

/**
 * 创建商品
 * 
 * @param {Object} data - 商品数据
 * @param {number} data.category_id - 分类ID
 * @param {string} data.name - 商品名称
 * @param {string} [data.description] - 商品描述
 * @param {number} data.price - 商品价格
 * @param {number} [data.stock=0] - 库存数量
 * @param {string} [data.cover_url] - 封面图URL
 * @param {string} [data.status='off'] - 商品状态
 * @returns {Promise}
 */
export function createProductApi(data) {
  return request.post('/products', data)
}

/**
 * 更新商品
 * 
 * @param {number} productId - 商品ID
 * @param {Object} data - 更新数据
 * @returns {Promise}
 */
export function updateProductApi(productId, data) {
  return request.put(`/products/${productId}`, data)
}

/**
 * 更新商品状态
 * 
 * @param {number} productId - 商品ID
 * @param {Object} data - 状态数据
 * @param {string} data.status - 商品状态（on/off）
 * @returns {Promise}
 */
export function updateProductStatusApi(productId, data) {
  return request.patch(`/products/${productId}/status`, data)
}

/**
 * 删除商品
 * 
 * @param {number} productId - 商品ID
 * @returns {Promise}
 */
export function deleteProductApi(productId) {
  return request.delete(`/products/${productId}`)
}
