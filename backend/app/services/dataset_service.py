from datetime import datetime
from bson import ObjectId

from ..database import get_collection
from ..models.dataset import DatasetCreate


class DatasetService:
    """数据集业务逻辑"""
    
    @staticmethod
    async def create_dataset(dataset_data: DatasetCreate):
        """
        创建数据集
        
        流程：
        1. 创建dataset记录
        2. 批量插入data记录
        3. 返回dataset_id
        """
        datasets_col = get_collection("datasets")
        data_col = get_collection("data")
        
        # 1. 创建dataset
        dataset_doc = {
            "name": dataset_data.name,
            "description": dataset_data.description,
            "total_count": len(dataset_data.data),
            "annotated_count": 0,
            "created_at": datetime.utcnow()
        }
        
        result = await datasets_col.insert_one(dataset_doc)
        dataset_id = result.inserted_id
        
        # 2. 批量插入data
        if dataset_data.data:
            data_docs = []
            for item in dataset_data.data:
                # 统一 reference_results 格式：必须是 List[AnnotationStep]
                # 如果是旧格式 List[ToolCalling]，自动转换
                if "reference_results" in item and item["reference_results"]:
                    # 取第一个即可
                    reference_result= item["reference_results"][0]
                    assert isinstance(reference_result, list), "参考结果格式错误"
                    converted = []
                    for index, step in enumerate(reference_result, start=1):
                        assert isinstance(step, list), "参考结果格式错误"
                        assert len(step) > 0, "存在空步骤"
                        if isinstance(step[0], dict):
                            converted.append({
                                "step": index,
                                "tools": step
                            })
                        elif isinstance(step[0], str):
                            assert len(step) == 1, "存在多步"
                            if step[0].startswith("总结如下"):
                                converted.append({
                                    "step": index,
                                    "tools": [{
                                        "name": "finish",
                                        "arguments": {}
                                    }]
                                })
                            else:
                                converted.append({
                                    "step": index,
                                    "tools": [{
                                        "name": "clarification",
                                        "arguments": {}
                                    }]
                                })
                    item["reference_results"] = converted
                if "group_name" in item and item["group_name"] and isinstance(item["group_name"], list):
                    item["group_name"] = ",".join(item["group_name"])
                
                item["dataset_id"] = dataset_id
                item["annotation_status"] = "unlabeled"
                item["created_at"] = datetime.utcnow()
                data_docs.append(item)
            
            await data_col.insert_many(data_docs)
        
        return {
            "dataset_id": str(dataset_id),
            "message": "导入成功",
            "imported_count": len(dataset_data.data)
        }
    
    @staticmethod
    async def get_all_datasets():
        """获取所有数据集"""
        datasets_col = get_collection("datasets")
        cursor = datasets_col.find().sort("created_at", -1)
        datasets = await cursor.to_list(length=None)
        
        result = []
        for ds in datasets:
            ds["id"] = str(ds.pop("_id"))
            result.append(ds)
        
        return result
    
    @staticmethod
    async def delete_dataset(dataset_id: str):
        """删除数据集及关联数据"""
        datasets_col = get_collection("datasets")
        data_col = get_collection("data")
        annotations_col = get_collection("annotations")
        
        oid = ObjectId(dataset_id)
        
        # 删除标注
        await annotations_col.delete_many({"dataset_id": oid})
        
        # 删除数据
        await data_col.delete_many({"dataset_id": oid})
        
        # 删除数据集
        await datasets_col.delete_one({"_id": oid})
    
    @staticmethod
    async def update_annotated_count(dataset_id: str):
        """更新已标注数量"""
        data_col = get_collection("data")
        datasets_col = get_collection("datasets")
        
        count = await data_col.count_documents({
            "dataset_id": ObjectId(dataset_id),
            "annotation_status": "annotated"
        })
        
        await datasets_col.update_one(
            {"_id": ObjectId(dataset_id)},
            {"$set": {"annotated_count": count}}
        )
    
    @staticmethod
    async def export_annotations(dataset_id: str):
        """导出已标注数据"""
        data_col = get_collection("data")
        annotations_col = get_collection("annotations")
        
        # 查找所有已标注的数据
        cursor = data_col.find({
            "dataset_id": ObjectId(dataset_id),
            "annotation_status": {"$in": ["annotated"]}
        })
        
        data_list = await cursor.to_list(length=None)
        
        result = []
        for data in data_list:
            annotation = await annotations_col.find_one({"data_id": data["_id"]})
            
            export_item = {
                "original_data": DatasetService._convert_objectid_to_str(data),
                "annotation": annotation.get("annotation") if annotation else None,
                "merged_annotation": annotation.get("merged_annotation") if annotation else None,
                "annotator": annotation.get("annotator") if annotation else None,
                "annotated_at": annotation.get("annotated_at").isoformat() if annotation else None
            }
            result.append(export_item)
        
        return result
    
    @staticmethod
    def _convert_objectid_to_str(doc):
        """递归转换ObjectId为字符串"""
        if isinstance(doc, dict):
            return {k: DatasetService._convert_objectid_to_str(v) for k, v in doc.items()}
        elif isinstance(doc, list):
            return [DatasetService._convert_objectid_to_str(item) for item in doc]
        elif isinstance(doc, ObjectId):
            return str(doc)
        else:
            return doc

