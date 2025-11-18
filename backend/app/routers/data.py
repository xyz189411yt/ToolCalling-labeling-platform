from fastapi import APIRouter, Query
from typing import Optional

from ..services.data_service import DataService
from ..models.data import InputDataResponse

router = APIRouter(tags=["data"])


@router.get("/datasets/{dataset_id}/data")
async def get_data_list(
    dataset_id: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str = Query("all"),
    search: Optional[str] = None
):
    """获取数据列表（分页）"""
    result = await DataService.get_data_list(
        dataset_id, page, page_size, status, search
    )
    return result


@router.get("/datasets/{dataset_id}/data/{data_id}", response_model=InputDataResponse)
async def get_data_detail(dataset_id: str, data_id: str):
    """
    获取单条数据详情
    
    返回的数据已经过处理，chat_history 和 mentions 已从 session_memory 中提取到顶层，
    前端可以直接使用。
    """
    data = await DataService.get_data_by_id(data_id)
    return data


@router.get("/datasets/{dataset_id}/data/{data_id}/neighbors")
async def get_neighbors(
    dataset_id: str, 
    data_id: str,
    status: str = "all",
    search: Optional[str] = None
):
    """
    获取相邻数据ID（用于上一条/下一条）
    支持筛选条件，确保上一条/下一条在筛选结果内
    """
    neighbors = await DataService.get_neighbor_ids(dataset_id, data_id, status, search)
    return neighbors

