# Shop Mall 商城全栈管理系统

本项目是一个本地可完整演示的商城后台管理系统，基于 `FastAPI + Vue3 + MySQL`，已完成用户认证、RBAC 权限、商品分类、商品管理、购物车、订单、图片上传、定时关闭超时订单、Vue Router 页面拆分和本地演示数据初始化。

项目目标：不依赖线上服务器，也能在本地把“登录 -> 商品管理 -> 购物车 -> 下单 -> 订单管理 -> 图片上传 -> 权限控制”完整跑通，并能用于简历和面试讲解。

## 技术栈

后端：

- FastAPI
- MySQL 8
- SQLAlchemy Async ORM
- Alembic
- Pydantic
- JWT / HTTPBearer
- RBAC 权限控制
- APScheduler
- Redis，可选
- 阿里云 OSS，可选

前端：

- Vue3
- Vue Router 4
- Element Plus
- Axios
- Vite

本地增强：

- 本地图片上传兜底，不配置 OSS 也能上传商品图
- `/health` 健康检查接口
- `scripts/seed_demo_data.py` 演示数据初始化脚本

## 已完成功能

用户与权限：

- 用户注册、登录、退出
- 密码 bcrypt 哈希存储
- JWT 登录鉴权
- Redis 登录失败限流，可选
- Redis Token 黑名单，可选
- 获取当前登录用户
- 管理员 RBAC 权限控制
- 前端按角色隐藏管理员菜单
- Token 过期后自动清理本地登录态

商品分类：

- 分类列表
- 新增分类
- 编辑分类
- 启用 / 禁用分类

商品管理：

- 商品新增、编辑
- 商品列表
- 商品搜索、分类筛选、状态筛选
- 商品上下架
- 商品软删除
- 商品图片上传
- 前端商品名称、价格、库存、封面 URL 校验

购物车管理：

- 加入购物车
- 购物车列表
- 修改购买数量
- 删除购物车商品
- 数量不能超过库存

订单管理：

- 从购物车创建订单
- 下单扣减库存、清空购物车
- 订单主表与订单明细
- 我的订单列表
- 订单详情
- 取消订单并恢复库存
- 管理员查看全部订单
- 管理员修改订单状态
- APScheduler 定时关闭超时未支付订单并恢复库存

前端页面：

- `/dashboard` 工作台
- `/categories` 分类管理
- `/products` 商品管理
- `/orders` 订单管理
- `/users` 用户管理
- `/cart` 购物车管理

## 项目结构

```text
shop/
  backend/
    app/
      config/      配置读取、数据库、Redis
      model/       SQLAlchemy ORM 模型和 Pydantic 请求模型
      router/      接口路由
      service/     业务逻辑
      tasks/       APScheduler 定时任务
      utils/       统一返回、异常、密码、JWT、上传工具
    migrations/    Alembic 数据库迁移
    scripts/       本地脚本
    static/        本地上传图片目录

  frontend/
    src/
      api/          Axios 请求封装和接口模块
      components/   通用布局组件
      composables/  前端业务状态和方法
      router/       Vue Router 路由配置
      views/        页面视图
```

