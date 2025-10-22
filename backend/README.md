# 数据标注系统 - 后端

## 技术栈
- Python 3.8+
- FastAPI
- MongoDB (Motor异步驱动)
- Pydantic

## 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

## 启动服务

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API文档

启动后访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## MongoDB配置

在 `app/config.py` 中修改MongoDB连接信息：
```python
MONGODB_URL = "mongodb://root:password@host:port"
DATABASE_NAME = "planning_labeling_system"
```

或创建 `.env` 文件：
```
MONGODB_URL=mongodb://root:password@host:port
DATABASE_NAME=planning_labeling_system
```

