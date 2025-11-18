from bson import ObjectId
from typing import Optional
from fastapi import HTTPException
import re

from ..database import get_collection


class DataService:
    """数据业务逻辑"""
    
    @staticmethod
    async def get_data_list(
        dataset_id: str,
        page: int,
        page_size: int,
        status: str,
        search: Optional[str]
    ):
        """分页查询数据列表"""
        data_col = get_collection("data")
        annotations_col = get_collection("annotations")
        
        # 构建查询条件
        query = {"dataset_id": ObjectId(dataset_id)}
        
        if status != "all":
            query["annotation_status"] = status
        
        if search:
            # 转义正则表达式特殊字符，让 +, *, ., : 等符号被当作普通字符
            escaped_search = re.escape(search)
            query["$or"] = [
                {"task": {"$regex": escaped_search, "$options": "i"}},
                {"trace_id": {"$regex": escaped_search, "$options": "i"}}
            ]
        
        # 分页
        skip = (page - 1) * page_size
        total = await data_col.count_documents(query)
        
        # 使用 _id 排序，保证按导入顺序（ObjectId 包含时间戳且保证唯一性）
        cursor = data_col.find(query).skip(skip).limit(page_size).sort("_id", -1)
        data_list = await cursor.to_list(length=page_size)
        
        # 关联标注信息
        result = []
        for data in data_list:
            # 查找对应的标注
            annotation = await annotations_col.find_one({"data_id": data["_id"]})
            
            item = {
                "id": str(data["_id"]),
                "trace_id": data["trace_id"],
                "task": data["task"],
                "annotation_status": data.get("annotation_status", "unlabeled"),
                "annotator": annotation.get("annotator") if annotation else None,
                "annotated_at": annotation.get("annotated_at") if annotation else None,
                "created_at": data["created_at"]
            }
            result.append(item)
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "data": result
        }
    
    @staticmethod
    async def get_data_by_id(data_id: str):
        """获取单条数据详情"""
        data_col = get_collection("data")
        annotations_col = get_collection("annotations")
        
        data = await data_col.find_one({"_id": ObjectId(data_id)})
        if not data:
            raise HTTPException(status_code=404, detail="数据不存在")
        
        # 查找标注
        annotation = await annotations_col.find_one({"data_id": ObjectId(data_id)})
        
        # 转换ObjectId为字符串
        data["id"] = str(data.pop("_id"))
        data["dataset_id"] = str(data["dataset_id"])
        
        if annotation:
            data["annotation"] = annotation.get("annotation")
            data["annotator"] = annotation.get("annotator")
        
        # 数据转换：将 session_memory 中的字段提取到顶层（前端友好）
        # 这样前端不需要知道后端的嵌套存储结构
        if "session_memory" in data and data["session_memory"]:
            session_memory = data["session_memory"]
            # 提取 chat_history 到顶层
            if "chat_history" in session_memory:
                data["chat_history"] = session_memory["chat_history"]
            # 提取 mentions 到顶层
            if "mentions" in session_memory:
                data["mentions"] = session_memory["mentions"]
        
        return data
    
    @staticmethod
    async def get_neighbor_ids(dataset_id: str, data_id: str, status: str = "all", search: Optional[str] = None):
        """
        获取上一条和下一条数据的ID（支持筛选条件）
        
        注意：数据列表按 _id 降序排列（最新导入的在前）
        - 上一条：_id 更大（更晚导入的数据，列表中的上面）
        - 下一条：_id 更小（更早导入的数据，列表中的下面）
        
        Args:
            dataset_id: 数据集ID
            data_id: 当前数据ID
            status: 标注状态筛选（all, unlabeled, draft, pending, annotated）
            search: 搜索关键词（在 task 和 trace_id 中搜索）
        """
        data_col = get_collection("data")
        
        current_id = ObjectId(data_id)
        
        # 构建基础查询条件（与列表页筛选逻辑一致）
        base_query = {"dataset_id": ObjectId(dataset_id)}
        
        # 添加状态筛选
        if status != "all":
            base_query["annotation_status"] = status
        
        # 添加搜索条件
        if search:
            escaped_search = re.escape(search)
            base_query["$or"] = [
                {"task": {"$regex": escaped_search, "$options": "i"}},
                {"trace_id": {"$regex": escaped_search, "$options": "i"}}
            ]
        
        # 查找上一条（_id > current，更晚导入的数据，列表中当前数据的上面）
        prev_query = {**base_query, "_id": {"$gt": current_id}}
        prev = await data_col.find_one(
            prev_query,
            sort=[("_id", 1)]  # 升序，找最接近的（最小的大于当前的）
        )
        
        # 查找下一条（_id < current，更早导入的数据，列表中当前数据的下面）
        next_query = {**base_query, "_id": {"$lt": current_id}}
        next_doc = await data_col.find_one(
            next_query,
            sort=[("_id", -1)]  # 降序，找最接近的（最大的小于当前的）
        )
        
        return {
            "prev_id": str(prev["_id"]) if prev else None,
            "next_id": str(next_doc["_id"]) if next_doc else None
        }

