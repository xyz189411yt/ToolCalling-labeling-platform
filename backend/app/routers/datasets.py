from fastapi import APIRouter, HTTPException, status
from typing import List

from ..models.dataset import DatasetCreate, DatasetListItem
from ..services.dataset_service import DatasetService

router = APIRouter(tags=["datasets"])


@router.get("/datasets", response_model=List[DatasetListItem])
async def get_datasets():
    """获取所有数据集"""
    return await DatasetService.get_all_datasets()


@router.post("/datasets", status_code=status.HTTP_201_CREATED)
async def create_dataset(dataset: DatasetCreate):
    """创建数据集（导入数据）"""
    result = await DatasetService.create_dataset(dataset)
    return result


@router.delete("/datasets/{dataset_id}")
async def delete_dataset(dataset_id: str):
    """删除数据集"""
    await DatasetService.delete_dataset(dataset_id)
    return {"message": "删除成功"}


@router.get("/datasets/{dataset_id}/export")
async def export_dataset(dataset_id: str):
    """导出数据集的已标注数据"""
    data = await DatasetService.export_annotations(dataset_id)
    return data

