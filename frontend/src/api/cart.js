/**
 * 购物车相关 API
 * 
 * 提供购物车项的增删改查接口调用。
 */
import request from './request'

/**
 * 获取购物车列表
 * 
 * @returns {Promise}
 */
export function listCartItemsApi() {
  return request.get('/cart/items')
}

/**
 * 添加购物车项
 * 
 * @param {Object} data - 购物车项数据
 * @param {number} data.product_id - 商品ID
 * @param {number} [data.quantity=1] - 商品数量
 * @returns {Promise}
 */
export function addCartItemApi(data) {
  return request.post('/cart/items', data)
}

/**
 * 更新购物车项
 * 
 * @param {number} itemId - 购物车项ID
 * @param {Object} data - 更新数据
 * @param {number} data.quantity - 商品数量
 * @returns {Promise}
 */
export function updateCartItemApi(itemId, data) {
  return request.put(`/cart/items/${itemId}`, data)
}

/**
 * 删除购物车项
 * 
 * @param {number} itemId - 购物车项ID
 * @returns {Promise}
 */
export function deleteCartItemApi(itemId) {
  return request.delete(`/cart/items/${itemId}`)
}
