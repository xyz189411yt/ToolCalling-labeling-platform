# 数据标注系统 - 前端

## 技术栈
- Vue 3 + TypeScript
- Vite
- Element Plus
- Pinia (状态管理)
- Vue Router
- Axios

## 安装依赖

```bash
cd frontend
npm install
```

## 启动开发服务器

```bash
npm run dev
```

访问: http://localhost:5173

## 构建生产版本

```bash
npm run build
```

## 项目结构

```
src/
├── api/              # API请求封装
├── components/       # 可复用组件
│   └── annotation/  # 标注相关组件
├── router/          # 路由配置
├── stores/          # Pinia状态管理
├── types/           # TypeScript类型定义
├── utils/           # 工具函数
├── views/           # 页面组件
├── App.vue          # 根组件
└── main.ts          # 应用入口
```

## 主要功能

1. **数据集管理**: 导入、查看数据集列表
2. **数据列表**: 分页、筛选、搜索数据
3. **数据标注**: 
   - 动态表单生成
   - 多步骤标注
   - 参数自动填充
   - 支持复杂类型（对象、数组）
   - 对话历史和关键信息展示

## 配置

后端API地址在 `src/api/client.ts` 中配置：
```typescript
baseURL: 'http://localhost:8000/api/v1'
```

可以通过环境变量或直接修改来更改。

