from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from bson import ObjectId

from .data import PyObjectId, AnnotationStep


class AnnotationCreate(BaseModel):
    """创建/更新标注的请求"""
    annotation: List[AnnotationStep]
    status: str  # "draft", "annotated", "pending", "unlabeled"
    annotator: str


class AnnotationInDB(BaseModel):
    """数据库中的标注记录"""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    data_id: PyObjectId
    dataset_id: PyObjectId
    trace_id: str
    annotation: List[AnnotationStep]
    merged_annotation: List[AnnotationStep]  # 合并default_args后的完整标注
    annotator: str
    annotated_at: datetime
    updated_at: datetime
    status: str
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

