from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ConnectionFailure
from .config import settings


class MongoDB:
    client: AsyncIOMotorClient = None


mongodb = MongoDB()


async def connect_to_mongo():
    """连接 MongoDB"""
    mongodb.client = AsyncIOMotorClient(settings.MONGODB_URL)
    try:
        # 验证连接
        await mongodb.client.admin.command('ping')
        print("✅ MongoDB 连接成功")
        
        # 初始化索引
        await init_indexes()
        print("✅ MongoDB 索引初始化完成")
    except ConnectionFailure:
        print("❌ MongoDB 连接失败")


async def close_mongo_connection():
    """关闭 MongoDB 连接"""
    mongodb.client.close()
    print("MongoDB 连接已关闭")


def get_database():
    """获取数据库实例"""
    return mongodb.client[settings.DATABASE_NAME]


def get_collection(collection_name: str):
    """获取集合"""
    db = get_database()
    return db[collection_name]


async def init_indexes():
    """
    初始化数据库索引
    
    索引策略：
    1. data 表：
       - dataset_id + annotation_status：查询特定数据集的特定状态数据
       - dataset_id + _id：查询邻居数据（上一条/下一条）
       - trace_id：搜索功能
    2. annotations 表：
       - data_id：查询单条数据的标注（唯一索引）
       - dataset_id：按数据集查询标注
    """
    db = get_database()
    
    # data 表索引
    data_col = db["data"]
    await data_col.create_index([("dataset_id", 1), ("annotation_status", 1)], background=True)
    await data_col.create_index([("dataset_id", 1), ("_id", -1)], background=True)
    await data_col.create_index([("trace_id", 1)], background=True)
    await data_col.create_index([("task", "text")], background=True)  # 文本搜索索引
    
    # annotations 表索引
    annotations_col = db["annotations"]
    await annotations_col.create_index([("data_id", 1)], unique=True, background=True)
    await annotations_col.create_index([("dataset_id", 1)], background=True)
    await annotations_col.create_index([("trace_id", 1)], background=True)
    
    # datasets 表索引
    datasets_col = db["datasets"]
    await datasets_col.create_index([("created_at", -1)], background=True)

