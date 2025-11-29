# 服务订单平台 (Service Order Platform)

一个功能完善的B2B/B2C服务订单管理系统，专为工厂提供在线服务订购、订单管理、支付和客服沟通的一站式解决方案。

## 项目简介

本系统是一个现代化的服务订单平台，提供客户侧和管理后台两套系统，支持在线订单、支付、大文件上传和实时客服沟通等功能。

### 核心功能

#### 客户侧功能
- ✅ 用户注册/登录（支持JWT认证）
- ✅ 服务浏览与价格查询
- ✅ 在线下单（支持微信/支付宝支付或月结）
- ✅ 大文件上传（支持最高2GB文件）
- ✅ 订单状态查看
- ✅ 在线客服沟通（WebSocket实时通信）

#### 管理后台功能
- ✅ 订单管理（查看、处理、更新状态）
- ✅ 客户文件下载
- ✅ 成品文件上传
- ✅ 客服沟通系统
- ✅ 用户管理
- ✅ 服务管理
- ✅ 支付与退款管理
- ✅ 数据统计

## 技术栈

### 后端
- **框架**: Django 4.2 + Django REST Framework
- **数据库**: PostgreSQL 15
- **缓存**: Redis 7
- **异步任务**: Celery
- **WebSocket**: Django Channels + Daphne
- **认证**: JWT (djangorestframework-simplejwt)
- **支付**: 微信支付 + 支付宝

### 前端
- **框架**: Vue.js 3
- **状态管理**: Pinia
- **UI组件**: Element Plus
- **路由**: Vue Router 4
- **HTTP客户端**: Axios

### 部署
- **容器化**: Docker + Docker Compose
- **Web服务器**: Nginx
- **WSGI/ASGI**: Daphne

## 项目结构

```
Shannan/
├── backend/                    # Django后端
│   ├── config/                # 项目配置
│   │   ├── settings.py       # Django设置
│   │   ├── urls.py           # URL路由
│   │   ├── asgi.py           # ASGI配置
│   │   └── wsgi.py           # WSGI配置
│   ├── apps/                  # 应用模块
│   │   ├── users/            # 用户管理
│   │   ├── services/         # 服务管理
│   │   ├── orders/           # 订单管理
│   │   ├── payments/         # 支付模块
│   │   ├── files/            # 文件管理（支持大文件分片上传）
│   │   └── chat/             # 客服沟通（WebSocket）
│   ├── requirements.txt       # Python依赖
│   ├── manage.py             # Django管理脚本
│   ├── Dockerfile            # Docker配置
│   └── .env.example          # 环境变量示例
├── frontend/                  # Vue.js前端
│   ├── src/
│   │   ├── views/            # 页面组件
│   │   ├── components/       # 公共组件
│   │   ├── stores/           # Pinia状态管理
│   │   ├── utils/            # 工具函数
│   │   └── router/           # 路由配置
│   ├── package.json          # NPM依赖
│   ├── vue.config.js         # Vue配置
│   ├── Dockerfile            # Docker配置
│   └── nginx.conf            # Nginx配置
├── nginx/                     # Nginx反向代理
│   └── nginx.conf            # 主配置文件
├── docker-compose.yml         # Docker Compose配置
└── README.md                  # 项目文档
```

## 快速开始

### 环境要求
- Docker >= 20.10
- Docker Compose >= 2.0
- 或者本地环境：
  - Python >= 3.11
  - Node.js >= 18
  - PostgreSQL >= 15
  - Redis >= 7

### 使用Docker部署（推荐）

1. **克隆项目**
```bash
git clone <repository-url>
cd Shannan
```

2. **配置环境变量**
```bash
cp backend/.env.example backend/.env
# 编辑 backend/.env 文件，配置数据库、支付等参数
```

3. **启动所有服务**
```bash
docker-compose up -d
```

4. **创建超级用户**
```bash
docker-compose exec backend python manage.py createsuperuser
```

5. **访问系统**
- 前端：http://localhost
- 后端API：http://localhost/api/
- Django Admin：http://localhost/admin/
- API文档：http://localhost/swagger/

### 本地开发部署

#### 后端部署

1. **创建虚拟环境**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **配置环境变量**
```bash
cp .env.example .env
# 编辑 .env 文件
```

4. **数据库迁移**
```bash
python manage.py migrate
```

5. **创建超级用户**
```bash
python manage.py createsuperuser
```

6. **启动开发服务器**
```bash
# ASGI服务器（支持WebSocket）
daphne -b 0.0.0.0 -p 8000 config.asgi:application

# 或使用传统WSGI（不支持WebSocket）
python manage.py runserver
```

7. **启动Celery Worker（新终端）**
```bash
celery -A config worker -l info
```

#### 前端部署

1. **安装依赖**
```bash
cd frontend
npm install
```

2. **启动开发服务器**
```bash
npm run serve
```

3. **构建生产版本**
```bash
npm run build
```

## API文档

系统提供了完整的API文档：
- Swagger UI: http://localhost:8000/swagger/
- ReDoc: http://localhost:8000/redoc/

### 主要API端点

#### 用户认证
- `POST /api/users/register/` - 用户注册
- `POST /api/users/login/` - 用户登录
- `POST /api/users/token/refresh/` - 刷新Token
- `GET /api/users/me/` - 获取当前用户信息
- `POST /api/users/change_password/` - 修改密码

#### 服务管理
- `GET /api/services/` - 获取服务列表
- `GET /api/services/{id}/` - 获取服务详情
- `GET /api/services/categories/` - 获取服务分类
- `GET /api/services/{id}/calculate_price/` - 计算价格

#### 订单管理
- `GET /api/orders/` - 获取订单列表
- `POST /api/orders/` - 创建订单
- `GET /api/orders/{id}/` - 获取订单详情
- `POST /api/orders/{id}/update_status/` - 更新订单状态
- `GET /api/orders/statistics/` - 订单统计（管理员）

#### 文件管理
- `POST /api/files/initiate_upload/` - 初始化分片上传
- `POST /api/files/upload_chunk/` - 上传文件分片
- `GET /api/files/upload_status/` - 查询上传状态
- `GET /api/files/` - 获取文件列表

#### 支付管理
- `POST /api/payments/create_payment/` - 创建支付
- `POST /api/payments/wechat_callback/` - 微信支付回调
- `POST /api/payments/alipay_callback/` - 支付宝回调
- `GET /api/payments/{id}/query_status/` - 查询支付状态

#### 客服沟通
- `POST /api/chat/rooms/get_or_create/` - 获取或创建聊天室
- `POST /api/chat/rooms/{id}/mark_as_read/` - 标记消息为已读
- `GET /api/chat/messages/` - 获取消息列表
- `POST /api/chat/messages/` - 发送消息
- `WebSocket ws://localhost/ws/chat/{room_id}/` - WebSocket连接

## 核心特性详解

### 1. 大文件上传（最高2GB）

系统支持分片上传，客户端将大文件分成多个小块上传，服务器端自动合并：

```javascript
// 前端示例
const uploadLargeFile = async (file, orderId) => {
  // 1. 初始化上传
  const initResponse = await api.post('/api/files/initiate_upload/', {
    file_name: file.name,
    file_size: file.size,
    order_id: orderId,
    chunk_size: 2097152 // 2MB
  })

  const { upload_id, chunk_size, total_chunks } = initResponse.data

  // 2. 分片上传
  for (let i = 0; i < total_chunks; i++) {
    const start = i * chunk_size
    const end = Math.min(start + chunk_size, file.size)
    const chunk = file.slice(start, end)

    const formData = new FormData()
    formData.append('upload_id', upload_id)
    formData.append('chunk_number', i)
    formData.append('chunk_data', chunk)

    await api.post('/api/files/upload_chunk/', formData)
  }
}
```

### 2. 支付集成

系统集成了微信支付和支付宝：

- **微信支付**: 扫码支付（NATIVE）
- **支付宝**: 网页支付
- **月结**: 企业客户可使用月结方式

配置支付参数：
```bash
# backend/.env
WECHAT_PAY_APP_ID=your_app_id
WECHAT_PAY_MCH_ID=your_mch_id
WECHAT_PAY_API_KEY=your_api_key

ALIPAY_APP_ID=your_app_id
ALIPAY_APP_PRIVATE_KEY_PATH=/path/to/private_key.pem
ALIPAY_ALIPAY_PUBLIC_KEY_PATH=/path/to/public_key.pem
```

### 3. WebSocket实时通信

客服沟通使用WebSocket实现实时消息推送：

```javascript
// 前端连接示例
const connectWebSocket = (roomId) => {
  const ws = new WebSocket(`ws://localhost/ws/chat/${roomId}/`)

  ws.onmessage = (event) => {
    const data = JSON.parse(event.data)
    if (data.type === 'message') {
      // 处理新消息
      handleNewMessage(data.message)
    }
  }

  ws.send(JSON.stringify({
    type: 'text',
    content: '你好'
  }))
}
```

### 4. 权限管理

系统实现了基于角色的访问控制（RBAC）：

- **客户（customer）**: 只能查看和操作自己的订单
- **客服（service）**: 可以查看所有订单并与客户沟通
- **管理员（admin）**: 拥有完整权限

## 数据库模型

### 用户模型
- User: 扩展的用户模型，包含用户类型、支付方式等
- UserProfile: 用户详细信息

### 服务模型
- ServiceCategory: 服务分类
- Service: 服务项目
- PriceRule: 阶梯价格规则

### 订单模型
- Order: 订单主表
- OrderStatusLog: 订单状态变更日志

### 文件模型
- OrderFile: 订单文件
- ChunkedUpload: 分片上传记录

### 支付模型
- Payment: 支付记录
- Refund: 退款记录

### 沟通模型
- ChatRoom: 聊天室
- Message: 消息记录

## 安全特性

1. **JWT认证**: 使用JWT token进行API认证
2. **密码加密**: 使用Django内置的PBKDF2算法
3. **CORS配置**: 跨域请求控制
4. **SQL注入防护**: 使用ORM防止SQL注入
5. **XSS防护**: 前端输入验证和转义
6. **文件上传安全**: 文件类型和大小限制
7. **权限隔离**: 客户数据完全隔离

## 性能优化

1. **数据库索引**: 关键字段添加索引
2. **Redis缓存**: 缓存热点数据
3. **静态文件CDN**: 支持CDN部署
4. **Nginx压缩**: Gzip压缩减少传输
5. **异步任务**: Celery处理耗时操作
6. **分页查询**: 所有列表接口支持分页

## 监控与日志

- Django日志配置
- Nginx访问日志和错误日志
- Celery任务监控
- 数据库慢查询日志

## 常见问题

### 1. 如何添加新的服务类型？

登录Django Admin后台，在"服务管理"中添加服务分类和服务项目。

### 2. 如何配置支付？

在`.env`文件中配置微信支付和支付宝的相关参数，并上传相应的密钥文件。

### 3. 大文件上传失败怎么办？

检查以下配置：
- Django `DATA_UPLOAD_MAX_MEMORY_SIZE` 设置
- Nginx `client_max_body_size` 设置
- 网络超时时间配置

### 4. WebSocket连接失败？

确保：
- 使用Daphne而不是runserver
- Redis正常运行
- Nginx WebSocket代理配置正确

## 开发规范

1. **代码风格**: 遵循PEP 8（Python）和Vue.js官方风格指南
2. **提交规范**: 使用语义化提交信息
3. **分支管理**: Git Flow工作流
4. **测试**: 编写单元测试和集成测试

## 贡献指南

欢迎提交Issue和Pull Request！

## 许可证

本项目采用 MIT 许可证。

## 联系方式

如有问题，请通过以下方式联系：
- Email: contact@example.com
- Issue: 提交GitHub Issue

## 更新日志

### v1.0.0 (2024-01-01)
- 初始版本发布
- 实现核心功能
- 支持Docker部署

---

**注意**: 本系统仅供学习和商业使用。使用前请修改所有默认密钥和配置。
