# 工具调用数据标注系统

一个用于标注AI工具调用记录的Web应用，支持复杂参数类型和多步骤标注。

## 📋 项目概述

本系统旨在提供一个直观、高效的数据标注界面，用于标注工具调用数据。主要特性：

- ✅ 支持复杂参数类型（对象、数组、联合类型等）
- ✅ 多步骤工具调用标注
- ✅ 参数智能过滤和自动填充
- ✅ 对话历史和关键信息展示
- ✅ 多人协作支持
- ✅ 数据导入导出

## 🏗️ 技术架构

### 后端
- **Python 3.8+**
- **FastAPI**: 现代Web框架
- **MongoDB**: 灵活的文档数据库
- **Motor**: MongoDB异步驱动
- **Pydantic**: 数据验证

### 前端
- **Vue 3**: 渐进式框架
- **TypeScript**: 类型安全
- **Element Plus**: UI组件库
- **Vite**: 快速构建工具
- **Pinia**: 状态管理

## 🚀 快速开始

### 前置要求

- Python 3.8+
- Node.js 16+
- MongoDB 4.4+

### 1. 启动MongoDB

确保MongoDB服务正在运行，并在 `backend/app/config.py` 中配置连接信息。

### 2. 启动后端

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

访问API文档: http://localhost:8000/docs

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev
```

访问应用: http://localhost:5173

## 📖 使用说明

### 1. 导入数据集

1. 在首页点击"导入数据集"
2. 输入数据集名称和描述
3. 上传JSON文件（单条数据或数据数组）
4. 点击"确定导入"

### 2. 查看数据列表

1. 点击数据集卡片进入数据列表
2. 使用筛选和搜索功能查找数据
3. 点击"标注"按钮进入标注页面

### 3. 标注数据

1. 左侧查看原始数据和上下文信息
2. 右侧进行标注：
   - 选择工具
   - 填写参数（必选参数自动展示，可选参数手动添加）
   - 添加多个步骤（如需要）
3. 输入标注人员姓名
4. 点击"提交标注"或"保存草稿"

### 4. 导出数据

在数据列表页点击"导出已标注数据"，下载JSON文件。

## 📁 项目结构

```
data_labeling/
├── backend/              # 后端项目
│   ├── app/
│   │   ├── models/      # 数据模型
│   │   ├── routers/     # API路由
│   │   ├── services/    # 业务逻辑
│   │   ├── database.py  # 数据库连接
│   │   ├── config.py    # 配置
│   │   └── main.py      # 应用入口
│   ├── requirements.txt
│   └── README.md
│
├── frontend/             # 前端项目
│   ├── src/
│   │   ├── api/         # API封装
│   │   ├── components/  # 组件
│   │   ├── router/      # 路由
│   │   ├── stores/      # 状态管理
│   │   ├── types/       # 类型定义
│   │   ├── utils/       # 工具函数
│   │   └── views/       # 页面
│   ├── package.json
│   └── README.md
│
├── 需求.md              # 原始需求文档
├── 需求_优化版.md       # 优化后的需求文档
├── 技术实现方案.md      # 详细技术方案
└── README.md           # 本文件
```

## 🔧 配置

### 后端配置

在 `backend/app/config.py` 中修改：

```python
MONGODB_URL = "mongodb://username:password@host:port"
DATABASE_NAME = "planning_labeling_system"
```

或创建 `backend/.env` 文件。

### 前端配置

在 `frontend/src/api/client.ts` 中修改：

```typescript
baseURL: 'http://localhost:8000/api/v1'
```

## 📚 文档

- [需求文档](需求_优化版.md)
- [技术实现方案](技术实现方案.md)
- [agent_types使用说明](agent_types使用说明.md)

## 🎯 核心功能

### 参数智能过滤

系统自动过滤 `default_args` 中存在的参数，标注人员只需填写必要的参数。后端会自动合并这些参数。

### 动态表单生成

根据工具的 `input_schema` 自动生成表单，支持：
- 基础类型：string, number, boolean, enum
- 复杂类型：object, array
- 递归嵌套

### 对话历史展示

清晰展示多轮对话，帮助标注人员理解上下文。

### 关键信息提取

以标签形式展示提取的关键信息，点击可复制。

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 许可

MIT License

