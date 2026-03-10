## 1. 架构设计

```mermaid
graph TD
  A[用户浏览器] --> B[Streamlit应用]
  B --> C[Supabase客户端]
  C --> D[Supabase认证服务]
  C --> E[Supabase数据库]
  C --> F[Supabase存储服务]
  
  subgraph "前端应用层"
    B
  end
  
  subgraph "后端服务层(Supabase)"
    D
    E
    F
  end
```

## 2. 技术栈描述

- **前端框架**: Streamlit@1.28 - Python轻量级Web框架，适合快速开发数据应用
- **数据库**: Supabase(PostgreSQL) - 提供完整的后端服务，包括认证、数据库、存储
- **图片处理**: Pillow@10.0 - Python图像处理库，用于图片压缩和格式转换
- **数据验证**: Pydantic@2.4 - 数据验证和设置管理
- **初始化工具**: pipenv - Python包管理和虚拟环境

## 3. 路由定义

Streamlit采用页面式路由，基于文件结构自动创建路由：

| 路由 | 目的 |
|------|------|
| / | 首页，展示推荐菜谱和搜索功能 |
| /recipe/{id} | 菜谱详情页，显示完整菜谱信息和互动功能 |
| /profile | 个人中心，用户个人信息和菜谱管理 |
| /create-recipe | 创建菜谱页面，表单编辑和图片上传 |
| /orders | 订单管理页面，查看和管理订单 |
| /search | 搜索结果页面，展示筛选后的菜谱列表 |

## 4. 数据模型定义

### 4.1 实体关系图

```mermaid
erDiagram
  USERS ||--o{ RECIPES : creates
  USERS ||--o{ ORDERS : places
  USERS ||--o{ COMMENTS : writes
  USERS ||--o{ FAVORITES : marks
  RECIPES ||--o{ COMMENTS : receives
  RECIPES ||--o{ FAVORITES : receives
  RECIPES ||--o{ ORDER_ITEMS : contains
  ORDERS ||--o{ ORDER_ITEMS : contains
  RECIPES ||--o{ RECIPE_IMAGES : has
  RECIPES ||--o{ RECIPE_STEPS : has
  RECIPES ||--o{ RECIPE_INGREDIENTS : contains

  USERS {
    uuid id PK
    string email UK
    string password_hash
    string username
    string avatar_url
    string phone
    string role
    timestamp created_at
    timestamp updated_at
  }
  
  RECIPES {
    uuid id PK
    uuid user_id FK
    string title
    text description
    string cuisine_type
    string difficulty
    integer prep_time
    integer cook_time
    integer servings
    string main_image_url
    boolean is_active
    timestamp created_at
    timestamp updated_at
  }
  
  RECIPE_IMAGES {
    uuid id PK
    uuid recipe_id FK
    string image_url
    integer sort_order
    boolean is_main
  }
  
  RECIPE_STEPS {
    uuid id PK
    uuid recipe_id FK
    integer step_number
    text instruction
    string image_url
  }
  
  RECIPE_INGREDIENTS {
    uuid id PK
    uuid recipe_id FK
    string name
    string quantity
    string unit
  }
  
  ORDERS {
    uuid id PK
    uuid user_id FK
    string status
    decimal total_amount
    string delivery_address
    string phone_number
    string notes
    timestamp order_time
    timestamp delivery_time
  }
  
  ORDER_ITEMS {
    uuid id PK
    uuid order_id FK
    uuid recipe_id FK
    integer quantity
    decimal unit_price
  }
  
  COMMENTS {
    uuid id PK
    uuid user_id FK
    uuid recipe_id FK
    text content
    integer rating
    timestamp created_at
  }
  
  FAVORITES {
    uuid id PK
    uuid user_id FK
    uuid recipe_id FK
    timestamp created_at
  }
```

### 4.2 数据定义语言

```sql
-- 用户表
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email VARCHAR(255) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  username VARCHAR(100) NOT NULL,
  avatar_url TEXT,
  phone VARCHAR(20),
  role VARCHAR(20) DEFAULT 'user' CHECK (role IN ('user', 'creator', 'admin')),
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 菜谱表
CREATE TABLE recipes (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id) ON DELETE CASCADE,
  title VARCHAR(255) NOT NULL,
  description TEXT,
  cuisine_type VARCHAR(50),
  difficulty VARCHAR(20) CHECK (difficulty IN ('easy', 'medium', 'hard')),
  prep_time INTEGER,
  cook_time INTEGER,
  servings INTEGER,
  main_image_url TEXT,
  is_active BOOLEAN DEFAULT true,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 菜谱图片表
CREATE TABLE recipe_images (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  recipe_id UUID REFERENCES recipes(id) ON DELETE CASCADE,
  image_url TEXT NOT NULL,
  sort_order INTEGER DEFAULT 0,
  is_main BOOLEAN DEFAULT false
);

-- 制作步骤表
CREATE TABLE recipe_steps (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  recipe_id UUID REFERENCES recipes(id) ON DELETE CASCADE,
  step_number INTEGER NOT NULL,
  instruction TEXT NOT NULL,
  image_url TEXT
);

-- 食材表
CREATE TABLE recipe_ingredients (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  recipe_id UUID REFERENCES recipes(id) ON DELETE CASCADE,
  name VARCHAR(255) NOT NULL,
  quantity VARCHAR(50),
  unit VARCHAR(20)
);

-- 订单表
CREATE TABLE orders (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id) ON DELETE CASCADE,
  status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'confirmed', 'preparing', 'delivered', 'cancelled')),
  total_amount DECIMAL(10,2),
  delivery_address TEXT NOT NULL,
  phone_number VARCHAR(20) NOT NULL,
  notes TEXT,
  order_time TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  delivery_time TIMESTAMP WITH TIME ZONE
);

-- 订单项表
CREATE TABLE order_items (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  order_id UUID REFERENCES orders(id) ON DELETE CASCADE,
  recipe_id UUID REFERENCES recipes(id) ON DELETE CASCADE,
  quantity INTEGER NOT NULL CHECK (quantity > 0),
  unit_price DECIMAL(10,2) NOT NULL
);

-- 评论表
CREATE TABLE comments (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id) ON DELETE CASCADE,
  recipe_id UUID REFERENCES recipes(id) ON DELETE CASCADE,
  content TEXT NOT NULL,
  rating INTEGER CHECK (rating >= 1 AND rating <= 5),
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 收藏表
CREATE TABLE favorites (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id) ON DELETE CASCADE,
  recipe_id UUID REFERENCES recipes(id) ON DELETE CASCADE,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  UNIQUE(user_id, recipe_id)
);

-- 创建索引
CREATE INDEX idx_recipes_user_id ON recipes(user_id);
CREATE INDEX idx_recipes_created_at ON recipes(created_at DESC);
CREATE INDEX idx_recipes_cuisine_type ON recipes(cuisine_type);
CREATE INDEX idx_orders_user_id ON orders(user_id);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_comments_recipe_id ON comments(recipe_id);
CREATE INDEX idx_favorites_user_id ON favorites(user_id);

-- Supabase RLS策略
ALTER TABLE recipes ENABLE ROW LEVEL SECURITY;
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE comments ENABLE ROW LEVEL SECURITY;
ALTER TABLE favorites ENABLE ROW LEVEL SECURITY;

-- 菜谱访问策略
CREATE POLICY "公开菜谱可查看" ON recipes FOR SELECT USING (is_active = true);
CREATE POLICY "用户可管理自己的菜谱" ON recipes FOR ALL USING (auth.uid() = user_id);

-- 订单访问策略
CREATE POLICY "用户可查看自己的订单" ON orders FOR SELECT USING (auth.uid() = user_id);
CREATE POLICY "用户可创建订单" ON orders FOR INSERT WITH CHECK (auth.uid() = user_id);

-- 评论访问策略
CREATE POLICY "公开评论可查看" ON comments FOR SELECT USING (true);
CREATE POLICY "认证用户可发表评论" ON comments FOR INSERT WITH CHECK (auth.uid() = user_id);

-- 收藏访问策略
CREATE POLICY "用户可管理自己的收藏" ON favorites FOR ALL USING (auth.uid() = user_id);
```

## 5. 性能优化策略

### 5.1 图片优化
- 上传时自动压缩至最大1080p，文件大小控制在2MB以内
- 生成多种尺寸缩略图(200x200, 400x400, 800x800)
- 使用WebP格式，不支持时回退到JPEG
- 实现懒加载和渐进式加载

### 5.2 数据加载优化
- 分页加载，每页20个菜谱
- 搜索使用全文索引和模糊匹配
- 热门数据缓存到Redis(可选)
- 数据库查询优化，避免N+1问题

### 5.3 部署优化
- 使用Docker容器化部署
- 配置CDN加速静态资源
- 数据库连接池配置
- 监控和日志记录

## 6. 部署方案

### 6.1 一键部署脚本
```bash
#!/bin/bash
# deploy.sh - 一键部署脚本

# 安装依赖
pip install -r requirements.txt

# 初始化数据库
python init_db.py

# 启动应用
streamlit run app.py --server.port=8501 --server.address=0.0.0.0
```

### 6.2 Docker部署
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### 6.3 云部署平台支持
- **Streamlit Cloud**: 直接GitHub集成，自动部署
- **Heroku**: 支持Python应用，免费层足够初期使用
- **Railway**: 现代化部署平台，支持数据库集成
- **Supabase**: 提供完整后端服务，包含托管数据库