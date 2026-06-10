/**
 * 订单相关 API
 * 
 * 提供订单的增删改查接口调用。
 */
import request from './request'

/**
 * 获取订单列表（管理员权限）
 * 
 * @returns {Promise}
 */
export function listAdminOrdersApi() {
  return request.get('/orders/admin/list')
}

/**
 * 获取我的订单（普通用户）
 * 
 * @returns {Promise}
 */
export function listMyOrdersApi() {
  return request.get('/orders/my')
}

/**
 * 获取订单详情
 * 
 * @param {number} orderId - 订单ID
 * @returns {Promise}
 */
export function getOrderDetailApi(orderId) {
  return request.get(`/orders/${orderId}`)
}

/**
 * 创建订单
 * 
 * @param {Object} data - 订单数据
 * @param {string} data.receiver_name - 收货人姓名
 * @param {string} data.receiver_phone - 收货手机号
 * @param {string} data.receiver_address - 收货地址
 * @returns {Promise}
 */
export function createOrderApi(data) {
  return request.post('/orders', data)
}

/**
 * 取消订单
 * 
 * @param {number} orderId - 订单ID
 * @returns {Promise}
 */
export function cancelOrderApi(orderId) {
  return request.patch(`/orders/${orderId}/cancel`)
}

/**
 * 更新订单状态（管理员权限）
 * 
 * @param {number} orderId - 订单ID
 * @param {Object} data - 状态数据
 * @param {string} data.status - 订单状态
 * @returns {Promise}
 */
export function updateOrderStatusApi(orderId, data) {
  return request.patch(`/orders/${orderId}/status`, data)
}
