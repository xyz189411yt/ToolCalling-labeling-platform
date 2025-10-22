from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from .database import connect_to_mongo, close_mongo_connection
from .routers import datasets, data, annotations


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时
    await connect_to_mongo()
    yield
    # 关闭时
    await close_mongo_connection()


app = FastAPI(
    title="数据标注系统 API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS设置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 开发环境允许所有来源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(datasets.router, prefix="/api/v1")
app.include_router(data.router, prefix="/api/v1")
app.include_router(annotations.router, prefix="/api/v1")


@app.get("/")
async def root():
    return {"message": "数据标注系统 API"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}

