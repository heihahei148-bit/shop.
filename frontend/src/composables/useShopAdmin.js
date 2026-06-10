import { computed, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

import { addCartItemApi, deleteCartItemApi, listCartItemsApi, updateCartItemApi } from '../api/cart'
import { createCategoryApi, listCategoriesApi, updateCategoryApi } from '../api/category'
import { createOrderApi, getOrderDetailApi, listAdminOrdersApi, updateOrderStatusApi } from '../api/order'
import {
  createProductApi,
  deleteProductApi,
  listProductsApi,
  updateProductApi,
  updateProductStatusApi,
} from '../api/product'
import { uploadImageApi } from '../api/upload'
import { getMeApi, listUsersApi, loginApi, logoutApi } from '../api/user'

const loading = ref(false)
const pageLoading = ref(false)
const userInfo = ref(null)
const products = ref([])
const orders = ref([])
const categories = ref([])
const users = ref([])
const cartItems = ref([])
const cartTotalAmount = ref('0.00')
const productTotal = ref(0)
const productDialogVisible = ref(false)
const productDialogMode = ref('create')
const productSubmitLoading = ref(false)
const categorySubmitLoading = ref(false)
const categoryEditVisible = ref(false)
const categoryEditLoading = ref(false)
const orderDetailVisible = ref(false)
const orderDetailLoading = ref(false)
const orderDetail = ref(null)
const cartSubmitLoading = ref(false)
const cartAddLoading = ref(false)
const orderCreateLoading = ref(false)
const imageUploadLoading = ref(false)

const loginForm = reactive({
  username: 'admin',
  password: '123456',
})

const productQuery = reactive({
  keyword: '',
  category_id: '',
  status: '',
})

const categoryForm = reactive({
  name: '',
  sort: 0,
})

const categoryEditForm = reactive({
  id: null,
  name: '',
  sort: 0,
  is_active: true,
})

const productForm = reactive({
  id: null,
  category_id: '',
  name: '',
  description: '',
  price: 0,
  stock: 0,
  cover_url: '',
  status: 'off',
})

const cartAddForm = reactive({
  product_id: '',
  quantity: 1,
})

const orderForm = reactive({
  receiver_name: '张三',
  receiver_phone: '13800000000',
  receiver_address: '北京市朝阳区测试地址 1 号',
})

const isLoggedIn = computed(() => Boolean(userInfo.value))
const isAdmin = computed(() => userInfo.value?.role === 'admin')

const productDialogTitle = computed(() => (productDialogMode.value === 'create' ? '新增商品' : '编辑商品'))

const activeCategoryCount = computed(() => categories.value.filter((item) => item.is_active).length)

const onSaleProducts = computed(() => products.value.filter((item) => item.status === 'on'))

const productStats = computed(() => {
  const onSale = products.value.filter((item) => item.status === 'on').length
  const totalStock = products.value.reduce((sum, item) => sum + Number(item.stock || 0), 0)

  return {
    total: productTotal.value,
    onSale,
    totalStock,
  }
})

const orderStats = computed(() => {
  const pending = orders.value.filter((item) => item.status === 'pending').length
  const cancelled = orders.value.filter((item) => item.status === 'cancelled').length
  const amount = orders.value.reduce((sum, item) => sum + Number(item.total_amount || 0), 0)

  return {
    total: orders.value.length,
    pending,
    cancelled,
    amount: amount.toFixed(2),
  }
})

const userStats = computed(() => {
  return {
    total: users.value.length,
    admin: users.value.filter((item) => item.role === 'admin').length,
    user: users.value.filter((item) => item.role === 'user').length,
  }
})

const cartStats = computed(() => {
  return {
    total: cartItems.value.length,
    quantity: cartItems.value.reduce((sum, item) => sum + Number(item.quantity || 0), 0),
    amount: cartTotalAmount.value,
  }
})

const statusText = {
  on: '上架',
  off: '下架',
  pending: '待付款',
  paid: '已支付',
  shipped: '已发货',
  completed: '已完成',
  cancelled: '已取消',
}

const statusType = {
  on: 'success',
  off: 'info',
  pending: 'warning',
  paid: 'success',
  shipped: 'primary',
  completed: 'success',
  cancelled: 'info',
}

const roleText = {
  admin: '管理员',
  user: '普通用户',
}

const roleType = {
  admin: 'success',
  user: 'info',
}

function getCategoryName(categoryId) {
  const category = categories.value.find((item) => item.id === categoryId)
  return category?.name || `分类 ${categoryId}`
}

function buildProductParams() {
  return {
    page: 1,
    page_size: 100,
    keyword: productQuery.keyword || undefined,
    category_id: productQuery.category_id || undefined,
    status: productQuery.status || undefined,
  }
}

function resetProductForm() {
  productForm.id = null
  productForm.category_id = categories.value[0]?.id || ''
  productForm.name = ''
  productForm.description = ''
  productForm.price = 0
  productForm.stock = 0
  productForm.cover_url = ''
  productForm.status = 'off'
}

function buildProductPayload() {
  return {
    category_id: Number(productForm.category_id),
    name: productForm.name.trim(),
    description: productForm.description.trim() || null,
    price: String(productForm.price),
    stock: Number(productForm.stock),
    cover_url: productForm.cover_url.trim() || null,
    status: productForm.status,
  }
}

function isPositiveInteger(value) {
  return Number.isInteger(Number(value)) && Number(value) > 0
}

function isValidPhone(value) {
  return /^1[3-9]\d{9}$/.test(value)
}

function isValidUrl(value) {
  if (!value) {
    return true
  }

  try {
    const url = new URL(value)
    return url.protocol === 'http:' || url.protocol === 'https:'
  } catch {
    return false
  }
}

function validateCategoryName(name) {
  const value = name.trim()

  if (value.length < 2 || value.length > 50) {
    ElMessage.warning('分类名称长度应为 2-50 个字符')
    return false
  }

  return true
}

function validateProductForm() {
  const name = productForm.name.trim()

  if (!productForm.category_id) {
    ElMessage.warning('请先选择商品分类')
    return false
  }

  if (name.length < 2 || name.length > 100) {
    ElMessage.warning('商品名称长度应为 2-100 个字符')
    return false
  }

  if (Number(productForm.price) <= 0) {
    ElMessage.warning('商品价格必须大于 0')
    return false
  }

  if (!Number.isInteger(Number(productForm.stock)) || Number(productForm.stock) < 0) {
    ElMessage.warning('商品库存必须是大于等于 0 的整数')
    return false
  }

  if (!isValidUrl(productForm.cover_url.trim())) {
    ElMessage.warning('封面 URL 必须以 http:// 或 https:// 开头')
    return false
  }

  return true
}

function validateOrderForm() {
  const receiverName = orderForm.receiver_name.trim()
  const receiverPhone = orderForm.receiver_phone.trim()
  const receiverAddress = orderForm.receiver_address.trim()

  if (receiverName.length < 2 || receiverName.length > 30) {
    ElMessage.warning('收货人姓名长度应为 2-30 个字符')
    return false
  }

  if (!isValidPhone(receiverPhone)) {
    ElMessage.warning('请输入正确的 11 位手机号')
    return false
  }

  if (receiverAddress.length < 5 || receiverAddress.length > 255) {
    ElMessage.warning('收货地址长度应为 5-255 个字符')
    return false
  }

  return true
}

function clearAuth() {
  localStorage.removeItem('token')
  localStorage.removeItem('role')
  userInfo.value = null
}

function resetBusinessState() {
  products.value = []
  orders.value = []
  categories.value = []
  users.value = []
  cartItems.value = []
  cartTotalAmount.value = '0.00'
  productTotal.value = 0
  orderDetail.value = null
}

async function handleLogin() {
  loading.value = true

  try {
    const res = await loginApi(loginForm)
    localStorage.setItem('token', res.data.access_token)
    ElMessage.success('登录成功')
    await loadUserInfo()
    return true
  } finally {
    loading.value = false
  }
}

async function loadUserInfo() {
  const res = await getMeApi()
  userInfo.value = res.data
  localStorage.setItem('role', res.data.role)
}

async function loadCategories() {
  const res = await listCategoriesApi()
  categories.value = res.data || []
}

async function loadProducts() {
  const productRes = await listProductsApi(buildProductParams())
  products.value = productRes.data.items || []
  productTotal.value = productRes.data.total || 0
}

async function loadOrders() {
  if (!isAdmin.value) {
    orders.value = []
    return
  }

  const orderRes = await listAdminOrdersApi()
  orders.value = orderRes.data || []
}

async function loadUsers() {
  if (!isAdmin.value) {
    users.value = []
    return
  }

  const userRes = await listUsersApi()
  users.value = userRes.data || []
}

async function loadCartItems() {
  const cartRes = await listCartItemsApi()
  cartItems.value = cartRes.data.items || []
  cartTotalAmount.value = cartRes.data.total_amount || '0.00'
}

async function loadDashboardData() {
  await Promise.all([loadCategories(), loadProducts(), loadOrders(), loadUsers(), loadCartItems()])
}

async function loadRouteData(routeName) {
  pageLoading.value = true

  try {
    if (routeName === 'dashboard') {
      await loadDashboardData()
      return
    }

    if (routeName === 'categories') {
      await loadCategories()
      return
    }

    if (routeName === 'products') {
      await Promise.all([loadCategories(), loadProducts()])
      return
    }

    if (routeName === 'orders') {
      await loadOrders()
      return
    }

    if (routeName === 'users') {
      await loadUsers()
      return
    }

    if (routeName === 'cart') {
      await Promise.all([loadProducts(), loadCartItems()])
    }
  } finally {
    pageLoading.value = false
  }
}

async function restoreSession() {
  const token = localStorage.getItem('token')

  if (!token) {
    return false
  }

  try {
    await loadUserInfo()
    return true
  } catch {
    clearAuth()
    resetBusinessState()
    return false
  }
}

async function handleCreateCategory() {
  if (!validateCategoryName(categoryForm.name)) {
    return
  }

  categorySubmitLoading.value = true

  try {
    await createCategoryApi({
      name: categoryForm.name.trim(),
      sort: Number(categoryForm.sort || 0),
    })
    ElMessage.success('分类创建成功')
    categoryForm.name = ''
    categoryForm.sort = 0
    await loadCategories()
  } finally {
    categorySubmitLoading.value = false
  }
}

function openEditCategoryDialog(row) {
  categoryEditForm.id = row.id
  categoryEditForm.name = row.name
  categoryEditForm.sort = row.sort
  categoryEditForm.is_active = row.is_active
  categoryEditVisible.value = true
}

async function handleSubmitCategoryEdit() {
  if (!validateCategoryName(categoryEditForm.name)) {
    return
  }

  categoryEditLoading.value = true

  try {
    await updateCategoryApi(categoryEditForm.id, {
      name: categoryEditForm.name.trim(),
      sort: Number(categoryEditForm.sort || 0),
      is_active: categoryEditForm.is_active,
    })
    ElMessage.success('分类更新成功')
    categoryEditVisible.value = false
    await loadCategories()
    await loadProducts()
  } finally {
    categoryEditLoading.value = false
  }
}

async function handleToggleCategoryActive(row) {
  await updateCategoryApi(row.id, { is_active: !row.is_active })
  ElMessage.success(row.is_active ? '分类已禁用' : '分类已启用')
  await loadCategories()
}

async function handleSearchProducts() {
  await loadProducts()
}

async function handleResetProductQuery() {
  productQuery.keyword = ''
  productQuery.category_id = ''
  productQuery.status = ''
  await loadProducts()
}

function openCreateProductDialog() {
  resetProductForm()
  productDialogMode.value = 'create'
  productDialogVisible.value = true
}

function openEditProductDialog(row) {
  productDialogMode.value = 'edit'
  productForm.id = row.id
  productForm.category_id = row.category_id
  productForm.name = row.name
  productForm.description = row.description || ''
  productForm.price = Number(row.price)
  productForm.stock = Number(row.stock)
  productForm.cover_url = row.cover_url || ''
  productForm.status = row.status
  productDialogVisible.value = true
}

async function handleSubmitProduct() {
  if (!validateProductForm()) {
    return
  }

  productSubmitLoading.value = true

  try {
    const payload = buildProductPayload()

    if (productDialogMode.value === 'create') {
      await createProductApi(payload)
      ElMessage.success('商品创建成功')
    } else {
      await updateProductApi(productForm.id, payload)
      ElMessage.success('商品更新成功')
    }

    productDialogVisible.value = false
    await loadProducts()
  } finally {
    productSubmitLoading.value = false
  }
}

async function handleUploadProductImage(file) {
  const isImage = ['image/jpeg', 'image/png', 'image/webp', 'image/gif'].includes(file.type)

  if (!isImage) {
    ElMessage.warning('仅支持 jpg、png、webp、gif 图片')
    return false
  }

  if (file.size > 5 * 1024 * 1024) {
    ElMessage.warning('图片大小不能超过 5MB')
    return false
  }

  imageUploadLoading.value = true

  try {
    const res = await uploadImageApi(file)
    productForm.cover_url = res.data.url
    ElMessage.success('图片上传成功')
  } finally {
    imageUploadLoading.value = false
  }

  return false
}

async function handleToggleProductStatus(row) {
  const nextStatus = row.status === 'on' ? 'off' : 'on'

  await updateProductStatusApi(row.id, { status: nextStatus })
  ElMessage.success(nextStatus === 'on' ? '商品已上架' : '商品已下架')
  await loadProducts()
}

async function handleDeleteProduct(row) {
  await ElMessageBox.confirm(`确定删除商品「${row.name}」吗？`, '删除商品', {
    type: 'warning',
    confirmButtonText: '删除',
    cancelButtonText: '取消',
  })

  await deleteProductApi(row.id)
  ElMessage.success('商品删除成功')
  await loadProducts()
}

async function openOrderDetailDialog(row) {
  orderDetailVisible.value = true
  orderDetailLoading.value = true
  orderDetail.value = null

  try {
    const res = await getOrderDetailApi(row.id)
    orderDetail.value = res.data
  } finally {
    orderDetailLoading.value = false
  }
}

async function handleUpdateOrderStatus(row, status) {
  await updateOrderStatusApi(row.id, { status })
  ElMessage.success('订单状态已更新')
  await loadOrders()
}

async function handleAddCartItem() {
  if (!cartAddForm.product_id) {
    ElMessage.warning('请选择商品')
    return
  }

  if (!isPositiveInteger(cartAddForm.quantity)) {
    ElMessage.warning('购物车数量必须是正整数')
    return
  }

  const product = products.value.find((item) => item.id === cartAddForm.product_id)
  if (product && Number(cartAddForm.quantity) > Number(product.stock)) {
    ElMessage.warning('加入数量不能超过当前库存')
    return
  }

  cartAddLoading.value = true

  try {
    await addCartItemApi({
      product_id: Number(cartAddForm.product_id),
      quantity: Number(cartAddForm.quantity),
    })
    ElMessage.success('已加入购物车')
    cartAddForm.quantity = 1
    await loadCartItems()
  } finally {
    cartAddLoading.value = false
  }
}

async function handleCartQuantityChange(row, quantity) {
  if (!isPositiveInteger(quantity)) {
    ElMessage.warning('购物车数量必须是正整数')
    await loadCartItems()
    return
  }

  if (Number(quantity) > Number(row.stock)) {
    ElMessage.warning('购买数量不能超过库存')
    await loadCartItems()
    return
  }

  if (Number(quantity) === Number(row.quantity)) {
    return
  }

  cartSubmitLoading.value = true

  try {
    await updateCartItemApi(row.id, { quantity: Number(quantity) })
    ElMessage.success('购物车数量已更新')
    await loadCartItems()
  } finally {
    cartSubmitLoading.value = false
  }
}

async function handleDeleteCartItem(row) {
  await deleteCartItemApi(row.id)
  ElMessage.success('购物车商品已删除')
  await loadCartItems()
}

async function handleCreateOrder() {
  if (!cartItems.value.length) {
    ElMessage.warning('购物车为空，不能下单')
    return false
  }

  if (!validateOrderForm()) {
    return false
  }

  orderCreateLoading.value = true

  try {
    await createOrderApi({
      receiver_name: orderForm.receiver_name.trim(),
      receiver_phone: orderForm.receiver_phone.trim(),
      receiver_address: orderForm.receiver_address.trim(),
    })
    ElMessage.success('订单创建成功')
    await Promise.all([loadCartItems(), loadProducts(), loadOrders()])
    return true
  } finally {
    orderCreateLoading.value = false
  }
}

async function handleLogout() {
  if (localStorage.getItem('token')) {
    try {
      await logoutApi()
    } catch {
      // 本地退出优先，接口失败时也清理前端登录态。
    }
  }

  clearAuth()
  resetBusinessState()
  ElMessage.success('已退出登录')
}

function handleAuthExpired() {
  clearAuth()
  resetBusinessState()
}

export function useShopAdmin() {
  return {
    activeCategoryCount,
    cartAddForm,
    cartAddLoading,
    cartItems,
    cartStats,
    cartSubmitLoading,
    categories,
    categoryEditForm,
    categoryEditLoading,
    categoryEditVisible,
    categoryForm,
    categorySubmitLoading,
    getCategoryName,
    handleAddCartItem,
    handleAuthExpired,
    handleCartQuantityChange,
    handleCreateCategory,
    handleCreateOrder,
    handleDeleteCartItem,
    handleDeleteProduct,
    handleLogin,
    handleLogout,
    handleResetProductQuery,
    handleSearchProducts,
    handleSubmitCategoryEdit,
    handleSubmitProduct,
    handleToggleCategoryActive,
    handleToggleProductStatus,
    handleUploadProductImage,
    handleUpdateOrderStatus,
    imageUploadLoading,
    isAdmin,
    isLoggedIn,
    loadCartItems,
    loadCategories,
    loadOrders,
    loadProducts,
    loadRouteData,
    loadUsers,
    loading,
    loginForm,
    onSaleProducts,
    openCreateProductDialog,
    openEditCategoryDialog,
    openEditProductDialog,
    openOrderDetailDialog,
    orderCreateLoading,
    orderDetail,
    orderDetailLoading,
    orderDetailVisible,
    orderForm,
    orderStats,
    orders,
    pageLoading,
    productDialogTitle,
    productDialogVisible,
    productForm,
    productQuery,
    productStats,
    productSubmitLoading,
    products,
    restoreSession,
    roleText,
    roleType,
    statusText,
    statusType,
    userInfo,
    userStats,
    users,
  }
}
