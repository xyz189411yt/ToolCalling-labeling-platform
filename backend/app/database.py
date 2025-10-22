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

