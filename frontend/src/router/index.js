import { createRouter, createWebHistory } from 'vue-router'

import CartView from '../views/CartView.vue'
import CategoryView from '../views/CategoryView.vue'
import DashboardView from '../views/DashboardView.vue'
import OrderView from '../views/OrderView.vue'
import ProductView from '../views/ProductView.vue'
import UserView from '../views/UserView.vue'

const routes = [
  {
    path: '/',
    redirect: '/dashboard',
  },
  {
    path: '/dashboard',
    name: 'dashboard',
    component: DashboardView,
    meta: {
      title: '工作台',
    },
  },
  {
    path: '/categories',
    name: 'categories',
    component: CategoryView,
    meta: {
      title: '分类管理',
      requiresAdmin: true,
    },
  },
  {
    path: '/products',
    name: 'products',
    component: ProductView,
    meta: {
      title: '商品管理',
      requiresAdmin: true,
    },
  },
  {
    path: '/orders',
    name: 'orders',
    component: OrderView,
    meta: {
      title: '订单管理',
      requiresAdmin: true,
    },
  },
  {
    path: '/users',
    name: 'users',
    component: UserView,
    meta: {
      title: '用户管理',
      requiresAdmin: true,
    },
  },
  {
    path: '/cart',
    name: 'cart',
    component: CartView,
    meta: {
      title: '购物车管理',
    },
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/dashboard',
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to) => {
  const token = localStorage.getItem('token')
  const role = localStorage.getItem('role')

  if (to.meta.requiresAdmin && (!token || role !== 'admin')) {
    return '/dashboard'
  }

  return true
})

export default router
