from datetime import datetime
from bson import ObjectId
from typing import Any, Dict

from ..database import get_collection
from ..models.annotation import AnnotationCreate
from .schema_service import SchemaService

from agent_types.common import Property


class AnnotationService:
    """标注业务逻辑"""
    
    @staticmethod
    async def save_annotation(
        dataset_id: str,
        data_id: str,
        annotation_data: AnnotationCreate
    ):
        """
        保存标注
        
        核心流程：
        1. 获取原始数据（含default_args）
        2. 对每个工具调用，合并default_args和用户参数
        3. 保存到annotations集合
        4. 更新data集合的标注状态
        """
        data_col = get_collection("data")
        annotations_col = get_collection("annotations")
        
        # 1. 获取原始数据
        data = await data_col.find_one({"_id": ObjectId(data_id)})
        if not data:
            raise ValueError("数据不存在")
        
        default_args = data.get("default_args", {})
        tools_list = data.get("tools", [])
        
        # 创建工具名称到schema的映射
        tools_map = {}
        for tool in tools_list:
            if hasattr(tool, 'name') and hasattr(tool, 'input_schema'):
                tools_map[tool.name] = tool.input_schema
            elif isinstance(tool, dict):
                tools_map[tool.get('name')] = tool.get('input_schema')
        
        # 2. 合并参数
        merged_annotation = []
        for step in annotation_data.annotation:
            merged_tools = []
            for tool_call in step.tools:
                # tool_call 是 ToolCalling 对象，使用 agent_types 的字段名
                tool_name = tool_call.name
                tool_args = tool_call.arguments
                
                # 获取当前工具的schema
                tool_schema = tools_map.get(tool_name)
                
                if not tool_schema:
                    # 如果找不到工具定义，直接使用用户参数
                    merged_args = tool_args
                else:
                    # 合并default_args（只合并工具定义中存在的参数）
                    merged_args = SchemaService.merge_with_default_args(
                        tool_args,
                        default_args,
                        Property(**tool_schema)
                    )
                
                merged_tools.append({
                    "name": tool_name,
                    "arguments": merged_args
                })
            
            merged_annotation.append({
                "step": step.step,
                "tools": merged_tools
            })
        
        # 3. 保存标注
        annotation_doc = {
            "data_id": ObjectId(data_id),
            "dataset_id": ObjectId(dataset_id),
            "trace_id": data["trace_id"],
            "annotation": [s.model_dump() for s in annotation_data.annotation],
            "merged_annotation": merged_annotation,
            "annotator": annotation_data.annotator,
            "annotated_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "status": annotation_data.status
        }
        
        # 更新或插入
        await annotations_col.update_one(
            {"data_id": ObjectId(data_id)},
            {"$set": annotation_doc},
            upsert=True
        )
        
        # 4. 更新data的状态
        await data_col.update_one(
            {"_id": ObjectId(data_id)},
            {"$set": {"annotation_status": annotation_data.status}}
        )
        
        # 5. 更新dataset的已标注数量
        from .dataset_service import DatasetService
        await DatasetService.update_annotated_count(dataset_id)
        
        return {
            "message": "保存成功",
            "merged_annotation": merged_annotation
        }
    
    @staticmethod
    async def get_annotation(data_id: str):
        """获取标注结果"""
        annotations_col = get_collection("annotations")
        annotation = await annotations_col.find_one({"data_id": ObjectId(data_id)})
        
        if not annotation:
            return None
        
        annotation["id"] = str(annotation.pop("_id"))
        annotation["data_id"] = str(annotation["data_id"])
        annotation["dataset_id"] = str(annotation["dataset_id"])
        
        return annotation

