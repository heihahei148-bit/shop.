/**
 * 用户相关 API
 *
 * 提供用户登录、登出、获取用户信息等接口调用。
 */
import request from "./request";

/**
 * 用户登录
 *
 * @param {Object} data - 登录数据
 * @param {string} data.username - 用户名
 * @param {string} data.password - 密码
 * @returns {Promise}
 */
export function loginApi(data) {
  return request.post("/users/login", data);
}

/**
 * 获取当前用户信息
 *
 * @returns {Promise}
 */
export function getMeApi() {
  return request.get("/users/me");
}

/**
 * 用户登出
 *
 * @returns {Promise}
 */
export function logoutApi() {
  return request.post("/users/logout");
}

/**
 * 获取用户列表（管理员权限）
 *
 * @returns {Promise}
 */
export function listUsersApi() {
  return request.get("/users/admin/list");
}
