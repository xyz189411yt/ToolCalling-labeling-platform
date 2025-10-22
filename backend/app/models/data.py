from pydantic import BaseModel, Field
from typing import List, Optional, Any, Dict, Union
from datetime import datetime
from bson import ObjectId

from agent_types.common import (
    ChatMessage, Mention, Tool, Intent, ToolCalling,
    Observation, SystemProfile, SystemMemory, SessionMemory
)

class PyObjectId(ObjectId):
    """自定义 ObjectId 类型"""
    @classmethod
    def __get_validators__(cls):
        yield cls.validate
    
    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)


class AnnotationStep(BaseModel):
    """标注步骤"""
    step: int
    tools: List[ToolCalling]



class InputDataInDB(BaseModel):
    """
    MongoDB 存储格式（数据库层）
    
    这是数据在 MongoDB 中的实际存储格式，包含嵌套的 session_memory。
    不应该直接返回给前端。
    """
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    dataset_id: PyObjectId
    trace_id: str
    task: str
    tools: List[Tool]
    intent: Optional[List[Intent]] = []
    observations: Optional[List[Observation]] = []
    system_profile: Optional[SystemProfile] = None
    system_memory: Optional[SystemMemory] = None
    session_memory: Optional[SessionMemory] = None  # 存储时 chat_history 在这里
    default_args: Optional[Dict[str, Any]] = {}
    ignore_results: Optional[Union[str, List[str]]] = []
    stream: bool = False
    enable_thinking: bool = False
    create_date: str
    create_weekday: str
    group_name: str
    reference_results: Optional[List[AnnotationStep]] = None  # 参考标注
    
    # 标注状态
    annotation_status: str = "unlabeled"  # unlabeled, draft, pending, annotated
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class InputDataResponse(BaseModel):
    """
    API 响应格式（给前端的）
    
    这是通过 API 返回给前端的数据格式，已经过处理：
    - chat_history 已提取到顶层
    - ObjectId 已转换为 str
    - 是前端友好的扁平结构
    """
    id: str
    dataset_id: str
    trace_id: str
    task: str
    tools: List[Tool]
    chat_history: List[ChatMessage]
    mentions: List[Mention]
    intent: Optional[List[Intent]] = []
    default_args: Dict[str, Any] = {}
    reference_results: Optional[List[AnnotationStep]] = None
    create_date: str
    create_weekday: str
    group_name: str
    annotation_status: str
    annotation: Optional[List[AnnotationStep]] = None
    annotator: Optional[str] = None
    
    class Config:
        json_encoders = {ObjectId: str}


class DataListItem(BaseModel):
    """数据列表项（用于列表展示）"""
    id: str
    trace_id: str
    task: str
    chat_history: List[ChatMessage] = []
    intent: Optional[List[Intent]] = []
    tools: List[Tool]
    annotation_status: str
    annotator: Optional[str] = None
    annotated_at: Optional[datetime] = None

