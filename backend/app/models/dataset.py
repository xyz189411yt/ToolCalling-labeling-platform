from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from bson import ObjectId

from .data import PyObjectId


class DatasetCreate(BaseModel):
    """创建数据集请求"""
    name: str
    description: Optional[str] = None
    data: List[dict]  # 原始数据数组


class DatasetInDB(BaseModel):
    """数据库中的数据集"""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    name: str
    description: Optional[str] = None
    total_count: int = 0
    annotated_count: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class DatasetListItem(BaseModel):
    """数据集列表项"""
    id: str
    name: str
    description: Optional[str]
    total_count: int
    annotated_count: int
    created_at: datetime

